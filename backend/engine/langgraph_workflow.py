from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Annotated

from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langchain_core.messages import BaseMessage, HumanMessage
from pydantic import BaseModel, Field

from agents.discovery_agent import DiscoveryAgent
from agents.intent_agent import IntentAgent
from agents.planner_agent import PlannerAgent
from engine.api_executor import APIExecutor
from memory.workflow_memory import WorkflowMemory
from schemas.workflow import HistoricalExecution, WorkflowExecutionResponse


class WorkflowState(BaseModel):
    """State definition for LangGraph workflow."""
    prompt: str
    context: dict[str, Any]
    messages: Annotated[list[BaseMessage], add_messages] = Field(default_factory=list)
    intent: dict[str, Any] | None = None
    plan: dict[str, Any] | None = None
    results: list[Any] = Field(default_factory=list)
    reasoning: list[dict] = Field(default_factory=list)


class LangGraphWorkflowEngine:
    """LangGraph-based workflow orchestration engine."""
    
    def __init__(
        self,
        discovery_agent: DiscoveryAgent,
        intent_agent: IntentAgent,
        planner_agent: PlannerAgent,
        executor: APIExecutor,
        workflow_memory: WorkflowMemory,
    ) -> None:
        self.discovery_agent = discovery_agent
        self.intent_agent = intent_agent
        self.planner_agent = planner_agent
        self.executor = executor
        self.workflow_memory = workflow_memory
        self.registry: dict[str, list] = {}
        self.graph = self._build_workflow_graph()

    def _build_workflow_graph(self):
        """Build the LangGraph workflow."""
        workflow = StateGraph(WorkflowState)

        # Add nodes
        workflow.add_node("analyze_intent", self._analyze_intent_node)
        workflow.add_node("generate_plan", self._generate_plan_node)
        workflow.add_node("execute_plan", self._execute_plan_node)
        workflow.add_node("finalize", self._finalize_node)

        # Add edges
        workflow.add_edge(START, "analyze_intent")
        workflow.add_edge("analyze_intent", "generate_plan")
        workflow.add_edge("generate_plan", "execute_plan")
        workflow.add_edge("execute_plan", "finalize")
        workflow.add_edge("finalize", END)

        return workflow.compile()

    async def initialize(self) -> None:
        """Initialize the workflow engine."""
        self.workflow_memory.init_db()
        self.registry = await self.discovery_agent.discover()

    async def rediscover(self) -> dict[str, list]:
        """Rediscover available APIs."""
        self.registry = await self.discovery_agent.discover()
        return self.registry

    async def _analyze_intent_node(self, state: WorkflowState) -> WorkflowState:
        """Analyze user intent."""
        memory_match = self.workflow_memory.find_similar(state.prompt)
        intent = await self.intent_agent.analyze(
            state.prompt, self.registry, state.context
        )
        
        state.intent = intent.model_dump() if intent else None
        state.messages.append(HumanMessage(content=f"Intent: {state.intent}"))
        return state

    async def _generate_plan_node(self, state: WorkflowState) -> WorkflowState:
        """Generate workflow plan."""
        memory_match = self.workflow_memory.find_similar(state.prompt)
        intent_obj = state.intent
        
        plan = await self.planner_agent.plan(
            state.prompt,
            intent_obj,
            self.registry,
            memory_match,
            state.context,
        )
        
        state.plan = plan.model_dump() if plan else None
        state.messages.append(HumanMessage(content=f"Plan: {state.plan}"))
        return state

    async def _execute_plan_node(self, state: WorkflowState) -> WorkflowState:
        """Execute the workflow plan."""
        if state.plan:
            results, errors = await self.executor.execute(state.plan, state.context)
            state.results = [r.model_dump() if hasattr(r, 'model_dump') else r for r in results]
            state.messages.append(HumanMessage(content=f"Results: {state.results}"))
        
        return state

    async def _finalize_node(self, state: WorkflowState) -> WorkflowState:
        """Finalize execution and store in memory."""
        state.messages.append(HumanMessage(content="Workflow completed"))
        return state

    async def execute_prompt(
        self,
        prompt: str,
        context: dict[str, Any],
    ) -> WorkflowExecutionResponse:
        """Execute a workflow based on a prompt."""
        started_at = datetime.now(timezone.utc)
        
        initial_state = WorkflowState(prompt=prompt, context=context)
        final_state = await self.graph.ainvoke({"prompt": prompt, "context": context})
        
        completed_at = datetime.now(timezone.utc)
        failed = any(r.get("status") == "failed" for r in final_state.results if isinstance(r, dict))
        status = "failed" if failed else "success"

        execution = HistoricalExecution(
            prompt=prompt,
            context=context,
            intent=final_state.intent,
            plan=final_state.plan,
            results=final_state.results,
            status=status,
            reasoning=final_state.reasoning,
        )
        self.workflow_memory.store(execution)

        return WorkflowExecutionResponse(
            prompt=prompt,
            context=context,
            intent=final_state.intent,
            plan=final_state.plan,
            results=final_state.results,
            status=status,
            reasoning=final_state.reasoning,
            execution_time_seconds=(completed_at - started_at).total_seconds(),
        )
