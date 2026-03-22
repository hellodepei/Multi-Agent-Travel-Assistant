from __future__ import annotations

from app.state import TravelAgentState


class BudgetOptimizationSkill:
    name = "budget_optimization_skill"
    description = "在保留关键体验的前提下压缩预算并说明取舍。"

    def apply(self, state: TravelAgentState) -> TravelAgentState:
        state.selected_skill = self.name
        if "控制预算" not in state.profile.constraints:
            state.profile.constraints.append("控制预算")
        state.skill_context["budget_target"] = "lower_cost"
        state.add_log("[Skill] Activated budget optimization skill")
        return state
