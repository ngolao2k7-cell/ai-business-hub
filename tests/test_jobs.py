from app.core.jobs import JobStore


def test_job_queue_persists_and_claims_once(tmp_path) -> None:
    path = tmp_path / "jobs.db"
    store = JobStore(str(path))
    created = store.enqueue("demo.echo", {"message": "hello"})

    claimed = store.claim("worker-a")
    assert claimed is not None
    assert claimed.id == created.id
    assert claimed.status == "running"
    assert claimed.attempts == 1
    assert store.claim("worker-b") is None

    reopened = JobStore(str(path))
    assert reopened.get(created.id).status == "running"


def test_failed_job_retries_then_becomes_failed(tmp_path) -> None:
    store = JobStore(str(tmp_path / "jobs.db"))
    job = store.enqueue("demo.echo", {}, max_attempts=2)

    first = store.claim("worker-a")
    assert first is not None
    retried = store.fail(first.id, "temporary error", worker_id="worker-a")
    assert retried.status == "queued"
    assert retried.attempts == 1

    second = store.claim("worker-b")
    assert second is not None
    failed = store.fail(second.id, "permanent error", worker_id="worker-b")
    assert failed.status == "failed"
    assert failed.attempts == 2
    assert failed.last_error == "permanent error"


def test_worker_runs_only_registered_handlers(tmp_path) -> None:
    from app.core.jobs import Worker

    store = JobStore(str(tmp_path / "jobs.db"))
    store.enqueue("demo.echo", {"value": 7})
    worker = Worker(store, {"demo.echo": lambda payload: {"result": payload["value"] * 2}})

    assert worker.run_once("worker-test") is True
    job = store.list()[0]
    assert job.status == "completed"
    assert job.result == {"result": 14}


def test_unknown_handler_is_failed_without_executing_arbitrary_code(tmp_path) -> None:
    from app.core.jobs import Worker

    store = JobStore(str(tmp_path / "jobs.db"))
    store.enqueue("system.shell", {"command": "echo unsafe"})
    worker = Worker(store, {})

    assert worker.run_once("worker-test") is True
    job = store.list()[0]
    assert job.status == "failed"
    assert "No handler registered" in (job.last_error or "")
