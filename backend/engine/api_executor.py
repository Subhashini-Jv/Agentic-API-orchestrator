from __future__ import annotations

import time
from typing import Any

from integrations.jira_api import JiraAPI
from integrations.logistics_api import LogisticsAPI
from integrations.routing_api import RoutingAPI
from integrations.slack_api import SlackAPI
from integrations.weather_api import WeatherAPI
from schemas.workflow import StepExecutionResult, WorkflowPlan, WorkflowStep


class APIExecutor:
    def __init__(
        self,
        weather_api: WeatherAPI,
        routing_api: RoutingAPI,
        logistics_api: LogisticsAPI,
        jira_api: JiraAPI,
        slack_api: SlackAPI,
    ) -> None:
        self.weather_api = weather_api
        self.routing_api = routing_api
        self.logistics_api = logistics_api
        self.jira_api = jira_api
        self.slack_api = slack_api

    async def execute(
        self,
        plan: WorkflowPlan,
        initial_context: dict[str, Any],
    ) -> tuple[list[StepExecutionResult], dict[str, Any]]:
        context: dict[str, Any] = {"input": initial_context}
        results: list[StepExecutionResult] = []

        for step in plan.steps:
            if step.condition and not self._evaluate_condition(step.condition, context):
                results.append(
                    StepExecutionResult(
                        id=step.id,
                        service=step.service,
                        action=step.action,
                        status="skipped",
                        reason="Step skipped because its runtime condition evaluated to false.",
                        request_payload=self._resolve_value(step.input_mapping, context),
                        response_data={},
                        duration_ms=0,
                    )
                )
                continue

            request_payload = self._resolve_value(step.input_mapping, context)
            started = time.perf_counter()

            try:
                response_data = await self._dispatch(step, request_payload)
                status = "success"
                reason = step.reason
            except Exception as exc:
                response_data = {"error": str(exc)}
                status = "failed"
                reason = f"Step failed while executing {step.service}.{step.action}."

            duration_ms = int((time.perf_counter() - started) * 1000)
            results.append(
                StepExecutionResult(
                    id=step.id,
                    service=step.service,
                    action=step.action,
                    status=status,
                    reason=reason,
                    request_payload=request_payload,
                    response_data=response_data,
                    duration_ms=duration_ms,
                )
            )

            if status == "success" and step.output_key:
                context[step.output_key] = response_data

        return results, context

    async def _dispatch(self, step: WorkflowStep, payload: dict[str, Any]) -> dict[str, Any]:
        if step.service == "weather":
            return await self.weather_api.get_current_weather(payload)
        if step.service == "routing":
            return await self.routing_api.compute_alternative_route(payload)
        if step.service == "logistics":
            return await self.logistics_api.update_shipment_route(payload)
        if step.service == "jira":
            return await self.jira_api.fetch_project_updates(payload)
        if step.service == "slack":
            return await self.slack_api.send_message(payload)
        if step.service == "logic" and step.action == "check_condition":
            return self._check_condition(payload)
        raise ValueError(f"Unsupported service/action: {step.service}.{step.action}")

    def _check_condition(self, payload: dict[str, Any]) -> dict[str, Any]:
        value = str(payload.get("value", "")).lower()
        matches = [str(item).lower() for item in payload.get("matches", [])]
        matched = any(match in value for match in matches)
        return {
            "matched": matched,
            "observed": value,
            "matches": matches,
        }

    def _resolve_value(self, value: Any, context: dict[str, Any]) -> Any:
        if isinstance(value, str) and value.startswith("$"):
            return self._lookup_path(context, value[1:])
        if isinstance(value, dict):
            return {key: self._resolve_value(item, context) for key, item in value.items()}
        if isinstance(value, list):
            return [self._resolve_value(item, context) for item in value]
        return value

    def _lookup_path(self, data: dict[str, Any], path: str) -> Any:
        current: Any = data
        for part in path.split("."):
            if isinstance(current, dict):
                current = current.get(part)
            else:
                return None
        return current

    def _evaluate_condition(self, condition: dict[str, Any], context: dict[str, Any]) -> bool:
        observed = self._lookup_path(context, condition.get("path", ""))
        operator = condition.get("operator", "==")
        expected = condition.get("value")

        if operator == "==":
            return observed == expected
        if operator == "!=":
            return observed != expected
        if operator == "in":
            return observed in expected
        return False
