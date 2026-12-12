from app.agents.planner import PlanningAgent
from app.models.schemas import PlanRequest, WorkPlan


class Orchestrator:
    def __init__(self) -> None:
        self.planner = PlanningAgent()

    def plan(self, request: PlanRequest) -> WorkPlan:
        return self.planner.create_plan(request)


orchestrator = Orchestrator()
