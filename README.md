# Intelligent API Orchestrator

## Overview
This project is an AI-driven system that dynamically orchestrates multiple APIs based on natural language requests. It converts user prompts into automated workflows, executes them, and visualizes the process.

## Features
- **Self-Learning Workflow Memory**: Stores and reuses successful workflows.
- **Explainable AI Reasoning**: Displays why each API was selected.
- **Autonomous API Discovery**: Parses OpenAPI specs to identify available endpoints.

## Architecture
1. **Backend**: FastAPI
   - Agents: Intent detection, workflow planning, API discovery.
   - Engine: Workflow execution.
   - Integrations: Weather, routing, logistics, Jira, and Slack APIs.
   - Memory: PostgreSQL for workflow storage.

2. **Frontend**: React + Tailwind CSS
   - Dashboard for workflow visualization.
   - Execution logs and reasoning panel.

3. **Database**: PostgreSQL
   - Stores workflows, prompts, and logs.

4. **Docker**: Containerized services for backend, frontend, and database.

## Setup
### Prerequisites
- Docker and Docker Compose
- Node.js and npm
- Python 3.10+

### Environment Variables
Create `.env` files in the `backend` and `frontend` directories.

#### Backend `.env`:
```
DATABASE_URL=postgresql://user:password@db/db
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=llama3-70b-8192
OPENWEATHER_API_KEY=your_openweather_api_key
OPENROUTESERVICE_API_KEY=your_openrouteservice_api_key
SHIPPO_API_KEY=your_shippo_api_key
JIRA_BASE_URL=https://your-domain.atlassian.net
JIRA_EMAIL=your_jira_email
JIRA_API_TOKEN=your_jira_api_token
JIRA_PROJECT_KEY=OPS
SLACK_BOT_TOKEN=your_slack_bot_token
SLACK_DEFAULT_CHANNEL=#ops-alerts
```

#### Frontend `.env`:
```
VITE_API_URL=http://localhost:8000
```

## Installation
1. Clone the repository:
   ```bash
   git clone https://github.com/your-repo/intelligent-api-orchestrator.git
   cd intelligent-api-orchestrator
   ```

2. Start the services:
   ```bash
   docker-compose up --build
   ```

## Run Backend Locally (Without Docker)
1. Create and activate a virtual environment:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

2. Install backend dependencies:
   ```powershell
   pip install -r backend/requirements.txt
   ```

3. Start FastAPI from the repository root:
   ```powershell
   uvicorn app.main:app --reload
   ```

4. Open API docs:
   - http://127.0.0.1:8000/docs

3. Access the application:
   - Frontend: [http://localhost:5173](http://localhost:5173)
   - Backend: [http://localhost:8000/docs](http://localhost:8000/docs)

## Usage
1. Enter a natural language request in the dashboard.
2. View the dynamically generated workflow.
3. Monitor execution logs and reasoning.

## Example
### Prompt:
"Reroute shipment if heavy rain detected."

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
