from fastapi import APIRouter, HTTPException

from app.agents.requirements import RequirementAnalysis
from app.core.config import settings
from app.core.jobs import JobStore
from app.core.orchestrator import orchestrator
from app.core.storage import ProjectStore
from app.models.schemas import (
    BusinessViabilityRequest,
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
        payload.task_type, payload.payload, max_attempts=payload.max_attempts,
        idempotency_key=payload.idempotency_key,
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


@router.post("/jobs/{job_id}/pause", response_model=JobResponse, tags=["jobs"])
def pause_job(job_id: str) -> JobResponse:
    try:
        return JobResponse(**job_store.pause(job_id).__dict__)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="Không tìm thấy công việc") from exc
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@router.post("/jobs/{job_id}/resume", response_model=JobResponse, tags=["jobs"])
def resume_job(job_id: str) -> JobResponse:
    try:
        return JobResponse(**job_store.resume(job_id).__dict__)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="Không tìm thấy công việc") from exc
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@router.post("/jobs/{job_id}/cancel", response_model=JobResponse, tags=["jobs"])
def cancel_job(job_id: str) -> JobResponse:
    try:
        return JobResponse(**job_store.cancel(job_id).__dict__)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="Không tìm thấy công việc") from exc
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@router.get("/runtime/status", tags=["system"])
def runtime_status() -> dict:
    """Return persisted queue counts and recent worker heartbeat status."""
    return job_store.runtime_status()


@router.post("/business/viability", tags=["business"], response_model=dict)
def estimate_business_viability(payload: BusinessViabilityRequest) -> dict:
    """Calculate a scenario from user-supplied assumptions; never promises earnings."""
    from math import ceil

    revenue = payload.unit_price * payload.expected_monthly_sales
    variable_costs = payload.variable_cost_per_unit * payload.expected_monthly_sales
    total_cost = payload.monthly_fixed_cost + variable_costs
    profit = revenue - total_cost
    contribution = payload.unit_price - payload.variable_cost_per_unit
    break_even = (
        ceil(payload.monthly_fixed_cost / contribution)
        if contribution > 0
        else None
    )
    payback = (
        payload.setup_cost / profit
        if profit > 0 and payload.setup_cost > 0
        else (0.0 if payload.setup_cost == 0 and profit > 0 else None)
    )
    return {
        "business_name": payload.business_name,
        "currency": "VND",
        "assumptions_are_user_supplied": True,
        "monthly_revenue": round(revenue, 2),
        "monthly_total_cost": round(total_cost, 2),
        "monthly_profit_before_tax": round(profit, 2),
        "contribution_per_unit": round(contribution, 2),
        "break_even_units_per_month": break_even,
        "estimated_payback_months": round(payback, 2) if payback is not None else None,
        "warning": (
            "Đây chỉ là mô phỏng theo giả định do người dùng nhập, chưa gồm thuế, "
            "chi phí phát sinh, hoàn/huỷ, biến động nhu cầu hoặc rủi ro; không đảm bảo lợi nhuận."
        ),
    }
