from __future__ import annotations

import math
from typing import Any, Dict, Optional, Tuple

from app.config import get_settings
from app.tools.providers.common import ProviderResult, build_client


AREA_COORDINATE_HINTS: Dict[str, Tuple[float, float]] = {
    "上野": (35.7138, 139.7773),
    "浅草": (35.7148, 139.7967),
    "秋叶原": (35.6984, 139.7730),
    "池袋": (35.7295, 139.7109),
    "涩谷": (35.6595, 139.7005),
    "表参道": (35.6652, 139.7123),
    "台场": (35.6272, 139.7768),
    "银座": (35.6717, 139.7650),
    "东京站": (35.6812, 139.7671),
    "新宿": (35.6900, 139.7000),
    "京都站": (34.9855, 135.7585),
    "四条": (35.0037, 135.7593),
    "河原町": (35.0050, 135.7681),
    "祇园": (35.0037, 135.7788),
    "东山": (34.9948, 135.7850),
    "岚山": (35.0150, 135.6777),
    "难波": (34.6662, 135.5006),
    "梅田": (34.7055, 135.4983),
    "天王寺": (34.6456, 135.5138),
    "大阪站": (34.7025, 135.4959),
}


def _parse_location(raw: str) -> Tuple[Optional[float], Optional[float]]:
    if not raw or "," not in raw:
        return None, None
    lon_str, lat_str = raw.split(",", 1)
    try:
        return float(lon_str), float(lat_str)
    except ValueError:
        return None, None


def _haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    radius = 6371.0
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    d_phi = math.radians(lat2 - lat1)
    d_lambda = math.radians(lon2 - lon1)
    a = math.sin(d_phi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(d_lambda / 2) ** 2
    return 2 * radius * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def _normalize_area(text: str) -> str:
    value = (text or "").strip()
    for separator in ["/", "／", "|", "·", " - ", "-", "→", "至"]:
        if separator in value:
            value = value.split(separator, 1)[0].strip()
    return value


def _guess_coordinates(text: str) -> Optional[Tuple[float, float]]:
    normalized = _normalize_area(text)
    for key, coords in AREA_COORDINATE_HINTS.items():
        if key in normalized or normalized in key:
            return coords
    return None


class AmapMapProvider:
    name = "amap"

    def __init__(self) -> None:
        self.settings = get_settings()

    def _geocode(self, text: str) -> Optional[Dict[str, Any]]:
        if not self.settings.map_api_key:
            return None

        candidate_queries = []
        normalized = _normalize_area(text)
        if text:
            candidate_queries.append(text)
        if normalized and normalized not in candidate_queries:
            candidate_queries.append(normalized)

        with build_client() as client:
            for query in candidate_queries:
                response = client.get(
                    "{}/v3/geocode/geo".format(self.settings.map_base_url.rstrip("/")),
                    params={"address": query, "key": self.settings.map_api_key},
                )
                response.raise_for_status()
                payload = response.json()
                geocodes = payload.get("geocodes", [])
                if geocodes:
                    return geocodes[0]
        return None

    def _heuristic_route(self, origin: str, destination: str, reason: Optional[str] = None) -> ProviderResult:
        origin_guess = _guess_coordinates(origin)
        destination_guess = _guess_coordinates(destination)

        if origin_guess and destination_guess:
            direct_distance_km = round(
                _haversine_km(origin_guess[0], origin_guess[1], destination_guess[0], destination_guess[1]),
                2,
            )
        elif origin == destination:
            direct_distance_km = 0.8
        else:
            direct_distance_km = 6.0

        if direct_distance_km <= 1.5:
            recommended_mode = "步行"
            duration_minutes = max(8, int(round(direct_distance_km / 0.08)))
        elif direct_distance_km <= 10:
            recommended_mode = "地铁/步行"
            duration_minutes = max(15, int(round(direct_distance_km / 0.38)))
        else:
            recommended_mode = "地铁/城际交通"
            duration_minutes = max(35, int(round(direct_distance_km / 0.48)))

        return ProviderResult(
            success=True,
            source="heuristic",
            warning=reason,
            data={
                "duration_minutes": duration_minutes,
                "distance_km": direct_distance_km,
                "recommended_mode": recommended_mode,
                "resolved_origin": _normalize_area(origin),
                "resolved_destination": _normalize_area(destination),
            },
        )

    def get_route(self, origin: str, destination: str) -> ProviderResult:
        if not self.settings.map_api_key:
            return self._heuristic_route(origin, destination, "Missing MAP_API_KEY, heuristic route estimate used.")

        origin_geo = self._geocode(origin)
        destination_geo = self._geocode(destination)
        if not origin_geo or not destination_geo:
            return self._heuristic_route(origin, destination)

        origin_lon, origin_lat = _parse_location(str(origin_geo.get("location", "")))
        dest_lon, dest_lat = _parse_location(str(destination_geo.get("location", "")))
        if origin_lat is None or origin_lon is None or dest_lat is None or dest_lon is None:
            return self._heuristic_route(origin, destination)

        direct_distance_km = round(_haversine_km(origin_lat, origin_lon, dest_lat, dest_lon), 2)
        if direct_distance_km <= 2.0:
            endpoint = "/v3/direction/walking"
            recommended_mode = "步行"
        elif direct_distance_km <= 15:
            endpoint = "/v3/direction/driving"
            recommended_mode = "地铁/打车"
        else:
            endpoint = "/v3/direction/driving"
            recommended_mode = "地铁/城际交通"

        with build_client() as client:
            response = client.get(
                "{}{}".format(self.settings.map_base_url.rstrip("/"), endpoint),
                params={
                    "origin": "{},{}".format(origin_lon, origin_lat),
                    "destination": "{},{}".format(dest_lon, dest_lat),
                    "key": self.settings.map_api_key,
                },
            )
            response.raise_for_status()
            payload = response.json()
            paths = payload.get("route", {}).get("paths", [])

        if not paths:
            return self._heuristic_route(origin, destination)

        best_path = paths[0]
        distance_km = round(float(best_path.get("distance", 0.0)) / 1000.0, 2)
        duration_minutes = int(round(float(best_path.get("duration", 0.0)) / 60.0))
        if distance_km <= 2.0:
            recommended_mode = "步行"
        elif distance_km <= 15.0:
            recommended_mode = "地铁/打车"
        else:
            recommended_mode = "地铁/城际交通"

        return ProviderResult(
            success=True,
            source=self.name,
            data={
                "duration_minutes": max(duration_minutes, 1),
                "distance_km": max(distance_km, direct_distance_km),
                "recommended_mode": recommended_mode,
                "resolved_origin": origin_geo.get("formatted_address", _normalize_area(origin)),
                "resolved_destination": destination_geo.get("formatted_address", _normalize_area(destination)),
            },
            raw={"route": best_path},
        )

