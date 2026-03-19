from __future__ import annotations

from typing import Any

import httpx

from config import Settings


class WeatherAPI:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    async def get_current_weather(self, payload: dict[str, Any]) -> dict[str, Any]:
        override = payload.get("weather_override") or payload.get("condition")
        if override:
            return self._mock_weather(str(override), provider="override")

        if not self.settings.openweather_api_key:
            return self._mock_weather("clear", provider="demo")

        params = {
            "appid": self.settings.openweather_api_key,
            "units": "metric",
        }
        if payload.get("location"):
            params["q"] = payload["location"]
        else:
            params["lat"] = payload.get("latitude") or self.settings.default_latitude
            params["lon"] = payload.get("longitude") or self.settings.default_longitude

        try:
            async with httpx.AsyncClient(timeout=20.0) as client:
                response = await client.get(f"{self.settings.openweather_base_url}/weather", params=params)
                response.raise_for_status()
                data = response.json()
        except httpx.HTTPError as exc:
            fallback = self._mock_weather("clear", provider="demo-fallback")
            fallback["notes"] = "OpenWeather request failed; returned simulated weather to keep workflow running."
            fallback["upstream_error"] = str(exc)
            return fallback

        weather = (data.get("weather") or [{}])[0]
        main = data.get("main", {})
        wind = data.get("wind", {})
        return {
            "provider": "openweather",
            "condition": weather.get("main", "unknown").lower(),
            "description": weather.get("description", ""),
            "temperature_c": main.get("temp"),
            "wind_speed": wind.get("speed"),
            "location": data.get("name"),
            "raw": data,
        }

    def _mock_weather(self, condition: str, provider: str) -> dict[str, Any]:
        return {
            "provider": provider,
            "condition": condition.lower(),
            "description": f"Simulated {condition.lower()} conditions",
            "temperature_c": 20,
            "wind_speed": 6,
            "location": "Demo Corridor",
            "raw": {},
        }
