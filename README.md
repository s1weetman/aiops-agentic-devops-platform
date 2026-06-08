# AI Ops Multi-Agent DevOps Assistant

A portfolio-grade multi-agent AI DevOps assistant demonstrating incident triage, log analysis, infrastructure discovery, and remediation recommendation workflows.

## Purpose

This project demonstrates how AI agents and multi-agent workflows can be applied to real DevOps, DevSecOps, platform engineering, infrastructure migration, and production support workflows.

The system simulates a DevOps operations platform where specialized agents collaborate to analyze deployment failures and infrastructure dependency issues.

This project is intentionally built in phases:

1. Local Python tools
2. Rule-based agents
3. Multi-agent workflow orchestration
4. FastAPI backend
5. Streamlit user interface
6. Docker containerization
7. GitHub Actions CI
8. Kubernetes deployment manifests
9. Future LangGraph orchestration
10. Future MCP server integration

## Business Use Case

Enterprise DevOps teams often need to troubleshoot deployment failures, infrastructure dependencies, network connectivity issues, application configuration problems, and migration risks.

This platform demonstrates how AI agents can assist with that process by:

- Classifying an incident
- Reading deployment logs
- Looking up application dependency data
- Identifying likely root cause
- Producing recommended actions
- Producing validation steps
- Producing rollback guidance

The API response and Streamlit UI also include a visible agent execution timeline and raw workflow trace so users can see agent handoffs, tool calls, evidence, and decisions before reviewing the final recommendation.

## Enterprise Context Layer

The project includes a file-based enterprise context layer under `context/` and directory-level `CONTEXT.md` files throughout the repository. These files simulate how enterprise DevOps agents can consume operational guidance, routing rules, incident response policy, and remediation guardrails without rebuilding application code.

The workflow loads this context during incident analysis and includes a `context_summary` plus Context Loader entries in the workflow trace.

## Fail-Forward Workflow Decisions

The workflow evaluates each major agent result and records a fail-forward decision before moving to the next step. These decisions use the enterprise context layer to explain the next agent, confidence level, risk level, evidence references, and whether human approval is required.

The API response includes `workflow_decisions`, and the Streamlit UI displays these decisions alongside the Agent Execution Timeline.

## Incident Scenario Library

The demo includes multiple synthetic enterprise DevOps incident scenarios so the assistant can show different evidence patterns, routing decisions, and recommendations. Current scenarios cover deployment validation, frontend build failure, SSL certificate expiration, HTTP 500 spikes, DNS/firewall validation, and Kubernetes runtime failures.

Each scenario includes mock incident metadata, CMDB/application context, synthetic logs, workflow trace entries, fail-forward decisions, and scenario-specific recommendations.

## Agents

### 1. Triage Agent

The Triage Agent classifies the incident and determines the likely issue type.

Example classifications:

- Deployment Failure
- Connectivity Issue
- Security Finding
- Network / SSL Issue
- Unknown / Human Review

### 2. Log Analysis Agent

The Log Analysis Agent reads deployment logs and extracts evidence.

It looks for common operational signals such as:

- ERROR
- FAILED
- TIMEOUT
- EXCEPTION
- Health check failures
- Connection failures

### 3. Infrastructure Discovery Agent

The Infrastructure Discovery Agent reads mock CMDB/application inventory data and identifies:

- Application platform
- Runtime
- Environment
- Business function
- Database dependencies
- API endpoints
- Secrets
- Network ports
- Application owners
- Infrastructure owners
- Security owners
- Migration or deployment risks

### 4. Recommendation Agent

The Recommendation Agent combines triage, log analysis, and infrastructure context to produce:

- Executive summary
- Likely cause
- Confidence level
- Risk summary
- Recommended actions
- Validation steps
- Rollback steps

## Current Architecture

```text
User
  |
  v
Streamlit UI
  |
  v
FastAPI Backend
  |
  v
Python Agent Workflow
  |
  +--> Triage Agent
  +--> Log Analysis Agent
  +--> Infrastructure Discovery Agent
  +--> Recommendation Agent
  |
  v
Mock DevOps Data
  |
  +--> Deployment Logs
  +--> CMDB JSON
  +--> Incident JSON
```

## Future Architecture

```text
User / Demo UI
  |
  v
Streamlit Frontend
  |
  v
FastAPI Backend
  |
  v
LangGraph Agent Workflow
  |
  +--> Triage Agent
  +--> Log Analysis Agent
  +--> Infrastructure Discovery Agent
  +--> Recommendation Agent
  |
  v
MCP Tool Server
  |
  +--> read_deployment_log
  +--> get_application_profile
  +--> get_application_dependencies
  +--> generate_validation_checklist
```

## Tech Stack

### Current

- Python
- FastAPI
- Streamlit
- Pydantic
- Pytest
- Requests
- Git
- GitHub

### Planned / In Progress

- Docker
- Docker Compose
- GitHub Actions
- Kubernetes
- LangGraph
- MCP Server
- OpenAI API

## Python Requirements

The `requirements.txt` file currently installs:

| Package | Purpose |
| --- | --- |
| `fastapi` | Backend API framework |
| `uvicorn` | Local ASGI server for FastAPI |
| `streamlit` | Demo UI framework |
| `python-dotenv` | Environment variable loading |
| `pydantic` | Request, response, and workflow data models |
| `PyYAML` | YAML parsing for the enterprise context layer |
| `openai` | Planned OpenAI API integration |
| `langgraph` | Planned workflow orchestration upgrade |
| `langchain` | Planned AI workflow/tooling support |
| `mcp` | Planned MCP server/tool integration |
| `requests` | Streamlit-to-FastAPI HTTP calls |
| `pytest` | Automated test runner |

