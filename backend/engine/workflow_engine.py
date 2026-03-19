from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from agents.discovery_agent import DiscoveryAgent
from agents.intent_agent import IntentAgent
from agents.planner_agent import PlannerAgent
from agents.crew_orchestrator import CrewOrchestrator
from engine.api_executor import APIExecutor
from memory.workflow_memory import WorkflowMemory
from schemas.workflow import HistoricalExecution, WorkflowExecutionResponse, WorkflowPlan, ReasoningEntry, WorkflowStep

class WorkflowEngine:
    def __init__(
        self,
        discovery_agent: DiscoveryAgent,
        intent_agent: IntentAgent,
        planner_agent: PlannerAgent,
        executor: APIExecutor,
        workflow_memory: WorkflowMemory,
        crew_orchestrator: CrewOrchestrator | None = None,
    ) -> None:
        self.discovery_agent = discovery_agent
        self.intent_agent = intent_agent
        self.planner_agent = planner_agent
        self.crew_orchestrator = crew_orchestrator
        self.executor = executor
        self.workflow_memory = workflow_memory
        self.registry: dict[str, list] = {}

    async def initialize(self) -> None:
        self.workflow_memory.init_db()
        self.registry = await self.discovery_agent.discover()

    async def rediscover(self) -> dict[str, list]:
        self.registry = await self.discovery_agent.discover()
        return self.registry

    async def execute_prompt(
        self,
        prompt: str,
        context: dict[str, Any],
    ) -> WorkflowExecutionResponse:
        started_at = datetime.now(timezone.utc)
        
        # Determine whether to use CrewAI for planning
        use_crew = context.get("use_crew", False)
        
        if use_crew and self.crew_orchestrator:
            # Multi-agent collaborative planning with CrewAI
            plan = await self.crew_orchestrator.run(prompt, context)
        else:
            # Traditional sequential planning
            memory_match = self.workflow_memory.find_similar(prompt)
            intent = await self.intent_agent.analyze(prompt, self.registry, context)
            plan = await self.planner_agent.plan(prompt, intent, self.registry, memory_match, context)
            
        results, _ = await self.executor.execute(plan, context)
        completed_at = datetime.now(timezone.utc)
        failed = any(result.status == "failed" for result in results)
        status = "failed" if failed else "success"
        execution_id = self.workflow_memory.save_execution(
            prompt=prompt,
            summary=plan.summary,
            plan=plan.model_dump(mode="json"),
            results=[result.model_dump(mode="json") for result in results],
            reasoning=[item.model_dump(mode="json") for item in plan.reasoning],
            status=status,
            created_at=started_at,
        )
        self.workflow_memory.save_workflow(prompt, plan.model_dump(mode="json"), status == "success")

        return WorkflowExecutionResponse(
            execution_id=execution_id,
            plan=plan,
            results=results,
            reasoning=plan.reasoning,
            reused_from_memory=plan.reused_from_memory,
            started_at=started_at,
            completed_at=completed_at,
        )

    def history(self, limit: int = 20) -> list[HistoricalExecution]:
        return self.workflow_memory.list_executions(limit=limit)
