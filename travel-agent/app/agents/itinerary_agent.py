from __future__ import annotations

from typing import List

from app.state import DayPlan, ItineraryPlan, TimeSlotPlan, TravelAgentState


class ItineraryPlanningAgent:
    name = "itinerary_planning_agent"

    def run(self, state: TravelAgentState) -> TravelAgentState:
        profile = state.profile
        knowledge = state.knowledge_summary
        destination = profile.destination or "东京"
        preferences = profile.preferences or ["城市漫游"]

        overall_strategy = [
            "第 1 步 Plan: 以 {} 为中心，按区域聚类减少折返。".format(destination),
            "第 2 步 Solve: 将 {} 天拆成主题日，优先满足 {}。".format(profile.duration_days, ", ".join(preferences)),
            "第 3 步 Refine: 每天控制 2-3 个核心活动，节奏为 {}。".format(profile.pace),
        ]

        indoor_candidates = [option for option in knowledge.rainy_day_options if option][:3]
        daily_plans: List[DayPlan] = []
        area_cycle = self._pick_area_cycle(destination, profile.duration_days)
        preference_cycle = preferences + ["城市漫游", "自由活动"]

        for index in range(profile.duration_days):
            day_no = index + 1
            area = area_cycle[index % len(area_cycle)]
            focus = preference_cycle[index % len(preference_cycle)]
            slots = self._build_day_slots(day_no, area, focus, state)
            daily_plans.append(
                DayPlan(
                    day=day_no,
                    theme="{}主题日".format(focus),
                    area=area,
                    focus=focus,
                    pace=profile.pace,
                    slots=slots,
                    notes=indoor_candidates if day_no == 3 and indoor_candidates else knowledge.cautions[:2],
                )
            )

        hotel_area = None
        if state.logistics.hotel_area:
            hotel_area = state.logistics.hotel_area[0].output_data.get("recommendation")

        state.itinerary = ItineraryPlan(
            overall_strategy=overall_strategy,
            daily_plan=daily_plans,
            hotel_area_recommendation=hotel_area,
            fallback_notes=indoor_candidates,
        )
        state.add_log("[Itinerary] Generated {} day plans with Plan-and-Solve flow".format(len(daily_plans)))
        return state

    @staticmethod
    def _pick_area_cycle(destination: str, duration_days: int) -> List[str]:
        presets = {
            "东京": ["上野/浅草", "秋叶原/池袋", "涩谷/表参道", "台场", "银座/东京站"],
            "京都": ["东山", "祗园", "岚山", "京都站周边"],
            "大阪": ["难波", "梅田", "湾岸区", "天王寺"],
        }
        areas = presets.get(destination, ["{} 市区".format(destination)])
        return areas[: max(duration_days, 1)]

    def _build_day_slots(self, day_no: int, area: str, focus: str, state: TravelAgentState) -> List[TimeSlotPlan]:
        destination = state.profile.destination or "东京"
        slow_evening = "慢节奏晚餐 + 散步" if state.profile.pace == "slow" else "特色晚餐 + 夜景"
        indoor_focus = "雨天" in state.profile.constraints and day_no == 3
        morning = TimeSlotPlan(
            slot="morning",
            title="{} 轻松开场".format(area),
            location=area,
            category=focus,
            details="上午先在 {} 进行 {} 相关活动，预留机动时间与拍照时间。".format(area, focus),
            indoor=indoor_focus,
            estimated_cost=120.0,
        )
        afternoon = TimeSlotPlan(
            slot="afternoon",
            title="{} 深度体验".format(focus),
            location=area,
            category=focus,
            details="下午安排 {} 代表性 {} 点位，避免跨区奔波。".format(destination, focus),
            indoor=indoor_focus,
            estimated_cost=180.0,
        )
        evening = TimeSlotPlan(
            slot="evening",
            title=slow_evening,
            location=area,
            category="food",
            details="晚间以餐饮和轻松散步收尾，控制当天疲劳度。",
            indoor=False,
            estimated_cost=160.0,
        )
        return [morning, afternoon, evening]
