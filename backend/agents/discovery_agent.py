from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import httpx
import yaml

from config import Settings
from schemas.workflow import RegistryEndpoint


class DiscoveryAgent:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self._registry: dict[str, list[RegistryEndpoint]] = {}

    async def discover(self) -> dict[str, list[RegistryEndpoint]]:
        spec_sources = {
            "weather": self.settings.weather_spec,
            "routing": self.settings.routing_spec,
            "logistics": self.settings.logistics_spec,
            "jira": self.settings.jira_spec,
            "slack": self.settings.slack_spec,
        }
        registry: dict[str, list[RegistryEndpoint]] = {}

        for service, source in spec_sources.items():
            if not source:
                continue
            spec = await self._load_spec(source)
            endpoints = self._parse_spec(service, spec)
            registry[service] = endpoints

        self._registry = registry
        return registry

    def get_registry(self) -> dict[str, list[RegistryEndpoint]]:
        return self._registry

    async def _load_spec(self, source: str) -> dict[str, Any]:
        if source.startswith("http://") or source.startswith("https://"):
            async with httpx.AsyncClient(timeout=20.0) as client:
                response = await client.get(source)
                response.raise_for_status()
                raw_text = response.text
        else:
            raw_text = Path(source).read_text(encoding="utf-8")

        stripped = raw_text.lstrip()
        if stripped.startswith("{"):
            return json.loads(raw_text)
        return yaml.safe_load(raw_text)

    def _parse_spec(self, fallback_service: str, spec: dict[str, Any]) -> list[RegistryEndpoint]:
        service = spec.get("x-service-name", fallback_service)
        endpoints: list[RegistryEndpoint] = []

        for path, path_item in spec.get("paths", {}).items():
            for method, operation in path_item.items():
                if method.lower() not in {"get", "post", "put", "patch", "delete"}:
                    continue
                parameters = [
                    parameter.get("name", "") for parameter in operation.get("parameters", [])
                ]
                request_body = operation.get("requestBody", {})
                if request_body:
                    parameters.append("requestBody")

                endpoints.append(
                    RegistryEndpoint(
                        service=service,
                        operation_id=operation.get(
                            "operationId",
                            f"{service}_{method}_{path.strip('/').replace('/', '_')}",
                        ),
                        method=method.upper(),
                        path=path,
                        summary=operation.get("summary", operation.get("description", "")),
                        tags=operation.get("tags", []),
                        parameters=[item for item in parameters if item],
                    )
                )

        return endpoints
