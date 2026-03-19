from __future__ import annotations

import json
from typing import Any

try:
    # Use __import__ to avoid Pylance/IDE flagging the missing import at design time
    _crewai = __import__('crewai', fromlist=['Agent', 'Crew', 'Process', 'Task'])
    Agent = _crewai.Agent
    Crew = _crewai.Crew
    Process = _crewai.Process
    Task = _crewai.Task
    CREWAI_AVAILABLE = True
except ImportError:
    CREWAI_AVAILABLE = False
    # Define dummy classes to prevent runtime errors in the class definitions below
    class Agent: pass
    class Crew: pass
    class Process: pass
    class Task: pass

from langchain_openai import ChatOpenAI
from langchain_groq import ChatGroq

from config import Settings
from agents.discovery_agent import DiscoveryAgent
from agents.planner_agent import PlannerAgent
from agents.intent_agent import IntentAgent
from schemas.workflow import WorkflowPlan, IntentAnalysis

class CrewOrchestrator:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        
        # Initialize the LLM for the agents
        if self.settings.groq_api_key:
            self.llm = ChatGroq(
                api_key=self.settings.groq_api_key,
                model_name=self.settings.groq_model,
                base_url=self.settings.groq_base_url
            )
        else:
            # Fallback or OpenAI if configured
            self.llm = ChatOpenAI(model_name="gpt-4o")

    def create_crew(self, prompt: str, context: dict[str, Any]) -> Crew:
        # Define Agents
        analyst = Agent(
            role="Intent Analyst",
            goal="Identify the user's primary objective and extract key entities like shipment IDs or locations.",
            backstory="You are an expert at parsing natural language into structured technical intent.",
            llm=self.llm,
            verbose=True,
            allow_delegation=False
        )

        discoverer = Agent(
            role="Service Discoverer",
            goal="Match the user's intent to available API services in the registry.",
            backstory="You know every API endpoint available and what they are used for.",
            llm=self.llm,
            verbose=True,
            allow_delegation=False
        )

        planner = Agent(
            role="Workflow Planner",
            goal="Assemble a sequence of API steps to fulfill the user's request, including conditional logic.",
            backstory="You are a master architect of distributed systems and API workflows.",
            llm=self.llm,
            verbose=True,
            allow_delegation=False
        )

        # Define Tasks
        analyze_task = Task(
            description=f"Analyze the following user prompt: '{prompt}'. Extract the objective, entities, and required services.",
            expected_output="A structured JSON representing the user's intent.",
            agent=analyst
        )

        discovery_task = Task(
            description="Based on the analyzed intent, identify which APIs (Weather, Routing, Logistics, Slack, Jira) are needed.",
            expected_output="A filtered list of relevant API endpoints from the registry.",
            agent=discoverer,
            context=[analyze_task]
        )

        planning_task = Task(
            description="Create a full execution plan. Each step must have an ID, service, and input mapping.",
            expected_output="A complete WorkflowPlan JSON object.",
            agent=planner,
            context=[discovery_task]
        )

        # Assemble the Crew
        return Crew(
            agents=[analyst, discoverer, planner],
            tasks=[analyze_task, discovery_task, planning_task],
            process=Process.sequential,
            verbose=True
        )

    async def run(self, prompt: str, context: dict[str, Any]) -> WorkflowPlan:
        if not CREWAI_AVAILABLE:
            raise ImportError(
                "CrewAI is not installed in the current environment. "
                "Please install it using 'pip install crewai' to use this mode."
            )
        crew = self.create_crew(prompt, context)
        result = await crew.kickoff_async()
        
        # In a real implementation, we would parse the Crew output into our WorkflowPlan schema
        # For now, we return a structured result based on the multi-agent collaboration
        return result
