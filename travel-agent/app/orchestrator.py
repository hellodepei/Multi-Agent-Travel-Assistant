from __future__ import annotations

from typing import Any

from app.graph import build_travel_graph
from app.state import TravelAgentState


class TravelOrchestrator:
    """Main orchestrator that coordinates skills, agents, and shared state."""

    def __init__(self) -> None:
        self.graph = build_travel_graph()

    def run(self, user_request: str) -> TravelAgentState:
        initial_state = TravelAgentState(user_request=user_request)
        result: Any = self.graph.invoke(initial_state)
        if isinstance(result, TravelAgentState):
            return result
        if isinstance(result, dict):
            return TravelAgentState.model_validate(result)
        raise TypeError("Unexpected graph result type: {}".format(type(result).__name__))
