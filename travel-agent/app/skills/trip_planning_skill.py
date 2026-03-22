from __future__ import annotations

from app.state import TravelAgentState


class TripPlanningSkill:
    name = "trip_planning_skill"
    description = "完整旅行规划技能：需求抽取、RAG 检索、行程规划、预算估算、反思修正。"

    def apply(self, state: TravelAgentState) -> TravelAgentState:
        state.selected_skill = self.name
        state.skill_context["skill_goal"] = "end_to_end_trip_planning"
        state.add_log("[Skill] Activated trip planning skill")
        return state
