from __future__ import annotations

from app.state import TravelAgentState
from app.utils.llm import extract_profile_with_llm
from app.utils.prompts import PROFILING_PROMPT


class UserProfilingAgent:
    name = "user_profiling_agent"

    def run(self, state: TravelAgentState) -> TravelAgentState:
        profile = extract_profile_with_llm(f"{PROFILING_PROMPT}\nUser request: {state.user_request}")
        if "雨" in state.user_request and "雨天" not in profile.constraints:
            profile.constraints.append("雨天")
        if "便宜" in state.user_request and "控制预算" not in profile.constraints:
            profile.constraints.append("控制预算")
        state.profile = profile
        state.execution_plan = [
            "Parse request into user profile",
            "Retrieve destination knowledge via RAG",
            "Generate overall itinerary strategy",
            "Call logistics tools for weather, POI, routes, and hotel areas",
            "Estimate budget and optimize if needed",
            "Run reflection and produce final plan",
        ]
        state.add_log(f"[Profiling] Parsed destination={profile.destination}, days={profile.duration_days}, budget={profile.budget}")
        return state
