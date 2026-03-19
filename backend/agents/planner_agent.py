from __future__ import annotations

import json
import re
from typing import Any

import httpx

from config import Settings
from schemas.workflow import (
    IntentAnalysis,
    ReasoningEntry,
    RegistryEndpoint,
    WorkflowPlan,
    WorkflowStep,
)


class PlannerAgent:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    async def plan(
        self,
        prompt: str,
        intent: IntentAnalysis,
        registry: dict[str, list[RegistryEndpoint]],
        memory_match: dict[str, Any] | None,
        context: dict[str, Any],
    ) -> WorkflowPlan:
        if memory_match and memory_match.get("similarity", 0.0) >= 0.72:
            reused_plan = WorkflowPlan.model_validate(memory_match["plan"])
            if self._memory_plan_is_compatible(reused_plan, intent, prompt):
                reused_plan.prompt = prompt
                reused_plan.reused_from_memory = True
                reused_plan.reasoning.append(
                    ReasoningEntry(
                        message=(
                            f"Reused a similar workflow from memory with similarity {memory_match['similarity']:.2f}."
                        ),
                        category="memory",
                        confidence=memory_match["similarity"],
                    )
                )
                return reused_plan

        if self.settings.groq_api_key:
            llm_plan = await self._plan_with_llm(prompt, intent, registry, context)
            if llm_plan is not None:
                return llm_plan

        return self._fallback_plan(prompt, intent, registry, memory_match)

    async def _plan_with_llm(
        self,
        prompt: str,
        intent: IntentAnalysis,
        registry: dict[str, list[RegistryEndpoint]],
        context: dict[str, Any],
    ) -> WorkflowPlan | None:
        registry_prompt = {
            service: [endpoint.model_dump() for endpoint in endpoints]
            for service, endpoints in registry.items()
        }
        system_prompt = (
            "You are a workflow planner. Build a valid JSON object with keys summary, confidence, reasoning, steps. "
            "Each step must include id, service, action, endpoint, purpose, reason, depends_on, input_mapping, condition, output_key. "
            "Only use services present in the registry and prefer weather, routing, logistics, jira, slack, or logic steps when relevant."
        )
        user_prompt = {
            "prompt": prompt,
            "intent": intent.model_dump(),
            "registry": registry_prompt,
            "context": context,
        }
        payload = {
            "model": self.settings.groq_model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": json.dumps(user_prompt)},
            ],
            "temperature": 0.15,
        }
        headers = {
            "Authorization": f"Bearer {self.settings.groq_api_key}",
            "Content-Type": "application/json",
        }

        try:
            async with httpx.AsyncClient(timeout=45.0) as client:
                response = await client.post(
                    f"{self.settings.groq_base_url}/chat/completions",
                    headers=headers,
                    json=payload,
                )
                response.raise_for_status()
        except httpx.HTTPError:
            return None

        content = response.json()["choices"][0]["message"]["content"]
        parsed = self._extract_json(content)
        if not parsed:
            return None

        try:
            steps = [WorkflowStep(**step) for step in parsed.get("steps", [])]
            return WorkflowPlan(
                prompt=prompt,
                summary=parsed.get("summary", intent.objective),
                reused_from_memory=False,
                confidence=float(parsed.get("confidence", intent.confidence)),
                reasoning=[ReasoningEntry(**item) for item in parsed.get("reasoning", [])],
                steps=steps,
            )
        except (TypeError, ValueError):
            return None

    def _fallback_plan(
        self,
        prompt: str,
        intent: IntentAnalysis,
        registry: dict[str, list[RegistryEndpoint]],
        memory_match: dict[str, Any] | None,
    ) -> WorkflowPlan:
        reasoning = list(intent.reasoning)
        steps: list[WorkflowStep] = []
        lowered = prompt.lower()
        severe_conditions = self._derive_weather_conditions(prompt)
        candidate_services = set(intent.candidate_services)

        wants_weather = "weather" in candidate_services or any(
            keyword in lowered
            for keyword in ["weather", "climate", "forecast", "temperature", "humidity", "rain", "storm", "snow"]
        )
        wants_routing = "routing" in candidate_services or any(
            keyword in lowered for keyword in ["route", "reroute", "detour", "optimize", "safer route", "optimization"]
        )
        is_optimized = "optimize" in lowered or "optimization" in lowered
        wants_logistics = "logistics" in candidate_services or any(
            keyword in lowered for keyword in ["shipment", "delivery", "shippo", "order"]
        )
        is_conditional = any(
            keyword in lowered for keyword in [" if ", " when ", " unless ", "provided that", "only if"]
        )
        has_weather_step = False
        has_condition_step = False

        if wants_weather and "weather" in registry:
            steps.append(
                WorkflowStep(
                    id="step_weather",
                    service="weather",
                    action="get_current_weather",
                    endpoint=self._find_endpoint(registry, "weather", "weather"),
                    purpose="Fetch current weather conditions for the shipment path.",
                    reason="Weather must be checked before deciding whether a reroute is needed.",
                    input_mapping={
                        "location": intent.entities.get("location"),
                        "latitude": "$input.latitude",
                        "longitude": "$input.longitude",
                    },
                    output_key="weather_snapshot",
                )
            )
            has_weather_step = True

        if has_weather_step and is_conditional:
            steps.append(
                WorkflowStep(
                    id="step_condition",
                    service="logic",
                    action="check_condition",
                    endpoint="logic.check_condition",
                    purpose="Determine whether the weather meets the reroute threshold.",
                    reason="The workflow should only reroute when a severe weather condition is detected.",
                    depends_on=["step_weather"],
                    input_mapping={
                        "value": "$weather_snapshot.condition",
                        "matches": severe_conditions,
                    },
                    output_key="condition_check",
                )
            )
            has_condition_step = True

        if wants_routing and "routing" in registry:
            route_dependencies: list[str] = []
            if has_condition_step:
                route_dependencies.append("step_condition")
            elif has_weather_step:
                route_dependencies.append("step_weather")

            steps.append(
                WorkflowStep(
                    id="step_route",
                    service="routing",
                    action="compute_alternative_route",
                    endpoint=self._find_endpoint(registry, "routing", "route"),
                    purpose="Compute an alternative route that avoids the current weather risk.",
                    reason="Routing is only needed when the weather gate indicates a reroute.",
                    depends_on=route_dependencies,
                    input_mapping={
                        "origin": "$input.origin",
                        "destination": "$input.destination",
                        "avoid_condition": "$weather_snapshot.condition",
                        "optimize": is_optimized,
                    },
                    condition=(
                        {
                            "path": "condition_check.matched",
                            "operator": "==",
                            "value": True,
                        }
                        if has_condition_step
                        else None
                    ),
                    output_key="route_plan",
                )
            )

        if wants_logistics and "logistics" in registry:
            logistics_dependencies: list[str] = []
            if any(step.id == "step_route" for step in steps):
                logistics_dependencies.append("step_route")
            elif has_condition_step:
                logistics_dependencies.append("step_condition")

            steps.append(
                WorkflowStep(
                    id="step_logistics",
                    service="logistics",
                    action="update_shipment_route",
                    endpoint=self._find_endpoint(registry, "logistics", "route"),
                    purpose="Persist the reroute decision in the shipment system.",
                    reason="Shipment orchestration is incomplete unless the route update reaches the logistics platform.",
                    depends_on=logistics_dependencies,
                    input_mapping={
                        "shipment_id": intent.entities.get("shipment_id") or "$input.shipment_id",
                        "new_route": "$route_plan",
                        "weather": "$weather_snapshot",
                    },
                    condition=(
                        {
                            "path": "condition_check.matched",
                            "operator": "==",
                            "value": True,
                        }
                        if has_condition_step
                        else None
                    ),
                    output_key="shipment_update",
                )
            )

        if "jira" in registry and any(word in lowered for word in ["jira", "ticket", "issue", "backlog", "sprint"]):
            steps.append(
                WorkflowStep(
                    id="step_jira",
                    service="jira",
                    action="fetch_project_updates",
                    endpoint=self._find_endpoint(registry, "jira", "issue"),
                    purpose="Fetch Jira issue updates relevant to the request.",
                    reason="Jira was selected because the prompt references issue tracking updates.",
                    input_mapping={
                        "project_key": "$input.project_key",
                        "jql": "$input.jql",
                        "limit": "$input.limit",
                    },
                    output_key="jira_updates",
                )
            )

        if "slack" in registry and any(word in lowered for word in ["slack", "notify", "notification", "message", "channel"]):
            depends_on: list[str] = []
            if any(step.id == "step_jira" for step in steps):
                depends_on.append("step_jira")
            elif any(step.id == "step_logistics" for step in steps):
                depends_on.append("step_logistics")

            steps.append(
                WorkflowStep(
                    id="step_slack",
                    service="slack",
                    action="send_message",
                    endpoint=self._find_endpoint(registry, "slack", "message"),
                    purpose="Send an automated notification to Slack with workflow outcomes.",
                    reason="Slack was selected because the prompt requests communication or status notifications.",
                    depends_on=depends_on,
                    input_mapping={
                        "channel": "$input.slack_channel",
                        "text": "$input.slack_text",
                        "blocks": {
                            "workflow": prompt,
                            "jira_updates": "$jira_updates",
                            "shipment_update": "$shipment_update",
                        },
                    },
                    output_key="slack_notification",
                )
            )

        if memory_match:
            reasoning.append(
                ReasoningEntry(
                    message=(
                        f"A similar workflow was found in memory with similarity {memory_match['similarity']:.2f}, "
                        "but the planner generated a fresh workflow because similarity was below the reuse threshold."
                    ),
                    category="memory",
                    confidence=memory_match["similarity"],
                )
            )

        reasoning.append(
            ReasoningEntry(
                message=(
                    "Planner adapted workflow shape to prompt intent, adding conditional weather gating only when the request includes explicit conditions."
                ),
                category="planning",
                confidence=0.82,
            )
        )

        if len(steps) == 1 and steps[0].service == "weather":
            summary = "Fetch current weather conditions for the requested location."
        elif any(step.service == "routing" for step in steps) and any(step.service == "logistics" for step in steps):
            summary = "Inspect weather, compute a safer route when needed, and update the shipment system."
        elif any(step.service == "routing" for step in steps):
            summary = "Analyze weather signals and compute a safer route between origin and destination."
        elif steps:
            summary = "Execute the requested multi-API workflow based on prompt intent."
        else:
            summary = "No executable steps were generated from the prompt."

        return WorkflowPlan(
            prompt=prompt,
            summary=summary,
            reused_from_memory=False,
            confidence=max(intent.confidence, 0.8),
            reasoning=reasoning,
            steps=steps,
        )

    def _find_endpoint(
        self,
        registry: dict[str, list[RegistryEndpoint]],
        service: str,
        keyword: str,
    ) -> str:
        endpoints = registry.get(service, [])
        for endpoint in endpoints:
            haystack = f"{endpoint.operation_id} {endpoint.summary} {endpoint.path}".lower()
            if keyword.lower() in haystack:
                return endpoint.operation_id
        return f"{service}.{keyword}"

    def _derive_weather_conditions(self, prompt: str) -> list[str]:
        lowered = prompt.lower()
        conditions = ["rain", "storm"]
        for item in ["snow", "hail", "thunderstorm", "heavy rain"]:
            if item in lowered and item not in conditions:
                conditions.append(item)
        return conditions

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

    def _memory_plan_is_compatible(
        self,
        plan: WorkflowPlan,
        intent: IntentAnalysis,
        prompt: str,
    ) -> bool:
        candidate_services = set(intent.candidate_services)
        non_logic_services = {step.service for step in plan.steps if step.service != "logic"}
        if candidate_services and not non_logic_services.issubset(candidate_services):
            return False

        lowered = f" {prompt.lower()} "
        is_conditional = any(
            keyword in lowered for keyword in [" if ", " when ", " unless ", "provided that", "only if"]
        )
        has_condition_gate = any(
            step.service == "logic" and step.action == "check_condition" for step in plan.steps
        )
        if has_condition_gate and not is_conditional:
            return False

        return True
