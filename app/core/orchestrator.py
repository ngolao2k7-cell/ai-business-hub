from app.agents.planner import PlanningAgent
from app.agents.requirements import RequirementAnalysis, RequirementsAgent
from app.models.schemas import FactoryBlueprint, PlanRequest, WorkPlan


class Orchestrator:
    def __init__(self) -> None:
        self.planner = PlanningAgent()
        self.requirements = RequirementsAgent()

    def plan(self, request: PlanRequest) -> WorkPlan:
        return self.planner.create_plan(request)

    def analyze_requirements(self, request: PlanRequest) -> RequirementAnalysis:
        return self.requirements.analyze(request)

    def build_blueprint(self, request: PlanRequest) -> FactoryBlueprint:
        analysis = self.analyze_requirements(request)
        plan = self.plan(request)
        return FactoryBlueprint(
            **analysis.model_dump(),
            plan_summary=plan.summary,
            steps=plan.steps,
            safety_notes=plan.safety_notes,
        )


orchestrator = Orchestrator()
