from __future__ import annotations

from app.skills.budget_opt_skill import BudgetOptimizationSkill
from app.skills.rainy_day_skill import RainyDayAlternativeSkill
from app.skills.trip_planning_skill import TripPlanningSkill
from app.skills.visa_skill import VisaPreparationSkill
from app.state import TravelAgentState


class SkillRouter:
    def __init__(self) -> None:
        self.skills = {
            TripPlanningSkill.name: TripPlanningSkill(),
            RainyDayAlternativeSkill.name: RainyDayAlternativeSkill(),
            BudgetOptimizationSkill.name: BudgetOptimizationSkill(),
            VisaPreparationSkill.name: VisaPreparationSkill(),
        }

    def select_skill(self, user_request: str) -> str:
        request = user_request.lower()
        if "签证" in user_request or "visa" in request:
            return VisaPreparationSkill.name
        if any(token in user_request for token in ["下雨", "雨天", "室内行程"]):
            return RainyDayAlternativeSkill.name
        if any(token in user_request for token in ["便宜一点", "控制预算", "省钱", "压缩预算"]):
            return BudgetOptimizationSkill.name
        return TripPlanningSkill.name

    def apply(self, state: TravelAgentState) -> TravelAgentState:
        skill_name = self.select_skill(state.user_request)
        skill = self.skills[skill_name]
        return skill.apply(state)
