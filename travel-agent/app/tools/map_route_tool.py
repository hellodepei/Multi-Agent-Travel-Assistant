from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from app.tools.providers.map_provider import AmapMapProvider


@dataclass
class MapRouteInput:
    origin: str
    destination: str


@dataclass
class MapRouteOutput:
    origin: str
    destination: str
    duration_minutes: int
    distance_km: float
    recommended_mode: str
    source: str
    warning: Optional[str] = None
    fallback_used: bool = False


def map_route_tool(origin: str, destination: str) -> MapRouteOutput:
    provider = AmapMapProvider()
    try:
        result = provider.get_route(origin, destination)
    except Exception as exc:  # pragma: no cover - network error fallback
        result = None
        warning = "Map API error: {}. Fallback route estimate used.".format(exc)
    else:
        warning = result.warning

    if not result or not result.success:
        duration = 5 if origin == destination else 20
        mode = "步行" if origin == destination else "公共交通"
        if any(area in origin + destination for area in ["机场", "迪士尼", "台场", "环球影城"]):
            duration = 45
            mode = "地铁/城际交通"
        return MapRouteOutput(
            origin=origin,
            destination=destination,
            duration_minutes=duration,
            distance_km=round(duration * 0.55, 2),
            recommended_mode=mode,
            source="fallback",
            warning=warning or (result.warning if result else None),
            fallback_used=True,
        )

    data = result.data
    return MapRouteOutput(
        origin=str(data.get("resolved_origin", origin)),
        destination=str(data.get("resolved_destination", destination)),
        duration_minutes=int(data["duration_minutes"]),
        distance_km=float(data["distance_km"]),
        recommended_mode=str(data["recommended_mode"]),
        source=result.source,
        warning=result.warning,
        fallback_used=result.fallback_used,
    )

