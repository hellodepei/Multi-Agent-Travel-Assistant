from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from app.tools.providers.weather_provider import AmapWeatherProvider


@dataclass
class WeatherToolInput:
    location: str
    date: Optional[str]


@dataclass
class WeatherToolOutput:
    location: str
    date: Optional[str]
    summary: str
    temperature_range: str
    precipitation_probability: float
    suitable_for_outdoor: bool
    source: str
    warning: Optional[str] = None
    fallback_used: bool = False


def weather_tool(location: str, date: Optional[str]) -> WeatherToolOutput:
    provider = AmapWeatherProvider()
    try:
        result = provider.get_weather(location, date)
    except Exception as exc:  # pragma: no cover - network error fallback
        result = None
        warning = "Weather API error: {}. Fallback weather data used.".format(exc)
    else:
        warning = result.warning

    if not result or not result.success:
        return WeatherToolOutput(
            location=location,
            date=date,
            summary="多云，局部晴朗",
            temperature_range="20-28C",
            precipitation_probability=0.2,
            suitable_for_outdoor=True,
            source="fallback",
            warning=warning or (result.warning if result else None),
            fallback_used=True,
        )

    data = result.data
    return WeatherToolOutput(
        location=str(data.get("resolved_location", location)),
        date=date,
        summary=str(data["summary"]),
        temperature_range=str(data["temperature_range"]),
        precipitation_probability=float(data.get("precipitation_probability", 0.0)),
        suitable_for_outdoor=bool(data.get("suitable_for_outdoor", True)),
        source=result.source,
        warning=result.warning,
        fallback_used=result.fallback_used,
    )

