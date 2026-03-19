from __future__ import annotations

from contextlib import asynccontextmanager
import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from agents.discovery_agent import DiscoveryAgent
from agents.intent_agent import IntentAgent
from agents.planner_agent import PlannerAgent
from agents.crew_orchestrator import CrewOrchestrator
from config import get_settings
from engine.api_executor import APIExecutor
from engine.workflow_engine import WorkflowEngine
from integrations.jira_api import JiraAPI
from integrations.logistics_api import LogisticsAPI
from integrations.routing_api import RoutingAPI
from integrations.slack_api import SlackAPI
from integrations.weather_api import WeatherAPI
from memory.workflow_memory import WorkflowMemory
from schemas.workflow import WorkflowExecutionRequest, WorkflowExecutionResponse


settings = get_settings()

use_langgraph = os.getenv("USE_LANGGRAPH", "false").lower() == "true"

if use_langgraph:
    from engine.langgraph_workflow import LangGraphWorkflowEngine

    workflow_engine = LangGraphWorkflowEngine(
        discovery_agent=DiscoveryAgent(settings),
        intent_agent=IntentAgent(settings),
        planner_agent=PlannerAgent(settings),
        executor=APIExecutor(
            weather_api=WeatherAPI(settings),
            routing_api=RoutingAPI(settings),
            logistics_api=LogisticsAPI(settings),
            jira_api=JiraAPI(settings),
            slack_api=SlackAPI(settings),
        ),
        workflow_memory=WorkflowMemory(settings),
    )
else:
    workflow_engine = WorkflowEngine(
        discovery_agent=DiscoveryAgent(settings),
        intent_agent=IntentAgent(settings),
        planner_agent=PlannerAgent(settings),
        crew_orchestrator=CrewOrchestrator(settings),
        executor=APIExecutor(
            weather_api=WeatherAPI(settings),
            routing_api=RoutingAPI(settings),
            logistics_api=LogisticsAPI(settings),
            jira_api=JiraAPI(settings),
            slack_api=SlackAPI(settings),
        ),
        workflow_memory=WorkflowMemory(settings),
    )


@asynccontextmanager
async def lifespan(app: FastAPI):
    await workflow_engine.initialize()
    yield


app = FastAPI(
    title=settings.app_name,
    version="1.0.0",
    lifespan=lifespan,
    description="Agentic AI system for dynamic API workflow orchestration.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok", "environment": settings.app_env}


@app.get("/api/registry")
async def get_registry() -> dict:
    return {
        service: [endpoint.model_dump(mode="json") for endpoint in endpoints]
        for service, endpoints in workflow_engine.registry.items()
    }


@app.post("/api/registry/discover")
async def rediscover_registry() -> dict:
    registry = await workflow_engine.rediscover()
    return {
        service: [endpoint.model_dump(mode="json") for endpoint in endpoints]
        for service, endpoints in registry.items()
    }


@app.post("/api/workflows/execute", response_model=WorkflowExecutionResponse)
async def execute_workflow(request: WorkflowExecutionRequest) -> WorkflowExecutionResponse:
    return await workflow_engine.execute_prompt(request.prompt, request.context)


@app.get("/api/workflows/history")
async def workflow_history(limit: int = 20) -> list[dict]:
    return [item.model_dump(mode="json") for item in workflow_engine.history(limit=limit)]
