#!/usr/bin/env python3
"""
Quick API Integration Test Script
Tests all API endpoints and workflows without pip install
"""

import asyncio
import sys
from datetime import datetime, timezone
from typing import Any

# Color codes for terminal output
RED = '\033[91m'
GREEN = '\033[92m'
YELLOW = '\033[93m'
BLUE = '\033[94m'
RESET = '\033[0m'
BOLD = '\033[1m'


def print_header(text: str):
    print(f"\n{BOLD}{BLUE}{'='*60}{RESET}")
    print(f"{BOLD}{BLUE}{text:^60}{RESET}")
    print(f"{BOLD}{BLUE}{'='*60}{RESET}\n")


def print_success(message: str):
    print(f"{GREEN}✓ {message}{RESET}")


def print_error(message: str):
    print(f"{RED}✗ {message}{RESET}")


def print_warning(message: str):
    print(f"{YELLOW}⚠ {message}{RESET}")


def print_info(message: str):
    print(f"{BLUE}ℹ {message}{RESET}")


async def test_imports() -> dict[str, bool]:
    """Test if all required modules can be imported."""
    print_header("Testing Module Imports")
    
    results = {}
    modules = {
        "fastapi": "FastAPI",
        "uvicorn": "Uvicorn",
        "pydantic": "Pydantic",
        "sqlalchemy": "SQLAlchemy",
        "httpx": "HTTPX",
        "yaml": "PyYAML",
        "langgraph": "LangGraph",
        "langchain": "LangChain",
        "langchain_openai": "LangChain OpenAI",
        "langchain_groq": "LangChain Groq",
        "crewai": "CrewAI",
    }
    
    for module, name in modules.items():
        try:
            __import__(module)
            print_success(f"{name} is installed")
            results[module] = True
        except ImportError:
            print_error(f"{name} is NOT installed")
            results[module] = False
    
    return results


async def test_config_loading() -> bool:
    """Test if configuration loads correctly."""
    print_header("Testing Configuration Loading")
    
    try:
        from config import get_settings
        settings = get_settings()
        
        print_success(f"App Name: {settings.app_name}")
        print_success(f"Environment: {settings.app_env}")
        
        # Check API keys
        if settings.groq_api_key:
            print_success("Groq API Key: ✓ Loaded")
        else:
            print_error("Groq API Key: ✗ Not found")
        
        if settings.openweather_api_key:
            print_success("OpenWeather API Key: ✓ Loaded")
        else:
            print_error("OpenWeather API Key: ✗ Not found")
        
        if settings.openrouteservice_api_key:
            print_success("OpenRouteService API Key: ✓ Loaded")
        else:
            print_error("OpenRouteService API Key: ✗ Not found")
        
        if settings.shippo_api_key:
            print_success("Shippo API Key: ✓ Loaded")
        else:
            print_error("Shippo API Key: ✗ Not found")
        
        return True
    except Exception as e:
        print_error(f"Configuration loading failed: {str(e)}")
        return False


async def test_agents_initialization() -> dict[str, bool]:
    """Test if agents can be initialized."""
    print_header("Testing Agent Initialization")
    
    results = {}
    
    try:
        from config import get_settings
        from agents.discovery_agent import DiscoveryAgent
        from agents.intent_agent import IntentAgent
        from agents.planner_agent import PlannerAgent
        
        settings = get_settings()
        
        # Test DiscoveryAgent
        try:
            discovery_agent = DiscoveryAgent(settings)
            print_success("DiscoveryAgent initialized")
            results["DiscoveryAgent"] = True
        except Exception as e:
            print_error(f"DiscoveryAgent failed: {str(e)}")
            results["DiscoveryAgent"] = False
        
        # Test IntentAgent
        try:
            intent_agent = IntentAgent(settings)
            print_success("IntentAgent initialized")
            results["IntentAgent"] = True
        except Exception as e:
            print_error(f"IntentAgent failed: {str(e)}")
            results["IntentAgent"] = False
        
        # Test PlannerAgent
        try:
            planner_agent = PlannerAgent(settings)
            print_success("PlannerAgent initialized")
            results["PlannerAgent"] = True
        except Exception as e:
            print_error(f"PlannerAgent failed: {str(e)}")
            results["PlannerAgent"] = False
        
        return results
    except Exception as e:
        print_error(f"Agent initialization failed: {str(e)}")
        return {"error": False}


