#!/usr/bin/env bash

set -euo pipefail

echo "Creating Day 2 project structure for AI Ops Multi-Agent DevOps Assistant..."

# Create directories
mkdir -p app/api
mkdir -p app/agents
mkdir -p app/graph
mkdir -p app/tools
mkdir -p app/models
mkdir -p data/logs
mkdir -p data/cmdb
mkdir -p data/incidents
mkdir -p ui
mkdir -p mcp_server
mkdir -p tests
mkdir -p .github/workflows
mkdir -p k8s

# Create Python package markers
touch app/__init__.py
touch app/api/__init__.py
touch app/agents/__init__.py
touch app/graph/__init__.py
touch app/tools/__init__.py
touch app/models/__init__.py
touch tests/__init__.py

# Create app files if they do not already exist
touch app/main.py
touch app/api/routes.py
touch app/agents/triage_agent.py
touch app/agents/log_analysis_agent.py
touch app/agents/infra_discovery_agent.py
touch app/agents/recommendation_agent.py
touch app/graph/workflow.py
touch app/tools/log_tools.py
touch app/tools/cmdb_tools.py
touch app/tools/report_tools.py
touch app/models/schemas.py

# Create MCP server placeholder
touch mcp_server/server.py

# Create UI placeholder
touch ui/streamlit_app.py

# Create data files
touch data/logs/deployment_failure.log
touch data/cmdb/applications.json
touch data/incidents/sample_incident.json

# Create DevOps/container files if not present
touch Dockerfile
touch docker-compose.yml
touch .github/workflows/ci.yml

# Create Kubernetes placeholders
touch k8s/backend-deployment.yaml
touch k8s/backend-service.yaml
touch k8s/ui-deployment.yaml
touch k8s/ui-service.yaml
touch k8s/configmap.yaml
touch k8s/secret-example.yaml

echo ""
echo "Project structure created successfully."
echo ""
echo "Current structure:"
find . \
  -path './.git' -prune -o \
  -path './.venv' -prune -o \
  -type f | sort
