from __future__ import annotations

from typing import Any, Dict, List

from app.state import DayPlan, TravelAgentState


class PlanPresenter:
    @staticmethod
    def _is_low_priority_warning(warning: Any) -> bool:
        if not warning:
            return False
        text = str(warning)
        markers = [
            "heuristic route estimate used",
            "AMap returned no direct POI results; search-based place suggestions were used.",
            "Missing CURRENCY_API_KEY",
            "fallback exchange rate used",
        ]
        return any(marker in text for marker in markers)

    def present(self, state: TravelAgentState) -> Dict[str, Any]:
        if state.final_plan is None:
            raise ValueError("Final plan has not been assembled yet.")

        return {
            "summary": self._present_summary(state),
            "profile": self._present_profile(state),
            "knowledge_panel": self._present_knowledge(state),
            "itinerary_cards": self._present_itinerary(state),
            "budget_cards": self._present_budget(state),
            "tool_insights": self._present_logistics(state),
            "reflection_items": self._present_reflection(state),
            "final_notes": list(state.final_plan.next_actions),
            "system_warnings": self._collect_warnings(state),
            "raw_json": state.model_dump(),
        }

    def _present_summary(self, state: TravelAgentState) -> Dict[str, Any]:
        return {
            "title": state.final_plan.summary,
            "request": state.user_request,
            "selected_skill": state.selected_skill,
            "destination": state.profile.destination,
            "duration_days": state.profile.duration_days,
            "budget": state.profile.budget,
            "budget_currency": state.profile.budget_currency,
            "knowledge_gap": state.knowledge_gap.model_dump(),
            "knowledge_enrichment": state.knowledge_enrichment.model_dump(),
        }

    def _present_profile(self, state: TravelAgentState) -> Dict[str, Any]:
        profile = state.profile
        return {
            "origin": profile.origin,
            "destination": profile.destination,
            "departure_date": profile.departure_date,
            "return_date": profile.return_date,
            "duration_days": profile.duration_days,
            "budget": profile.budget,
            "budget_currency": profile.budget_currency,
            "travel_style": profile.travel_style,
            "pace": profile.pace,
            "preferences": list(profile.preferences),
            "constraints": list(profile.constraints),
            "companions": list(profile.companions),
        }

    def _present_knowledge(self, state: TravelAgentState) -> Dict[str, Any]:
        knowledge = state.knowledge_summary
        return {
            "destination": knowledge.destination,
            "highlights": knowledge.highlights[:5],
            "seasonal_tips": knowledge.seasonal_tips[:4],
            "themed_suggestions": knowledge.themed_suggestions[:6],
            "rainy_day_options": knowledge.rainy_day_options[:4],
            "cautions": knowledge.cautions[:4],
            "source_breakdown": knowledge.source_breakdown,
        }

    def _present_itinerary(self, state: TravelAgentState) -> List[Dict[str, Any]]:
        routes = state.logistics.routes
        return [self._present_day(day, routes, idx) for idx, day in enumerate(state.itinerary.daily_plan)]

    def _present_day(self, day: DayPlan, routes: List[Any], idx: int) -> Dict[str, Any]:
        route_hint = None
        if idx < len(routes):
            output = routes[idx].output_data
            route_hint = {
                "from": day.area,
                "to": routes[idx].input_data.get("destination"),
                "duration_minutes": output.get("duration_minutes"),
                "distance_km": output.get("distance_km"),
                "recommended_mode": output.get("recommended_mode"),
            }
        return {
            "day_label": "Day {}".format(day.day),
            "theme": day.theme,
            "area": day.area,
            "focus": day.focus,
            "pace": day.pace,
            "slots": [
                {
                    "slot": slot.slot,
                    "title": slot.title,
                    "location": slot.location,
                    "category": slot.category,
                    "reason": slot.details,
                    "indoor": slot.indoor,
                    "estimated_cost": slot.estimated_cost,
                }
                for slot in day.slots
            ],
            "notes": list(day.notes),
            "route_hint": route_hint,
        }

    def _present_budget(self, state: TravelAgentState) -> Dict[str, Any]:
        budget = state.budget
        return {
            "headline": {"total": budget.total, "within_budget": budget.within_budget},
            "breakdown": [
                {"label": "Transportation", "value": budget.transportation},
                {"label": "Hotel", "value": budget.hotel},
                {"label": "Food", "value": budget.food},
                {"label": "Tickets", "value": budget.tickets},
                {"label": "Local Transport", "value": budget.local_transport},
                {"label": "Miscellaneous", "value": budget.miscellaneous},
            ],
            "optimization_suggestions": list(budget.optimization_suggestions),
        }

    def _present_logistics(self, state: TravelAgentState) -> Dict[str, Any]:
        weather_cards = []
        for item in state.logistics.weather:
            weather_cards.append(
                {
                    "location": item.output_data.get("location") or item.input_data.get("location"),
                    "summary": item.output_data.get("summary"),
                    "temperature_range": item.output_data.get("temperature_range"),
                    "precipitation_probability": item.output_data.get("precipitation_probability"),
                    "outdoor_ok": item.output_data.get("suitable_for_outdoor"),
                    "warning": None if self._is_low_priority_warning(item.output_data.get("warning")) else item.output_data.get("warning"),
                    "source": item.output_data.get("source"),
                }
            )

        poi_cards = []
        for item in state.logistics.pois:
            poi_cards.append(
                {
                    "category": item.input_data.get("category"),
                    "items": [poi.get("name") if isinstance(poi, dict) else poi for poi in item.output_data.get("pois", [])[:5]],
                    "warning": None if self._is_low_priority_warning(item.output_data.get("warning")) else item.output_data.get("warning"),
                    "source": item.output_data.get("source"),
                }
            )

        route_cards = []
        for item in state.logistics.routes:
            route_cards.append(
                {
                    "origin": item.input_data.get("origin"),
                    "destination": item.input_data.get("destination"),
                    "duration_minutes": item.output_data.get("duration_minutes"),
                    "distance_km": item.output_data.get("distance_km"),
                    "recommended_mode": item.output_data.get("recommended_mode"),
                    "warning": None if self._is_low_priority_warning(item.output_data.get("warning")) else item.output_data.get("warning"),
                    "source": item.output_data.get("source"),
                }
            )

        return {
            "weather": weather_cards,
            "routes": route_cards,
            "pois": poi_cards,
            "currency": state.logistics.currency[0].output_data if state.logistics.currency else {},
            "hotel_area": state.logistics.hotel_area[0].output_data if state.logistics.hotel_area else {},
        }

    def _present_reflection(self, state: TravelAgentState) -> Dict[str, Any]:
        reflection = state.reflection
        revised_items = []
        if reflection.revised_plan is not None:
            revised_items.append("系统已自动应用修正后的新版行程。")
        return {
            "approved": reflection.approved,
            "risks": list(reflection.issues),
            "strengths": list(reflection.strengths),
            "optimization_suggestions": list(reflection.revised_suggestions),
            "revised_items": revised_items,
        }

    def _collect_warnings(self, state: TravelAgentState) -> List[str]:
        warnings: List[str] = []
        for group in [
            state.logistics.weather,
            state.logistics.routes,
            state.logistics.currency,
            state.logistics.pois,
            state.logistics.hotel_area,
        ]:
            for item in group:
                warning = item.output_data.get("warning")
                if warning and warning not in warnings and not self._is_low_priority_warning(warning):
                    warnings.append(warning)
        for warning in state.knowledge_enrichment.warnings:
            if warning not in warnings and not self._is_low_priority_warning(warning):
                warnings.append(warning)
        return warnings

    def present_raw(self, state: TravelAgentState) -> Dict[str, Any]:
        return state.model_dump()
