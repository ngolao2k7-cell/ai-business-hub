from datetime import UTC, datetime
from enum import StrEnum
from uuid import UUID, uuid4

from pydantic import BaseModel, Field


class ProjectStatus(StrEnum):
    PLANNING = "planning"
    ACTIVE = "active"
    PAUSED = "paused"
    COMPLETED = "completed"


class ProjectCreate(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    description: str = Field(default="", max_length=4000)
    industry: str = Field(default="general", max_length=80)


class Project(ProjectCreate):
    id: UUID = Field(default_factory=uuid4)
    status: ProjectStatus = ProjectStatus.PLANNING
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class PlanRequest(BaseModel):
    goal: str = Field(min_length=5, max_length=8000)
    industry: str = Field(default="general", max_length=80)
    constraints: list[str] = Field(default_factory=list, max_length=30)


class PlanStep(BaseModel):
    order: int
    title: str
    description: str
    requires_approval: bool = False


class WorkPlan(BaseModel):
    goal: str
    industry: str
    summary: str
    steps: list[PlanStep]
    safety_notes: list[str] = Field(default_factory=list)


class FactoryBlueprint(BaseModel):
    """Unified output from requirement analysis and planning."""

    objective: str
    detected_domain: str
    target_users: list[str] = Field(default_factory=list)
    core_features: list[str] = Field(default_factory=list)
    workflows: list[str] = Field(default_factory=list)
    data_entities: list[str] = Field(default_factory=list)
    recommended_platforms: list[str] = Field(default_factory=list)
    assumptions: list[str] = Field(default_factory=list)
    open_questions: list[str] = Field(default_factory=list)
    risks: list[str] = Field(default_factory=list)
    acceptance_criteria: list[str] = Field(default_factory=list)
    plan_summary: str
    steps: list[PlanStep]
    safety_notes: list[str] = Field(default_factory=list)


class JobCreate(BaseModel):
    task_type: str = Field(min_length=1, max_length=120)
    payload: dict = Field(default_factory=dict)
    max_attempts: int = Field(default=3, ge=1, le=20)
    idempotency_key: str | None = Field(default=None, max_length=200)


class JobResponse(BaseModel):
    id: str
    task_type: str
    payload: dict
    status: str
    attempts: int
    max_attempts: int
    created_at: str
    updated_at: str
    worker_id: str | None = None
    lease_expires_at: str | None = None
    result: dict | None = None
    last_error: str | None = None
