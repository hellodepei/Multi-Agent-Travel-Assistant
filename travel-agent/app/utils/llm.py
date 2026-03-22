from __future__ import annotations

import json
import re
from dataclasses import dataclass
from typing import Any, Dict, List, Optional

from app.state import TravelProfile


@dataclass
class ToolCall:
    name: str
    arguments: Dict[str, Any]


class BaseLLM:
    """Abstract LLM wrapper with optional function-calling style output."""

    model_name: str

    def complete(self, prompt: str, **_: Any) -> str:
        raise NotImplementedError

    def structured_complete(self, prompt: str, schema_name: str, **kwargs: Any) -> Dict[str, Any]:
        _ = schema_name
        text = self.complete(prompt, **kwargs)
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            return {"text": text}

    def plan_tool_calls(self, prompt: str, available_tools: List[str]) -> List[ToolCall]:
        _ = prompt
        return [ToolCall(name=tool_name, arguments={}) for tool_name in available_tools]


class MockLLM(BaseLLM):
    """Lightweight fallback so the MVP runs without a provider."""

    def __init__(self, model_name: str = "mock-travel-planner") -> None:
        self.model_name = model_name

    def complete(self, prompt: str, **kwargs: Any) -> str:
        request = kwargs.get("request", prompt)
        profile = self._extract_profile(request)
        return json.dumps(profile, ensure_ascii=False)

    def _extract_profile(self, request: str) -> Dict[str, Any]:
        lower_request = request.lower()
        destination_map = {
            "东京": "东京",
            "tokyo": "东京",
            "京都": "京都",
            "kyoto": "京都",
            "大阪": "大阪",
            "osaka": "大阪",
            "日本": "东京",
            "japan": "东京",
        }
        destination = next((value for key, value in destination_map.items() if key in lower_request), "东京")

        budget_match = re.search(r"预算[^\d]*(\d+)", request)
        day_match = re.search(r"(\d+)\s*天", request)
        month_match = re.search(r"(\d+)\s*月", request)

        preferences = []
        for keyword in ["动漫", "美食", "亲子", "购物", "博物馆", "历史", "温泉", "轻松", "慢节奏"]:
            if keyword in request:
                preferences.append(keyword)

        constraints = []
        for keyword in ["不想太赶", "雨天", "下雨", "控制预算", "便宜一点", "室内"]:
            if keyword in request:
                constraints.append(keyword)

        companions = []
        if "亲子" in request:
            companions.extend(["父母", "儿童"])
        if "情侣" in request:
            companions.append("伴侣")
        if not companions:
            companions.append("朋友")

        pace = "slow" if ("不想太赶" in request or "轻松" in request or "慢节奏" in request) else "balanced"
        departure_date = f"2026-{int(month_match.group(1)):02d}-05" if month_match else None
        duration_days = int(day_match.group(1)) if day_match else 3

        return {
            "origin": "上海",
            "destination": destination,
            "departure_date": departure_date,
            "return_date": None,
            "duration_days": duration_days,
            "budget": float(budget_match.group(1)) if budget_match else 10000.0,
            "budget_currency": "CNY",
            "travel_style": "主题体验",
            "preferences": preferences or ["城市漫游", "当地美食"],
            "constraints": constraints,
            "companions": companions,
            "pace": pace,
            "notes": ["MockLLM extracted this profile via deterministic parsing."],
        }


def get_default_llm() -> BaseLLM:
    return MockLLM()


def extract_profile_with_llm(request: str, llm: Optional[BaseLLM] = None) -> TravelProfile:
    llm = llm or get_default_llm()
    raw = llm.structured_complete(request, schema_name="travel_profile", request=request)
    return TravelProfile.model_validate(raw)
