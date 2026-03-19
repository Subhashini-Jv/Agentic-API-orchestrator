from __future__ import annotations

from typing import Any

import httpx

from config import Settings


class JiraAPI:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    async def fetch_project_updates(self, payload: dict[str, Any]) -> dict[str, Any]:
        project_key = payload.get("project_key") or self.settings.jira_project_key or "DEMO"
        jql = payload.get("jql") or f"project = {project_key} ORDER BY updated DESC"
        limit = int(payload.get("limit") or 10)

        if not (self.settings.jira_base_url and self.settings.jira_email and self.settings.jira_api_token):
            return {
                "provider": "demo",
                "project_key": project_key,
                "query": jql,
                "issues": [
                    {
                        "key": f"{project_key}-101",
                        "summary": "Simulated issue update",
                        "status": "In Progress",
                    },
                    {
                        "key": f"{project_key}-102",
                        "summary": "Route exception due to severe weather",
                        "status": "To Do",
                    },
                ],
                "notes": "Jira credentials missing. Returned simulated issue updates.",
            }

        base_url = self.settings.jira_base_url.rstrip("/")
        url = f"{base_url}/rest/api/3/search/jql"
        params = {
            "jql": jql,
            "maxResults": limit,
            "fields": "summary,status,updated",
        }

        try:
            async with httpx.AsyncClient(timeout=25.0) as client:
                response = await client.get(
                    url,
                    params=params,
                    auth=(self.settings.jira_email, self.settings.jira_api_token),
                )
                response.raise_for_status()
                data = response.json()
        except httpx.HTTPError as exc:
            return {
                "provider": "demo-fallback",
                "project_key": project_key,
                "query": jql,
                "issues": [],
                "notes": "Jira request failed. Returned fallback payload.",
                "upstream_error": str(exc),
            }

        issues = []
        for item in data.get("issues", []):
            fields = item.get("fields", {})
            issues.append(
                {
                    "key": item.get("key"),
                    "summary": fields.get("summary"),
                    "status": (fields.get("status") or {}).get("name"),
                    "updated": fields.get("updated"),
                }
            )

        return {
            "provider": "jira",
            "project_key": project_key,
            "query": jql,
            "issues": issues,
            "raw_total": data.get("total", len(issues)),
        }
