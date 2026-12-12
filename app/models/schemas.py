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


class BusinessViabilityRequest(BaseModel):
    """User-supplied assumptions for a transparent, non-advisory business estimate."""

    business_name: str = Field(min_length=2, max_length=120)
    setup_cost: float = Field(default=0, ge=0, le=1_000_000_000)
    monthly_fixed_cost: float = Field(default=0, ge=0, le=1_000_000_000)
    unit_price: float = Field(gt=0, le=1_000_000_000)
    variable_cost_per_unit: float = Field(default=0, ge=0, le=1_000_000_000)
    expected_monthly_sales: int = Field(ge=0, le=10_000_000)


class BusinessViabilityResponse(BaseModel):
    business_name: str
    currency: str = "VND"
    assumptions_are_user_supplied: bool = True
    monthly_revenue: float
    monthly_total_cost: float
    monthly_profit_before_tax: float
    contribution_per_unit: float
    break_even_units_per_month: int | None
    estimated_payback_months: float | None
    warning: str
