from __future__ import annotations

from copy import deepcopy

from app.state import ReflectionResult, TravelAgentState


class ReflectionAgent:
    name = "reflection_agent"

    def run(self, state: TravelAgentState) -> TravelAgentState:
        issues: list[str] = []
        strengths: list[str] = []
        revised_suggestions: list[str] = []
        revised_plan = None

        if any(len(day.slots) > 3 for day in state.itinerary.daily_plan):
            issues.append("部分日期活动偏多，建议压缩到 3 个核心块。")
        else:
            strengths.append("单日活动数量控制在合理范围内。")

        if not state.budget.within_budget:
            issues.append("当前预算估算超出用户上限。")
            revised_suggestions.extend(state.budget.optimization_suggestions)
        else:
            strengths.append("预算估算基本控制在用户预算内。")

        if "动漫" in state.profile.preferences and not any("动漫" in day.focus for day in state.itinerary.daily_plan):
            issues.append("动漫偏好体现不足。")
            revised_suggestions.append("至少安排一天以秋叶原或池袋为核心的动漫主题日。")

        if not state.logistics.weather:
            issues.append("缺少天气信息。")
        else:
            strengths.append("已经加入天气提示与雨天备选。")

        if "雨天" in state.profile.constraints or state.selected_skill == "rainy_day_alternative_skill":
            revised_plan = deepcopy(state.itinerary)
            for day in revised_plan.daily_plan:
                if day.day == 3 or state.selected_skill == "rainy_day_alternative_skill":
                    for slot in day.slots:
                        slot.indoor = True
                        slot.details = f"{slot.details} 已切换为室内优先版本。"
                    day.notes.append("雨天优先使用室内备选点位，并减少跨区移动。")
            revised_suggestions.append("第三天已切换为室内优先节奏，优先博物馆、商场、主题展馆。")

        approved = len(issues) == 0 or (len(issues) == 1 and "当前预算估算超出用户上限。" in issues)
        state.reflection = ReflectionResult(
            issues=issues,
            strengths=strengths,
            revised_suggestions=revised_suggestions,
            revised_plan=revised_plan,
            approved=approved,
        )
        if revised_plan is not None:
            state.itinerary = revised_plan
        state.add_log(f"[Reflection] Found {len(issues)} issues and {len(revised_suggestions)} revisions")
        return state
