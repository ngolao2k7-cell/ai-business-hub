from app.core.storage import ProjectStore
from app.models.schemas import Project


def test_project_store_persists_records(tmp_path) -> None:
    database = tmp_path / "projects.db"
    first_store = ProjectStore(str(database))
    project = Project(name="Kiểm tra lưu trữ", industry="general")
    first_store.save(project)

    second_store = ProjectStore(str(database))
    loaded = second_store.list()

    assert len(loaded) == 1
    assert loaded[0].id == project.id
    assert loaded[0].name == project.name
