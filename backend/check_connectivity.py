from __future__ import annotations

import httpx

from config import get_settings


def mask_status(value: str) -> str:
    return "set" if bool(value) else "missing"


def main() -> None:
    s = get_settings()

    print("== Credentials ==")
    print("OPENWEATHER_API_KEY", mask_status(s.openweather_api_key))
    print("OPENROUTESERVICE_API_KEY", mask_status(s.openrouteservice_api_key))
    print("SHIPPO_API_KEY", mask_status(s.shippo_api_key))
    print("JIRA_BASE_URL", mask_status(s.jira_base_url))
    print("JIRA_EMAIL", mask_status(s.jira_email))
    print("JIRA_API_TOKEN", mask_status(s.jira_api_token))
    print("SLACK_BOT_TOKEN", mask_status(s.slack_bot_token))

    print("\n== Connectivity ==")

    try:
        r = httpx.get(
            f"{s.openweather_base_url}/weather",
            params={"appid": s.openweather_api_key, "q": "Coimbatore", "units": "metric"},
            timeout=20,
        )
        print("OpenWeather", r.status_code)
    except Exception as exc:
        print("OpenWeather ERROR", str(exc))

    try:
        r = httpx.post(
            f"{s.openrouteservice_base_url}/directions/driving-car/geojson",
            headers={"Authorization": s.openrouteservice_api_key, "Content-Type": "application/json"},
            json={"coordinates": [[-87.6298, 41.8781], [-71.0589, 42.3601]], "instructions": False},
            timeout=25,
        )
        print("OpenRouteService", r.status_code)
    except Exception as exc:
        print("OpenRouteService ERROR", str(exc))

    try:
        r = httpx.get(
            f"{s.shippo_base_url}/shipments?page=1&results=1",
            headers={"Authorization": f"ShippoToken {s.shippo_api_key}", "Content-Type": "application/json"},
            timeout=20,
        )
        print("Shippo", r.status_code)
    except Exception as exc:
        print("Shippo ERROR", str(exc))

    if s.jira_base_url and s.jira_email and s.jira_api_token:
        try:
            r = httpx.get(
                f"{s.jira_base_url.rstrip('/')}/rest/api/3/myself",
                auth=(s.jira_email, s.jira_api_token),
                timeout=20,
            )
            print("Jira", r.status_code)
        except Exception as exc:
            print("Jira ERROR", str(exc))
    else:
        print("Jira SKIPPED")

    if s.slack_bot_token:
        try:
            r = httpx.post(
                "https://slack.com/api/auth.test",
                headers={"Authorization": f"Bearer {s.slack_bot_token}"},
                timeout=20,
            )
            ok = False
            try:
                ok = bool(r.json().get("ok"))
            except Exception:
                ok = False
            print("Slack", r.status_code, ok)
        except Exception as exc:
            print("Slack ERROR", str(exc))
    else:
        print("Slack SKIPPED")


if __name__ == "__main__":
    main()
