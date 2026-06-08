from pathlib import Path

from app.graph.workflow import run_incident_workflow
from app.tools.context_tools import (
    PROJECT_ROOT,
    load_agent_routing_policy,
    load_global_context,
    load_incident_response_policy,
    load_relevant_context_for_incident,
    load_remediation_policy,
)


YAML_CONTEXT_FILES = [
    "context/global_context.yaml",
    "context/incident_response_policy.yaml",
    "context/remediation_policy.yaml",
    "context/agent_routing_policy.yaml",
]

DIRECTORY_CONTEXT_FILES = [
    "app/CONTEXT.md",
    "app/agents/CONTEXT.md",
    "app/tools/CONTEXT.md",
    "data/CONTEXT.md",
    "data/logs/CONTEXT.md",
    "data/cmdb/CONTEXT.md",
    "mcp_server/CONTEXT.md",
    "k8s/CONTEXT.md",
]


def test_context_yaml_files_exist():
    for context_file in YAML_CONTEXT_FILES:
        assert (PROJECT_ROOT / context_file).exists()


def test_directory_context_files_exist():
    for context_file in DIRECTORY_CONTEXT_FILES:
        assert (PROJECT_ROOT / context_file).exists()


def test_context_policy_loaders_return_dicts():
    assert isinstance(load_global_context(), dict)
    assert isinstance(load_incident_response_policy(), dict)
    assert isinstance(load_remediation_policy(), dict)
    assert isinstance(load_agent_routing_policy(), dict)


def test_relevant_context_for_incident_returns_expected_keys():
    context = load_relevant_context_for_incident(
        application_name="claims-api",
        incident_summary="The claims-api deployment failed."
    )

    assert "global_context" in context
    assert "incident_response_policy" in context
    assert "remediation_policy" in context
    assert "agent_routing_policy" in context
    assert "directory_contexts" in context
    assert "app/agents" in context["directory_contexts"]


def test_workflow_returns_context_summary_and_existing_fields():
    result = run_incident_workflow(
        application_name="claims-api",
        incident_summary="The claims-api deployment failed during post-deployment validation."
    )

    assert "context_summary" in result
    assert "triage" in result
    assert "log_analysis" in result
    assert "infra_discovery" in result
    assert "recommendation" in result
    assert "workflow_trace" in result


def test_workflow_trace_includes_context_loader_step():
    result = run_incident_workflow(
        application_name="claims-api",
        incident_summary="The claims-api deployment failed during post-deployment validation."
    )
    steps = result["workflow_trace"]["steps"]
    context_loader_steps = [
        step for step in steps
        if step["agent_name"] == "Context Loader"
    ]

    assert len(context_loader_steps) == 1
    tool_names = {
        tool_call["tool_name"]
        for tool_call in context_loader_steps[0]["tools_called"]
    }
    assert "load_global_context" in tool_names
    assert "load_remediation_policy" in tool_names


def test_project_root_is_repo_root():
    assert Path(PROJECT_ROOT / "README.md").exists()
