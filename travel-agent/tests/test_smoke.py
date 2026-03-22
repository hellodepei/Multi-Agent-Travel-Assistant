from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.orchestrator import TravelOrchestrator


def test_cli_flow_smoke() -> None:
    orchestrator = TravelOrchestrator()
    result = orchestrator.run("我想 6 月去东京玩 5 天，预算 8000，喜欢动漫和美食，不想太赶，帮我做一个计划")
    assert result.final_plan is not None
    assert result.final_plan.profile.destination == "东京"
    assert result.final_plan.selected_skill == "trip_planning_skill"
    assert len(result.final_plan.itinerary.daily_plan) == 5
