from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, Optional, Tuple

from app.config import get_settings
from app.tools.providers.common import ProviderResult, build_client


BAD_OUTDOOR_KEYWORDS = ("雨", "雷", "暴", "雪", "冰雹", "台风", "沙尘")


def _parse_location(raw: str) -> Tuple[Optional[float], Optional[float]]:
    if not raw or "," not in raw:
        return None, None
    lon_str, lat_str = raw.split(",", 1)
    try:
        return float(lon_str), float(lat_str)
    except ValueError:
        return None, None


def _is_outdoor_friendly(weather_text: str) -> bool:
    return not any(keyword in weather_text for keyword in BAD_OUTDOOR_KEYWORDS)


class AmapWeatherProvider:
    name = "amap"

    def __init__(self) -> None:
        self.settings = get_settings()

    def _geocode(self, location: str) -> Optional[Dict[str, Any]]:
        if not self.settings.weather_api_key:
            return None

        with build_client() as client:
            response = client.get(
                "{}/v3/geocode/geo".format(self.settings.weather_base_url.rstrip("/")),
                params={"address": location, "key": self.settings.weather_api_key},
            )
            response.raise_for_status()
            payload = response.json()
            geocodes = payload.get("geocodes", [])
            if not geocodes:
                return None
            return geocodes[0]

    def get_weather(self, location: str, date: Optional[str]) -> ProviderResult:
        if not self.settings.weather_api_key:
            return ProviderResult(
                success=False,
                source=self.name,
                warning="Missing WEATHER_API_KEY or MAP_API_KEY, fallback weather data used.",
                fallback_used=True,
                data={},
            )

        geocode = self._geocode(location)
        if not geocode:
            return ProviderResult(
                success=False,
                source=self.name,
                warning="AMap geocoding returned no result, fallback weather data used.",
                fallback_used=True,
                data={},
            )

        city_code = geocode.get("adcode") or geocode.get("citycode") or location
        resolved_location = geocode.get("formatted_address") or location

        with build_client() as client:
            if date:
                try:
                    request_date = datetime.fromisoformat(date).date()
                except ValueError:
                    request_date = None

                forecast_response = client.get(
                    "{}/v3/weather/weatherInfo".format(self.settings.weather_base_url.rstrip("/")),
                    params={
                        "city": city_code,
                        "extensions": "all",
                        "key": self.settings.weather_api_key,
                    },
                )
                forecast_response.raise_for_status()
                forecast_payload = forecast_response.json()
                forecasts = forecast_payload.get("forecasts", [])
                if forecasts:
                    casts = forecasts[0].get("casts", [])
                    matched_cast = None
                    if request_date:
                        matched_cast = next(
                            (
                                cast
                                for cast in casts
                                if cast.get("date") == request_date.isoformat()
                            ),
                            None,
                        )
                    if not matched_cast and casts:
                        matched_cast = casts[0]

                    if matched_cast:
                        weather_text = matched_cast.get("dayweather") or matched_cast.get("nightweather") or "未知"
                        day_temp = matched_cast.get("daytemp")
                        night_temp = matched_cast.get("nighttemp")
                        temperature_range = "{}-{}C".format(night_temp or "?", day_temp or "?")
                        return ProviderResult(
                            success=True,
                            source=self.name,
                            data={
                                "summary": weather_text,
                                "temperature_range": temperature_range,
                                "precipitation_probability": 0.75 if not _is_outdoor_friendly(weather_text) else 0.2,
                                "suitable_for_outdoor": _is_outdoor_friendly(weather_text),
                                "resolved_location": resolved_location,
                            },
                            raw={"geocoding": geocode, "forecast": matched_cast},
                        )

            live_response = client.get(
                "{}/v3/weather/weatherInfo".format(self.settings.weather_base_url.rstrip("/")),
                params={
                    "city": city_code,
                    "extensions": "base",
                    "key": self.settings.weather_api_key,
                },
            )
            live_response.raise_for_status()
            live_payload = live_response.json()
            lives = live_payload.get("lives", [])
            if not lives:
                return ProviderResult(
                    success=False,
                    source=self.name,
                    warning="AMap weather returned no result, fallback weather data used.",
                    fallback_used=True,
                    data={},
                )

            live = lives[0]
            temperature = live.get("temperature") or "?"
            weather_text = live.get("weather") or "未知"
            return ProviderResult(
                success=True,
                source=self.name,
                data={
                    "summary": weather_text,
                    "temperature_range": "{}-{}C".format(temperature, temperature),
                    "precipitation_probability": 0.75 if not _is_outdoor_friendly(weather_text) else 0.15,
                    "suitable_for_outdoor": _is_outdoor_friendly(weather_text),
                    "resolved_location": live.get("province") or resolved_location,
                },
                raw={"geocoding": geocode, "live": live},
            )
