from __future__ import annotations

import json
import re
from typing import Any

import httpx

from config import Settings
from schemas.workflow import IntentAnalysis, ReasoningEntry, RegistryEndpoint


class IntentAgent:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    async def analyze(
        self,
        prompt: str,
        registry: dict[str, list[RegistryEndpoint]],
        context: dict[str, Any],
    ) -> IntentAnalysis:
        registry_summary = {
            service: [endpoint.operation_id for endpoint in endpoints]
            for service, endpoints in registry.items()
        }

        if self.settings.groq_api_key:
            llm_result = await self._analyze_with_llm(prompt, registry_summary, context)
            if llm_result is not None:
                return llm_result

        return self._fallback_analysis(prompt, registry_summary)

    async def _analyze_with_llm(
        self,
        prompt: str,
        registry_summary: dict[str, list[str]],
        context: dict[str, Any],
    ) -> IntentAnalysis | None:
        system_prompt = (
            "You are an intent detection agent for an API orchestration platform. "
            "Return valid JSON only with keys: objective, entities, conditions, candidate_services, reasoning, confidence. "
            "reasoning must be a list of objects with message, category, confidence."
        )
        user_prompt = {
            "prompt": prompt,
            "context": context,
            "available_services": registry_summary,
        }

        payload = {
            "model": self.settings.groq_model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": json.dumps(user_prompt)},
            ],
            "temperature": 0.2,
        }
        headers = {
            "Authorization": f"Bearer {self.settings.groq_api_key}",
            "Content-Type": "application/json",
        }

        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    f"{self.settings.groq_base_url}/chat/completions",
                    headers=headers,
                    json=payload,
                )
                response.raise_for_status()
        except httpx.HTTPError:
            return None

        message = response.json()["choices"][0]["message"]["content"]
        parsed = self._extract_json(message)
        if not parsed:
            return None

        try:
            reasoning = [ReasoningEntry(**item) for item in parsed.get("reasoning", [])]
            return IntentAnalysis(
                prompt=prompt,
                objective=parsed.get("objective", prompt),
                entities=parsed.get("entities", {}),
                conditions=parsed.get("conditions", []),
                candidate_services=parsed.get("candidate_services", []),
                reasoning=reasoning,
                confidence=float(parsed.get("confidence", 0.0)),
            )
        except (TypeError, ValueError):
            return None

    def _fallback_analysis(
        self,
        prompt: str,
        registry_summary: dict[str, list[str]],
    ) -> IntentAnalysis:
        lowered = prompt.lower()
        entities: dict[str, Any] = {
            "shipment_id": self._extract_shipment_id(prompt),
            "location": self._extract_location(prompt),
        }
        conditions: list[str] = []
        candidate_services: list[str] = []
        reasoning: list[ReasoningEntry] = []

        if any(
            keyword in lowered
            for keyword in [
                "weather",
                "climate",
                "temperature",
                "forecast",
                "humidity",
                "rain",
                "storm",
                "snow",
            ]
        ):
            candidate_services.append("weather")
            conditions.append("Check active weather conditions before deciding the workflow path.")
            reasoning.append(
                ReasoningEntry(
                    message='Weather API selected because the prompt references climate, forecast, or weather conditions.',
                    category="selection",
                    confidence=0.89,
                )
            )

        if any(keyword in lowered for keyword in ["route", "reroute", "detour", "optimize", "safer route"]):
            candidate_services.append("routing")
            reasoning.append(
                ReasoningEntry(
                    message='Routing API selected because route optimization or rerouting is required.',
                    category="selection",
                    confidence=0.91,
                )
            )

        if any(keyword in lowered for keyword in ["shipment", "delivery", "shippo", "order"]):
            candidate_services.append("logistics")
            reasoning.append(
                ReasoningEntry(
                    message='Logistics API selected because the task updates shipment state or route metadata.',
                    category="selection",
                    confidence=0.88,
                )
            )

        if any(keyword in lowered for keyword in ["jira", "ticket", "issue", "backlog", "sprint"]):
            candidate_services.append("jira")
            reasoning.append(
                ReasoningEntry(
                    message='Jira API selected because the prompt references issues, tickets, or sprint workflows.',
                    category="selection",
                    confidence=0.9,
                )
            )

        if any(keyword in lowered for keyword in ["slack", "channel", "message", "notify", "notification"]):
            candidate_services.append("slack")
            reasoning.append(
                ReasoningEntry(
                    message='Slack API selected because the task requires sending a channel message or notification.',
                    category="selection",
                    confidence=0.9,
                )
            )

        available = set(registry_summary)
        candidate_services = [service for service in candidate_services if service in available]

        if not candidate_services:
            candidate_services = list(available)
            reasoning.append(
                ReasoningEntry(
                    message="No exact keyword match was found, so the planner will inspect all discovered services.",
                    category="fallback",
                    confidence=0.4,
                )
            )

        objective = prompt.strip().rstrip(".")
        return IntentAnalysis(
            prompt=prompt,
            objective=objective,
            entities={key: value for key, value in entities.items() if value},
            conditions=conditions,
            candidate_services=candidate_services,
            reasoning=reasoning,
            confidence=0.76,
        )

    def _extract_json(self, content: str) -> dict[str, Any] | None:
        try:
            return json.loads(content)
        except json.JSONDecodeError:
            match = re.search(r"\{.*\}", content, re.DOTALL)
            if not match:
                return None
            try:
                return json.loads(match.group(0))
            except json.JSONDecodeError:
                return None

    def _extract_shipment_id(self, prompt: str) -> str | None:
        match = re.search(r"(?:shipment|order)\s*(?:id)?[:#\s-]*([A-Za-z0-9_-]{4,})", prompt, re.IGNORECASE)
        return match.group(1) if match else None

    def _extract_location(self, prompt: str) -> str | None:
        match = re.search(r"(?:in|at|near)\s+([a-zA-Z][a-zA-Z\s-]{1,60})", prompt, re.IGNORECASE)
        if not match:
            return None
        return match.group(1).strip().rstrip("?.!,")