## Project Structure

```text
aiops-agentic-devops-platform/
|
├── app/
│   ├── api/
│   │   └── routes.py
│   ├── agents/
│   │   ├── triage_agent.py
│   │   ├── log_analysis_agent.py
│   │   ├── infra_discovery_agent.py
│   │   └── recommendation_agent.py
│   ├── graph/
│   │   └── workflow.py
│   ├── models/
│   │   └── schemas.py
│   ├── tools/
│   │   ├── log_tools.py
│   │   ├── cmdb_tools.py
│   │   └── report_tools.py
│   └── main.py
│
├── data/
│   ├── logs/
│   │   └── deployment_failure.log
│   ├── cmdb/
│   │   └── applications.json
│   └── incidents/
│       └── sample_incident.json
│
├── ui/
│   └── streamlit_app.py
│
├── mcp_server/
│   └── server.py
│
├── tests/
│   ├── test_tools.py
│   └── test_agents.py
│
├── k8s/
│   ├── backend-deployment.yaml
│   ├── backend-service.yaml
│   ├── ui-deployment.yaml
│   ├── ui-service.yaml
│   ├── configmap.yaml
│   └── secret-example.yaml
│
├── .github/
│   └── workflows/
│       └── ci.yml
│
├── Dockerfile
├── Dockerfile.ui
├── docker-compose.yml
├── requirements.txt
├── README.md
└── .gitignore
```

## Local Setup

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## Run Tests

Use this form so pytest runs from the active Python environment:

```bash
python -m pytest
```

## Run the Multi-Agent Workflow Locally

```bash
python -m app.graph.workflow
```

Expected output includes:

```text
AI Ops Multi-Agent DevOps Assistant Workflow Result
Application: claims-api
Issue Type: Deployment Failure
Priority: High
Likely Cause: Network or database connectivity timeout
Confidence: High
```

## Run the FastAPI Backend

```bash
uvicorn app.main:app --reload
```

Open the API documentation:

<http://127.0.0.1:8000/docs>

Test the incident analysis endpoint:

```json
{
  "application_name": "claims-api",
  "incident_summary": "The claims-api deployment failed during post-deployment validation."
}
```

## Run the Streamlit UI

Open a second terminal from the project root.

Activate the virtual environment:

```bash
source .venv/bin/activate
```

Run the UI:

```bash
streamlit run ui/streamlit_app.py
```

Open:

<http://127.0.0.1:8501>

## Sample Incident

```text
The claims-api deployment failed during post-deployment validation.
```

## Sample Finding

The sample incident is designed to detect a database connectivity issue.

The deployment log contains:

```text
Connection timeout to claims-sql-test:1521
```

The CMDB data confirms that claims-api depends on the database claims-sql-test and requires port 1521.

## DevOps Relevance

This project demonstrates:

- DevOps incident analysis
- Deployment troubleshooting
- Infrastructure dependency discovery
- Application migration thinking
- Log analysis
- CMDB-style lookup
- Multi-agent workflow design
- Python automation
- API development
- Containerization
- CI/CD
- Kubernetes deployment preparation

## Portfolio Positioning

This project is designed to support DevOps Engineer, Platform Engineer, DevSecOps Engineer, AI Operations Engineer, and Multi-Agent AI Engineer roles.

Example positioning statement:

I built a portfolio-grade multi-agent AI DevOps assistant where specialized agents collaborate to triage deployment failures, analyze logs, discover infrastructure dependencies, and generate remediation guidance. The project uses Python, FastAPI, Streamlit, Docker, GitHub Actions, Kubernetes manifests, and planned MCP/LangGraph integration.

## Roadmap

### Completed

- Project structure
- Sample DevOps data
- Local tools
- Triage Agent
- Log Analysis Agent
- Infrastructure Discovery Agent
- Recommendation Agent
- Direct Python multi-agent workflow
- FastAPI backend
- Streamlit UI
- Tests

### Next

- Docker backend container
- Docker UI container
- Docker Compose
- GitHub Actions CI
- Kubernetes manifests
- LangGraph workflow upgrade
- MCP server integration
- OpenAI-powered recommendation enhancement
- Public demo deployment

## License

This project is for portfolio, educational, and demonstration purposes.

## Kubernetes Local Deployment

This project includes Kubernetes manifests for deploying the FastAPI backend and Streamlit UI to a local Kubernetes cluster.

Tested with Docker Desktop Kubernetes.

### Build Local Images

```bash
docker build -t aiops-agentic-devops-platform:local .
docker build -f Dockerfile.ui -t aiops-agentic-devops-platform-ui:local .
```

### Apply Kubernetes Manifests

```bash
kubectl apply -f k8s/
```

### Verify Resources

```bash
kubectl get nodes
kubectl get deployments
kubectl get pods
kubectl get svc
```

Expected services:

```text
aiops-backend   ClusterIP   8000/TCP
aiops-ui        NodePort    8501/TCP
```

### Access the UI

```bash
kubectl port-forward svc/aiops-ui 8501:8501
```

Open:

<http://127.0.0.1:8501>

### Access the Backend API

```bash
kubectl port-forward svc/aiops-backend 8000:8000
```

Open:

<http://127.0.0.1:8000/docs>

### Clean Up

```bash
kubectl delete -f k8s/
```
