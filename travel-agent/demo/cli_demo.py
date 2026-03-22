from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

try:
    from app.orchestrator import TravelOrchestrator
    from app.presenters.plan_presenter import PlanPresenter
except ModuleNotFoundError as exc:
    missing_module = getattr(exc, "name", "")
    if missing_module in {
        "pydantic",
        "pydantic_settings",
        "httpx",
        "langgraph",
        "langchain",
        "langchain_community",
        "faiss",
        "faiss_cpu",
    }:
        print(
            "Missing dependency: {}.\n"
            "Please install project requirements first:\n"
            "  pip install -r ..\\requirements.txt".format(missing_module)
        )
        raise SystemExit(1)
    raise


def main() -> None:
    parser = argparse.ArgumentParser(description="Multi-Agent Travel Assistant CLI Demo")
    parser.add_argument(
        "--request",
        type=str,
        default="我想 6 月去东京玩 5 天，预算 8000，喜欢动漫和美食，不想太赶，帮我做一个计划",
        help="Natural language travel request",
    )
    parser.add_argument("--raw", action="store_true", help="Print raw final JSON instead of presenter view")
    args = parser.parse_args()

    orchestrator = TravelOrchestrator()
    presenter = PlanPresenter()
    result = orchestrator.run(args.request)
    if result.final_plan is None:
        raise RuntimeError("final plan was not generated")

    payload = result.final_plan.model_dump() if args.raw else presenter.present(result)
    print(json.dumps(payload, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
