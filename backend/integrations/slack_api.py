from __future__ import annotations

from typing import Any

import httpx

from config import Settings


class SlackAPI:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    async def send_message(self, payload: dict[str, Any]) -> dict[str, Any]:
        channel = payload.get("channel") or self.settings.slack_default_channel or "#general"
        text = payload.get("text") or "Workflow update from Intelligent API Orchestrator"
        blocks = payload.get("blocks")

        if not self.settings.slack_bot_token:
            return {
                "provider": "demo",
                "channel": channel,
                "text": text,
                "status": "simulated-sent",
                "notes": "Slack token not configured. Message delivery simulated.",
                "blocks": blocks or {},
            }

        json_payload: dict[str, Any] = {
            "channel": channel,
            "text": text,
        }
        if blocks:
            json_payload["blocks"] = [
                {
                    "type": "section",
                    "text": {
                        "type": "mrkdwn",
                        "text": f"```{blocks}```",
                    },
                }
            ]

        headers = {
            "Authorization": f"Bearer {self.settings.slack_bot_token}",
            "Content-Type": "application/json; charset=utf-8",
        }

        try:
            async with httpx.AsyncClient(timeout=20.0) as client:
                response = await client.post(
                    "https://slack.com/api/chat.postMessage",
                    headers=headers,
                    json=json_payload,
                )
                response.raise_for_status()
                data = response.json()
        except httpx.HTTPError as exc:
            return {
                "provider": "demo-fallback",
                "channel": channel,
                "text": text,
                "status": "failed",
                "notes": "Slack request failed. Message delivery simulated as failed.",
                "upstream_error": str(exc),
            }

        return {
            "provider": "slack",
            "channel": channel,
            "text": text,
            "status": "sent" if data.get("ok") else "failed",
            "ts": data.get("ts"),
            "response": data,
        }
