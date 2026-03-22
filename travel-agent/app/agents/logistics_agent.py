from __future__ import annotations

from dataclasses import asdict

from app.state import ToolObservation, TravelAgentState
from app.tools.currency_tool import currency_converter_tool
from app.tools.hotel_area_tool import hotel_area_recommendation_tool
from app.tools.map_route_tool import map_route_tool
from app.tools.poi_tool import poi_search_tool
from app.tools.weather_tool import weather_tool


class LogisticsAgent:
    name = "logistics_agent"

    def run(self, state: TravelAgentState) -> TravelAgentState:
        profile = state.profile
        destination = profile.destination or "东京"

        hotel = hotel_area_recommendation_tool(destination, profile.preferences)
        state.logistics.hotel_area.append(
            ToolObservation(
                tool_name="hotel_area_recommendation_tool",
                input_data={"city": destination, "preferences": profile.preferences},
                output_data=asdict(hotel),
            )
        )
        state.logistics.area_advice.append(hotel.recommendation)
        state.itinerary.hotel_area_recommendation = hotel.recommendation

        weather = weather_tool(destination, profile.departure_date)
        state.logistics.weather.append(
            ToolObservation(
                tool_name="weather_tool",
                input_data={"location": destination, "date": profile.departure_date},
                output_data=asdict(weather),
            )
        )

        categories = list(dict.fromkeys(profile.preferences + ["室内"]))
        for category in categories[:3]:
            poi_result = poi_search_tool(destination, category)
            state.logistics.pois.append(
                ToolObservation(
                    tool_name="poi_search_tool",
                    input_data={"city": destination, "category": category},
                    output_data=asdict(poi_result),
                )
            )

        areas = [day.area for day in state.itinerary.daily_plan] or [destination]
        for idx in range(len(areas) - 1):
            route = map_route_tool(areas[idx], areas[idx + 1])
            state.logistics.routes.append(
                ToolObservation(
                    tool_name="map_route_tool",
                    input_data={"origin": areas[idx], "destination": areas[idx + 1]},
                    output_data=asdict(route),
                )
            )

        if profile.budget:
            converted = currency_converter_tool(profile.budget, profile.budget_currency, "JPY")
            state.logistics.currency.append(
                ToolObservation(
                    tool_name="currency_converter_tool",
                    input_data={"amount": profile.budget, "from_currency": profile.budget_currency, "to_currency": "JPY"},
                    output_data=asdict(converted),
                )
            )

        state.add_log(
            "[Logistics] Called weather, hotel, {} poi queries, {} routes, {} currency conversions".format(
                len(categories[:3]), max(len(areas) - 1, 0), 1 if profile.budget else 0
            )
        )
        return state
