from __future__ import annotations

from app.state import BudgetBreakdown, TravelAgentState


class BudgetAgent:
    name = "budget_agent"

    def run(self, state: TravelAgentState) -> TravelAgentState:
        profile = state.profile
        days = max(profile.duration_days, 1)
        companions_factor = 1 + max(len(profile.companions) - 1, 0) * 0.45

        transportation = round(1800 * companions_factor, 2)
        hotel = round(days * 480 * companions_factor, 2)
        food = round(days * 220 * companions_factor, 2)
        tickets = round(days * 160 * companions_factor, 2)
        local_transport = round(days * 60 * companions_factor, 2)
        miscellaneous = round(days * 90 * companions_factor, 2)

        total = round(transportation + hotel + food + tickets + local_transport + miscellaneous, 2)
        budget_limit = profile.budget or total
        within_budget = total <= budget_limit
        suggestions: list[str] = []

        if not within_budget:
            suggestions.extend(
                [
                    "将酒店从核心商圈调整到次中心地带，可压缩住宿成本。",
                    "减少 1-2 个高票价景点，改为城市漫步或免费展馆。",
                    "将一顿高端餐替换为市场或商场美食街。",
                ]
            )

        if state.selected_skill == "budget_optimization_skill":
            hotel *= 0.88
            tickets *= 0.8
            food *= 0.9
            total = round(transportation + hotel + food + tickets + local_transport + miscellaneous, 2)
            within_budget = total <= budget_limit
            suggestions.extend(
                [
                    "优先保留用户最在意的主题体验，压缩购物和高票价项目。",
                    "住宿区域偏向交通方便但非最热门商圈。",
                ]
            )

        state.budget = BudgetBreakdown(
            transportation=round(transportation, 2),
            hotel=round(hotel, 2),
            food=round(food, 2),
            tickets=round(tickets, 2),
            local_transport=round(local_transport, 2),
            miscellaneous=round(miscellaneous, 2),
            total=total,
            within_budget=within_budget,
            optimization_suggestions=suggestions,
        )
        state.add_log(f"[Budget] Estimated total={total}, within_budget={within_budget}")
        return state
