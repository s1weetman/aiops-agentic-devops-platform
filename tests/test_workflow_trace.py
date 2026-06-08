from app.graph.workflow import run_incident_workflow


def test_workflow_returns_trace_and_existing_outputs():
    result = run_incident_workflow(
        application_name="claims-api",
        incident_summary="The claims-api deployment failed during post-deployment validation."
    )

    assert "workflow_trace" in result
    assert "recommendation" in result
    assert "triage" in result
    assert "log_analysis" in result
    assert "infra_discovery" in result
    assert "context_summary" in result
    assert "workflow_decisions" in result


def test_workflow_trace_contains_existing_agents():
    result = run_incident_workflow(
        application_name="claims-api",
        incident_summary="The claims-api deployment failed during post-deployment validation."
    )
    steps = result["workflow_trace"]["steps"]
    agent_names = {step["agent_name"] for step in steps}

    assert "Triage Agent" in agent_names
    assert "Log Analysis Agent" in agent_names
    assert "Infrastructure Discovery Agent" in agent_names
    assert "Recommendation Agent" in agent_names
    assert "Fail-Forward Decision Engine" in agent_names


def test_workflow_trace_includes_tool_call_record():
    result = run_incident_workflow(
        application_name="claims-api",
        incident_summary="The claims-api deployment failed during post-deployment validation."
    )
    steps = result["workflow_trace"]["steps"]
    tool_names = [
        tool_call["tool_name"]
        for step in steps
        for tool_call in step["tools_called"]
    ]

    assert "find_errors_in_log" in tool_names
    assert "get_application_dependencies" in tool_names


def test_workflow_trace_includes_log_evidence():
    result = run_incident_workflow(
        application_name="claims-api",
        incident_summary="The claims-api deployment failed during post-deployment validation."
    )
    steps = result["workflow_trace"]["steps"]
    evidence_details = [
        detail
        for step in steps
        for evidence in step["evidence_found"]
        for detail in evidence["details"]
    ]

    assert any("Connection timeout" in detail for detail in evidence_details)
    assert result["workflow_trace"]["status"] == "completed"
