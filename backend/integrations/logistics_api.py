from __future__ import annotations

from typing import Any
from urllib.parse import urlparse

import httpx

from config import Settings


class LogisticsAPI:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    async def update_shipment_route(self, payload: dict[str, Any]) -> dict[str, Any]:
        shipment_id = payload.get("shipment_id") or "demo-shipment"
        new_route = payload.get("new_route", {})
        weather = payload.get("weather", {})

        if self.settings.shippo_route_update_url and not self._is_shippo_url(self.settings.shippo_route_update_url):
            headers = {"Content-Type": "application/json"}

            try:
                async with httpx.AsyncClient(timeout=20.0) as client:
                    response = await client.post(
                        self.settings.shippo_route_update_url,
                        headers=headers,
                        json={
                            "shipment_id": shipment_id,
                            "new_route": new_route,
                            "weather": weather,
                        },
                    )
                    response.raise_for_status()
                    return {
                        "provider": "custom-logistics-webhook",
                        "shipment_id": shipment_id,
                        "status": "updated",
                        "result": response.json() if response.content else {},
                    }
            except httpx.HTTPError as exc:
                return {
                    "provider": "demo-fallback",
                    "shipment_id": shipment_id,
                    "status": "simulated-update",
                    "message": "Custom logistics webhook failed; simulated shipment update returned.",
                    "new_route": new_route,
                    "weather": weather,
                    "upstream_error": str(exc),
                }

        if not self.settings.shippo_api_key:
            return {
                "provider": "demo",
                "shipment_id": shipment_id,
                "status": "simulated-update",
                "message": "Shipment route update simulated. Configure SHIPPO_ROUTE_UPDATE_URL for a live write-back.",
                "new_route": new_route,
            }

        headers = {
            "Authorization": f"ShippoToken {self.settings.shippo_api_key}",
            "Content-Type": "application/json",
        }
        try:
            async with httpx.AsyncClient(timeout=20.0) as client:
                response = await client.get(
                    f"{self.settings.shippo_base_url}/shipments/{shipment_id}",
                    headers=headers,
                )
                response.raise_for_status()
                shipment = response.json()
        except httpx.HTTPError as exc:
            return {
                "provider": "demo-fallback",
                "shipment_id": shipment_id,
                "status": "simulated-update",
                "message": "Shippo request failed; simulated shipment update returned.",
                "new_route": new_route,
                "weather": weather,
                "upstream_error": str(exc),
            }

        return {
            "provider": "shippo",
            "shipment_id": shipment_id,
            "status": "validated",
            "message": "Shippo shipment retrieved successfully. Add SHIPPO_ROUTE_UPDATE_URL to persist route changes in a downstream logistics service.",
            "shipment": shipment,
            "proposed_route": new_route,
            "weather": weather,
        }

    def _is_shippo_url(self, value: str) -> bool:
        try:
            host = (urlparse(value).hostname or "").lower()
            return host.endswith("goshippo.com")
        except ValueError:
            return False
