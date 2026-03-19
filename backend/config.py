import os
from functools import lru_cache
from pathlib import Path
from typing import Annotated

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict


BASE_DIR = Path(__file__).resolve().parent


class Settings(BaseSettings):
    APP_NAME: str = "Intelligent API Orchestrator"
    ENVIRONMENT: str = "development"
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./workflow_memory.db")
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")

    app_name: str = "Intelligent API Orchestrator"
    app_env: str = "development"

    groq_api_key: str = ""
    groq_model: str = "llama3-70b-8192"
    groq_base_url: str = "https://api.groq.com/openai/v1"

    database_url: str = "sqlite:///./workflow_memory.db"

    openweather_api_key: str = ""
    openweather_base_url: str = "https://api.openweathermap.org/data/2.5"

    openrouteservice_api_key: str = ""
    openrouteservice_base_url: str = "https://api.openrouteservice.org/v2"

    shippo_api_key: str = ""
    shippo_base_url: str = "https://api.goshippo.com"
    shippo_route_update_url: str = ""

    jira_base_url: str = ""
    jira_email: str = ""
    jira_api_token: str = ""
    jira_project_key: str = ""

    slack_bot_token: str = ""
    slack_default_channel: str = ""

    allowed_origins: Annotated[list[str], NoDecode] = Field(
        default_factory=lambda: ["http://localhost:5173", "http://127.0.0.1:5173"]
    )

    default_latitude: float = 40.7128
    default_longitude: float = -74.0060
    default_origin: str = "-74.0060,40.7128"
    default_destination: str = "-118.2437,34.0522"

    weather_spec: str = str(BASE_DIR / "registry_specs" / "weather.yaml")
    routing_spec: str = str(BASE_DIR / "registry_specs" / "routing.yaml")
    logistics_spec: str = str(BASE_DIR / "registry_specs" / "logistics.yaml")
    jira_spec: str = str(BASE_DIR / "registry_specs" / "jira.yaml")
    slack_spec: str = str(BASE_DIR / "registry_specs" / "slack.yaml")

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @field_validator("allowed_origins", mode="before")
    @classmethod
    def split_origins(cls, value: str | list[str]) -> list[str]:
        if isinstance(value, list):
            return value
        if not value:
            return []
        return [item.strip() for item in value.split(",") if item.strip()]


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
