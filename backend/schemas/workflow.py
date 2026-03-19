from __future__ import annotations

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, Field


ExecutionStatus = Literal["pending", "success", "failed", "skipped"]


class ReasoningEntry(BaseModel):
    message: str
    category: str = "selection"
    confidence: float | None = None


class IntentAnalysis(BaseModel):
    prompt: str
    objective: str
    entities: dict[str, Any] = Field(default_factory=dict)
    conditions: list[str] = Field(default_factory=list)
    candidate_services: list[str] = Field(default_factory=list)
    reasoning: list[ReasoningEntry] = Field(default_factory=list)
    confidence: float = 0.0


class RegistryEndpoint(BaseModel):
    service: str
    operation_id: str
    method: str
    path: str
    summary: str
    tags: list[str] = Field(default_factory=list)
    parameters: list[str] = Field(default_factory=list)


class WorkflowStep(BaseModel):
    id: str
    service: str
    action: str
    endpoint: str
    purpose: str
    reason: str
    depends_on: list[str] = Field(default_factory=list)
    input_mapping: dict[str, Any] = Field(default_factory=dict)
    condition: dict[str, Any] | None = None
    output_key: str | None = None


class WorkflowPlan(BaseModel):
    prompt: str
    summary: str
    reused_from_memory: bool = False
    confidence: float = 0.0
    reasoning: list[ReasoningEntry] = Field(default_factory=list)
    steps: list[WorkflowStep] = Field(default_factory=list)


class WorkflowExecutionRequest(BaseModel):
    prompt: str
    context: dict[str, Any] = Field(default_factory=dict)


class StepExecutionResult(BaseModel):
    id: str
    service: str
    action: str
    status: ExecutionStatus
    reason: str
    request_payload: dict[str, Any] = Field(default_factory=dict)
    response_data: dict[str, Any] = Field(default_factory=dict)
    duration_ms: int = 0


class WorkflowExecutionResponse(BaseModel):
    execution_id: str
    plan: WorkflowPlan
    results: list[StepExecutionResult]
    reasoning: list[ReasoningEntry]
    reused_from_memory: bool
    started_at: datetime
    completed_at: datetime


class HistoricalExecution(BaseModel):
    execution_id: str
    prompt: str
    status: str
    created_at: datetime
    summary: str
