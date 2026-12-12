from fastapi import APIRouter, HTTPException

from app.agents.requirements import RequirementAnalysis
from app.core.config import settings
from app.core.jobs import JobStore
from app.core.orchestrator import orchestrator
from app.core.storage import ProjectStore
from app.models.schemas import (
    FactoryBlueprint,
    JobCreate,
    JobResponse,
    PlanRequest,
    Project,
    ProjectCreate,
    WorkPlan,
)

router = APIRouter()
project_store = ProjectStore()
job_store = JobStore(settings.database_path)


@router.get("/health", tags=["system"])
def health() -> dict[str, str]:
    return {"status": "ok", "service": "ai-software-factory"}


@router.post("/projects", response_model=Project, tags=["projects"])
def create_project(payload: ProjectCreate) -> Project:
    project = Project(**payload.model_dump())
    return project_store.save(project)


@router.get("/projects", response_model=list[Project], tags=["projects"])
def list_projects() -> list[Project]:
    return project_store.list()


@router.post("/plans", response_model=WorkPlan, tags=["planning"])
def create_plan(payload: PlanRequest) -> WorkPlan:
    return orchestrator.plan(payload)


@router.post("/requirements/analyze", response_model=RequirementAnalysis, tags=["planning"])
def analyze_requirements(payload: PlanRequest) -> RequirementAnalysis:
    return orchestrator.analyze_requirements(payload)


@router.post("/factory/blueprint", response_model=FactoryBlueprint, tags=["factory"])
def create_blueprint(payload: PlanRequest) -> FactoryBlueprint:
    """Run the complete first-stage factory pipeline in one request."""
    return orchestrator.build_blueprint(payload)


@router.post("/jobs", response_model=JobResponse, tags=["jobs"])
def enqueue_job(payload: JobCreate) -> JobResponse:
    job = job_store.enqueue(
        payload.task_type, payload.payload, max_attempts=payload.max_attempts
    )
    return JobResponse(**job.__dict__)


@router.get("/jobs", response_model=list[JobResponse], tags=["jobs"])
def list_jobs() -> list[JobResponse]:
    return [JobResponse(**job.__dict__) for job in job_store.list()]


@router.get("/jobs/{job_id}", response_model=JobResponse, tags=["jobs"])
def get_job(job_id: str) -> JobResponse:
    try:
        job = job_store.get(job_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="Không tìm thấy công việc") from exc
    return JobResponse(**job.__dict__)
