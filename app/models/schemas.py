from datetime import datetime, timezone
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
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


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
