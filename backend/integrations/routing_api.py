from __future__ import annotations

from typing import Any
from uuid import uuid4

import httpx

from config import Settings


class RoutingAPI:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    async def compute_alternative_route(self, payload: dict[str, Any]) -> dict[str, Any]:
        origin = self._parse_coordinate(payload.get("origin") or self.settings.default_origin)
        destination = self._parse_coordinate(payload.get("destination") or self.settings.default_destination)
        avoid_condition = payload.get("avoid_condition", "weather")
        optimize_route = payload.get("optimize", False)

        if not self.settings.openrouteservice_api_key:
            return {
                "provider": "demo",
                "route_id": str(uuid4()),
                "distance_km": 114.5 if not optimize_route else 98.2,
                "duration_min": 146 if not optimize_route else 122,
                "avoids": avoid_condition,
                "optimized": optimize_route,
                "geometry": [origin, destination],
                "notes": f"Simulated alternative route generated {'with optimization ' if optimize_route else ''}without an external routing key.",
            }

        headers = {
            "Authorization": self.settings.openrouteservice_api_key,
            "Content-Type": "application/json",
        }
        
        # OpenRouteService supports several preference values: fastest, shortest, recommended
        preference = "recommended" if optimize_route else "fastest"
        
        json_payload = {
            "coordinates": [origin, destination],
            "preference": preference,
            "instructions": False,
        }

        try:
            async with httpx.AsyncClient(timeout=25.0) as client:
                response = await client.post(
                    f"{self.settings.openrouteservice_base_url}/directions/driving-car/geojson",
                    headers=headers,
                    json=json_payload,
                )
                response.raise_for_status()
                data = response.json()
        except httpx.HTTPError as exc:
            return {
                "provider": "demo-fallback",
                "route_id": str(uuid4()),
                "distance_km": 114.5,
                "duration_min": 146,
                "avoids": avoid_condition,
                "optimized": optimize_route,
                "geometry": [origin, destination],
                "notes": "OpenRouteService request failed; returned simulated route to keep workflow running.",
                "upstream_error": str(exc),
            }

        feature = (data.get("features") or [{}])[0]
        properties = feature.get("properties", {}).get("summary", {})
        geometry = feature.get("geometry", {}).get("coordinates", [])
        return {
            "provider": "openrouteservice",
            "route_id": str(uuid4()),
            "distance_km": round(properties.get("distance", 0) / 1000, 2),
            "duration_min": round(properties.get("duration", 0) / 60, 2),
            "avoids": avoid_condition,
            "optimized": optimize_route,
            "geometry": geometry,
            "raw": data,
        }

    def _parse_coordinate(self, value: Any) -> list[float]:
        if isinstance(value, list) and len(value) == 2:
            return [float(value[0]), float(value[1])]
        if isinstance(value, str):
            left, right = value.split(",", maxsplit=1)
            return [float(left.strip()), float(right.strip())]
        raise ValueError("Origin and destination must be supplied as 'lon,lat' strings or numeric coordinate lists.")
