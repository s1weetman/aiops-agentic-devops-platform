# Architecture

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
Python Multi-Agent Workflow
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
Container Architecture
Docker Compose
  |
  +--> aiops-backend
  |       FastAPI
  |       Port 8000
  |
  +--> aiops-ui
          Streamlit
          Port 8501
          Calls backend service
Kubernetes Architecture
Kubernetes Cluster
  |
  +--> Deployment: aiops-backend
  |       Pod: FastAPI backend
  |       Service: ClusterIP on port 8000
  |
  +--> Deployment: aiops-ui
          Pod: Streamlit UI
          Service: NodePort on port 8501
          Environment:
            API_URL=http://aiops-backend:8000/analyze-incident
Future Multi-Agent AI Architecture
User
  |
  v
Streamlit UI
  |
  v
FastAPI Backend
  |
  v
LangGraph Workflow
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
