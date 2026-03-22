from __future__ import annotations

from app.state import TravelAgentState


class RainyDayAlternativeSkill:
    name = "rainy_day_alternative_skill"
    description = "当用户询问雨天备选时，将室外活动替换为室内方案。"

    def apply(self, state: TravelAgentState) -> TravelAgentState:
        state.selected_skill = self.name
        if "雨天" not in state.profile.constraints:
            state.profile.constraints.append("雨天")
        state.skill_context["replace_day"] = 3
        state.skill_context["indoor_priority"] = True
        state.add_log("[Skill] Activated rainy day alternative skill")
        return state
