from app.agents.planner import PlanningAgent
from app.agents.requirements import RequirementAnalysis, RequirementsAgent
from app.models.schemas import PlanRequest, WorkPlan


class Orchestrator:
    def __init__(self) -> None:
        self.planner = PlanningAgent()
        self.requirements = RequirementsAgent()

    def plan(self, request: PlanRequest) -> WorkPlan:
        return self.planner.create_plan(request)

    def analyze_requirements(self, request: PlanRequest) -> RequirementAnalysis:
        return self.requirements.analyze(request)


orchestrator = Orchestrator()