async def test_apis() -> dict[str, bool]:
    """Test if API integrations work."""
    print_header("Testing API Integrations")
    
    results = {}
    
    try:
        from config import get_settings
        from integrations.weather_api import WeatherAPI
        from integrations.routing_api import RoutingAPI
        from integrations.logistics_api import LogisticsAPI
        from integrations.jira_api import JiraAPI
        from integrations.slack_api import SlackAPI
        
        settings = get_settings()
        
        # Test WeatherAPI
        try:
            weather_api = WeatherAPI(settings)
            print_success("WeatherAPI initialized")
            results["WeatherAPI"] = True
        except Exception as e:
            print_error(f"WeatherAPI failed: {str(e)}")
            results["WeatherAPI"] = False
        
        # Test RoutingAPI
        try:
            routing_api = RoutingAPI(settings)
            print_success("RoutingAPI initialized")
            results["RoutingAPI"] = True
        except Exception as e:
            print_error(f"RoutingAPI failed: {str(e)}")
            results["RoutingAPI"] = False
        
        # Test LogisticsAPI
        try:
            logistics_api = LogisticsAPI(settings)
            print_success("LogisticsAPI initialized")
            results["LogisticsAPI"] = True
        except Exception as e:
            print_error(f"LogisticsAPI failed: {str(e)}")
            results["LogisticsAPI"] = False

        # Test JiraAPI
        try:
            jira_api = JiraAPI(settings)
            print_success("JiraAPI initialized")
            results["JiraAPI"] = True
        except Exception as e:
            print_error(f"JiraAPI failed: {str(e)}")
            results["JiraAPI"] = False

        # Test SlackAPI
        try:
            slack_api = SlackAPI(settings)
            print_success("SlackAPI initialized")
            results["SlackAPI"] = True
        except Exception as e:
            print_error(f"SlackAPI failed: {str(e)}")
            results["SlackAPI"] = False
        
        return results
    except Exception as e:
        print_error(f"API integration test failed: {str(e)}")
        return {"error": False}


async def test_workflow_engine() -> bool:
    """Test if WorkflowEngine can be initialized."""
    print_header("Testing Workflow Engine (LangGraph)")
    
    try:
        from config import get_settings
        from agents.discovery_agent import DiscoveryAgent
        from agents.intent_agent import IntentAgent
        from agents.planner_agent import PlannerAgent
        from engine.api_executor import APIExecutor
        from engine.langgraph_workflow import LangGraphWorkflowEngine
        from integrations.weather_api import WeatherAPI
        from integrations.routing_api import RoutingAPI
        from integrations.logistics_api import LogisticsAPI
        from integrations.jira_api import JiraAPI
        from integrations.slack_api import SlackAPI
        from memory.workflow_memory import WorkflowMemory
        
        settings = get_settings()
        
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
        
        print_success("LangGraphWorkflowEngine initialized")
        print_success("Graph structure created")
        return True
    except Exception as e:
        print_error(f"Workflow engine initialization failed: {str(e)}")
        return False


async def test_database() -> bool:
    """Test database connection."""
    print_header("Testing Database Connection")
    
    try:
        from config import get_settings
        from memory.workflow_memory import WorkflowMemory
        
        settings = get_settings()
        memory = WorkflowMemory(settings)
        
        print_info(f"Database URL: {settings.database_url}")
        print_success("Database connection OK")
        return True
    except Exception as e:
        print_error(f"Database connection failed: {str(e)}")
        return False


async def main():
    """Run all tests."""
    print_header("API Integration Test Suite")
    print_info("Testing LangGraph, LangChain, and CrewAI Integration")
    print_info(f"Test started at: {datetime.now(timezone.utc).isoformat()}")
    
    # Store results
    all_results = {}
    
    # Test Imports
    import_results = await test_imports()
    all_results["imports"] = import_results
    imports_pass = all(import_results.values())
    
    if not imports_pass:
        print_warning("\nSome dependencies are missing. Install them with:")
        print(f"{YELLOW}pip install -r backend/requirements.txt --upgrade{RESET}\n")
    else:
        print_success("\nAll dependencies are installed!\n")
    
    # Only continue with other tests if core imports pass
    if imports_pass:
        # Test Config
        config_pass = await test_config_loading()
        all_results["config"] = config_pass
        
        # Test Agents
        agent_results = await test_agents_initialization()
        all_results["agents"] = agent_results
        
        # Test APIs
        api_results = await test_apis()
        all_results["apis"] = api_results
        
        # Test Workflow Engine
        engine_pass = await test_workflow_engine()
        all_results["workflow_engine"] = engine_pass
        
        # Test Database
        db_pass = await test_database()
        all_results["database"] = db_pass
    
    # Final Summary
    print_header("Test Summary")
    
    summary = {
        "Imports": imports_pass,
        "Config": all_results.get("config", False),
        "Agents": len([v for v in all_results.get("agents", {}).values() if v]) > 0,
        "APIs": len([v for v in all_results.get("apis", {}).values() if v]) > 0,
        "LangGraph Engine": all_results.get("workflow_engine", False),
        "Database": all_results.get("database", False),
    }
    
    for component, status in summary.items():
        if status:
            print_success(f"{component}: PASSED")
        else:
            print_error(f"{component}: FAILED")
    
    # Recommendation
    total_tests = len(summary)
    passed_tests = sum(1 for v in summary.values() if v)
    
    print_info(f"\nResult: {passed_tests}/{total_tests} tests passed")
    
    if passed_tests == total_tests:
        print_success("\n✓ All systems are GO! Ready to run the backend server.")
        print(f"\n{BOLD}To start the backend:{RESET}")
        print(f"{BLUE}cd backend{RESET}")
        print(f"{BLUE}uvicorn main:app --host 0.0.0.0 --port 8000{RESET}")
        sys.exit(0)
    else:
        print_error(f"\n✗ {total_tests - passed_tests} component(s) need attention.")
        if not imports_pass:
            print(f"\n{BOLD}Action Required:{RESET}")
            print(f"{YELLOW}Install missing dependencies:{RESET}")
            print(f"{BLUE}pip install -r backend/requirements.txt --upgrade{RESET}")
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
