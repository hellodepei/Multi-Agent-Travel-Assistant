from __future__ import annotations

from typing import Callable, List

from app.agents.budget_agent import BudgetAgent
from app.agents.destination_agent import DestinationKnowledgeAgent
from app.agents.itinerary_agent import ItineraryPlanningAgent
from app.agents.logistics_agent import LogisticsAgent
from app.agents.profiling_agent import UserProfilingAgent
from app.agents.reflection_agent import ReflectionAgent
from app.config import USE_LANGGRAPH
from app.skills.router import SkillRouter
from app.state import FinalTravelPlan, TravelAgentState

try:
    from langgraph.graph import END, StateGraph  # type: ignore
except Exception:  # pragma: no cover - optional dependency
    END = "__end__"
    StateGraph = None


class SequentialGraphRunner:
    """Fallback when LangGraph is not installed."""

    def __init__(self, steps: List[Callable[[TravelAgentState], TravelAgentState]]) -> None:
        self.steps = steps

    def invoke(self, state: TravelAgentState) -> TravelAgentState:
        current = state
        for step in self.steps:
            current = step(current)
        return current


def assemble_final_output(state: TravelAgentState) -> TravelAgentState:
    summary = (
        f"{state.profile.destination} {state.profile.duration_days} 天方案已生成，"
        f"采用技能 {state.selected_skill}，预算约 {state.budget.total:.0f} {state.profile.budget_currency}。"
    )
    state.final_plan = FinalTravelPlan(
        summary=summary,
        selected_skill=state.selected_skill,
        profile=state.profile,
        knowledge_summary=state.knowledge_summary,
        itinerary=state.itinerary,
        logistics=state.logistics,
        budget=state.budget,
        reflection=state.reflection,
        next_actions=[
            "确认机酒预订时间窗口。",
            "检查热门景点是否需要提前预约。",
            "出发前 3 天复核天气并触发雨天技能重规划。",
        ],
    )
    state.add_log("[Assembler] Final travel plan assembled")
    return state


def build_travel_graph() -> object:
    router = SkillRouter()
    profiling = UserProfilingAgent()
    destination = DestinationKnowledgeAgent()
    itinerary = ItineraryPlanningAgent()
    logistics = LogisticsAgent()
    budget = BudgetAgent()
    reflection = ReflectionAgent()

    if USE_LANGGRAPH and StateGraph is not None:
        graph = StateGraph(TravelAgentState)
        graph.add_node("skill_router", router.apply)
        graph.add_node("profiling", profiling.run)
        graph.add_node("destination", destination.run)
        graph.add_node("itinerary", itinerary.run)
        graph.add_node("logistics", logistics.run)
        graph.add_node("budget", budget.run)
        graph.add_node("reflection", reflection.run)
        graph.add_node("assemble", assemble_final_output)
        graph.set_entry_point("skill_router")
        graph.add_edge("skill_router", "profiling")
        graph.add_edge("profiling", "destination")
        graph.add_edge("destination", "itinerary")
        graph.add_edge("itinerary", "logistics")
        graph.add_edge("logistics", "budget")
        graph.add_edge("budget", "reflection")
        graph.add_edge("reflection", "assemble")
        graph.add_edge("assemble", END)
        return graph.compile()

    return SequentialGraphRunner(
        [
            router.apply,
            profiling.run,
            destination.run,
            itinerary.run,
            logistics.run,
            budget.run,
            reflection.run,
            assemble_final_output,
        ]
    )
