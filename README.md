# 🤖 Intelligent API Orchestrator (IAO)

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![React 18+](https://img.shields.io/badge/react-18+-61dafb.svg)](https://reactjs.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-005571?style=flat&logo=fastapi)](https://fastapi.tiangolo.com/)

An advanced, AI-driven orchestration engine that transforms natural language requests into complex, multi-step API workflows. Utilizing **CrewAI** for multi-agent collaboration and **LangGraph** for resilient state management, IAO dynamically discovers, plans, and executes integrations across diverse platforms.

---

## 🚀 Tech Stack & Core Libraries

### **Backend (Intelligence Layer)**
*   **Framework:** [FastAPI](https://fastapi.tiangolo.com/) (High-performance Python API)
*   **Orchestration:** [LangGraph](https://github.com/langchain-ai/langgraph) (Cyclic stateful graphs for agentic workflows)
*   **Multi-Agent System:** [CrewAI](https://www.crewai.com/) (Collaborative agent roles)
*   **LLM Integration:** [LangChain](https://www.langchain.com/) & [Groq](https://groq.com/)
*   **Database:** PostgreSQL (via SQLAlchemy) for workflow memory and historical logs.
*   **Environment:** Python 3.10+, Pydantic v2.

### **Frontend (Visualization Layer)**
*   **Framework:** [React 18](https://react.dev/) + [TypeScript](https://www.typescriptlang.org/)
*   **Build Tool:** [Vite](https://vitejs.dev/)
*   **Styling:** [Tailwind CSS](https://tailwindcss.com/)
*   **Graph Visualization:** [@xyflow/react](https://reactflow.dev/) (Dynamic workflow rendering)
*   **Animations:** [Framer Motion](https://www.framer.com/motion/)
*   **Icons:** Lucide React

---

## 🧠 Models & AI Architecture

The system employs a multi-agent approach to handle the cognitive load of API orchestration:

| Agent | Responsibility | Powered By |
| :--- | :--- | :--- |
| **Intent Agent** | Analyzes natural language to extract core objectives and constraints. | `llama3-70b-8192` (via Groq) |
| **Discovery Agent** | Traverses local API registries and OpenAPI specs to find matching endpoints. | RAG-enhanced reasoning |
| **Planner Agent** | Constructs a logical sequence of execution (DAG) with dependency mapping. | CrewAI Sequential/Hierarchical |
| **Executor** | Handles real-time API calls, error handling, and state updates. | LangGraph Nodes |

---

## 🔌 Integrated Services (APIs)

IAO comes pre-configured with support for several critical service categories:

*   **Communication:** [Slack API](https://api.slack.com/) (Post-execution alerts and incident reporting)
*   **Project Management:** [Jira API](https://developer.atlassian.com/cloud/jira/platform/rest/v3/intro/) (Ticket creation/updates)
*   **Logistics:** [Shippo API](https://goshippo.com/docs/) (Carrier tracking and label updates)
*   **Mapping:** [OpenRouteService](https://openrouteservice.org/) (Dynamic routing and geocoding)
*   **Weather:** [OpenWeatherMap](https://openweathermap.org/api) (Real-time conditions for trigger-based workflows)

---

## 🛠 Features

*   **Self-Learning Workflow Memory:** Successfully executed plans are stored in the vector-like database to accelerate future similar requests.
*   **Explainable AI (XAI):** A dedicated **Reasoning Panel** shows the exact decision-making process for every API selection.
*   **Live Graph Rendering:** Visualize your generated workflow in real-time as it traverses through different states.
*   **Autonomous Discovery:** Point the system at a new `.yaml` spec, and it automatically learns how to use that API.

---

## 🔧 Installation & Setup

### **Prerequisites**
- Docker & Docker Compose
- Node.js 18+
- Python 3.10+
- API Keys for: Groq, OpenWeather, OpenRouteService, Shippo, Jira, and Slack.

### **1. Clone & Configure**
```bash
git clone https://github.com/Subhashini-Jv/Agentic-API-orchestrator.git
cd Agentic-API-orchestrator
```

### **2. Environment Variables**
Configure `.env` files in both `backend/` and `frontend/` folders. Reference the `.env.example` in each directory.

### **3. Native Execution (Local)**
**Backend:**
```bash
cd backend
python -m venv .venv
source .venv/bin/activate  # Or .venv\Scripts\Activate.ps1 for Windows
pip install -r requirements.txt -r requirements_agents.txt
uvicorn main:app --reload
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```

### **4. Docker Deployment**
```bash
docker-compose up --build
```

---

## 📊 Deployment & Usage

1.  **Dashboard:** Access the UI at `http://localhost:5173`.
2.  **Submit Prompt:** e.g., *"If it rains in New York, notify the Slack #ops channel and create a Jira ticket to check the warehouse roof."*
3.  **Monitor:** Watch the **Execution Log** and **Workflow Graph** interactively.

---

## 📄 License
Distributed under the MIT License. See `LICENSE` for more information.

### Workflow:
1. Call Weather API to detect rain.
2. Call Routing API to compute alternative route.
3. Call Logistics API to update shipment route.

### Prompt:
"Send Jira project OPS updates to Slack every time severe weather reroutes a shipment."

### Workflow:
1. Call Jira API to fetch latest OPS issues.
2. Call Weather/Routing/Logistics APIs when reroute conditions are met.
3. Call Slack API to send final automation summary.

## License
MIT License
