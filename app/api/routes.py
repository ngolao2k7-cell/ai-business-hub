from fastapi import APIRouter

from app.agents.requirements import RequirementAnalysis
from app.core.orchestrator import orchestrator
from app.core.storage import ProjectStore
from app.models.schemas import (
    FactoryBlueprint,
    PlanRequest,
    Project,
    ProjectCreate,
    WorkPlan,
)

router = APIRouter()
project_store = ProjectStore()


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
