from fastapi import APIRouter

from app.core.orchestrator import orchestrator
from app.models.schemas import PlanRequest, Project, ProjectCreate, WorkPlan

router = APIRouter()
_projects: dict[str, Project] = {}


@router.get("/health", tags=["system"])
def health() -> dict[str, str]:
    return {"status": "ok", "service": "ai-software-factory"}


@router.post("/projects", response_model=Project, tags=["projects"])
def create_project(payload: ProjectCreate) -> Project:
    project = Project(**payload.model_dump())
    _projects[str(project.id)] = project
    return project


@router.get("/projects", response_model=list[Project], tags=["projects"])
def list_projects() -> list[Project]:
    return list(_projects.values())


@router.post("/plans", response_model=WorkPlan, tags=["planning"])
def create_plan(payload: PlanRequest) -> WorkPlan:
    return orchestrator.plan(payload)
