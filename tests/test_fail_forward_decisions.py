from app.graph.decision_engine import requires_human_approval
from app.graph.workflow import run_incident_workflow


def _workflow_result() -> dict:
    return run_incident_workflow(
        application_name="claims-api",
        incident_summary="The claims-api deployment failed during post-deployment validation."
    )


def _decision_for(result: dict, current_agent: str) -> dict:
    return next(
        decision for decision in result["workflow_decisions"]
        if decision["current_agent"] == current_agent
    )


def test_workflow_returns_non_empty_decisions():
    result = _workflow_result()

    assert "workflow_decisions" in result
    assert len(result["workflow_decisions"]) > 0


def test_triage_decision_routes_deployment_failure_to_log_analysis():
    result = _workflow_result()
    decision = _decision_for(result, "Triage Agent")

    assert decision["decision"] == "continue_analysis"
    assert decision["next_agent"] == "Log Analysis Agent"
    assert "issue_type=Deployment Failure" in decision["evidence_references"]


def test_log_analysis_decision_routes_timeout_to_infra_discovery():
    result = _workflow_result()
    decision = _decision_for(result, "Log Analysis Agent")

    assert decision["decision"] == "continue_analysis"
    assert decision["next_agent"] == "Infrastructure Discovery Agent"
    assert decision["confidence"] == "High"
    assert any("Connection timeout" in evidence for evidence in decision["evidence_references"])


def test_infra_discovery_decision_routes_to_recommendation_agent():
    result = _workflow_result()
    decision = _decision_for(result, "Infrastructure Discovery Agent")

    assert decision["decision"] == "generate_recommendation"
    assert decision["next_agent"] == "Recommendation Agent"
    assert "database=claims-sql-test" in decision["evidence_references"]


def test_recommendation_decision_requires_human_approval():
    result = _workflow_result()
    decision = _decision_for(result, "Recommendation Agent")

    assert decision["decision"] == "request_human_approval"
    assert decision["next_agent"] == "Human Approval Agent"
    assert decision["approval_required"] is True
    assert decision["risk_level"] == "medium"


def test_workflow_trace_includes_decision_information():
    result = _workflow_result()
    decision_steps = [
        step for step in result["workflow_trace"]["steps"]
        if step.get("workflow_decision")
    ]
    agent_names = {step["agent_name"] for step in decision_steps}

    assert "Triage Agent" in agent_names
    assert "Log Analysis Agent" in agent_names
    assert "Infrastructure Discovery Agent" in agent_names
    assert "Recommendation Agent" in agent_names


def test_existing_workflow_fields_still_exist():
    result = _workflow_result()

    assert "context_summary" in result
    assert "workflow_trace" in result
    assert "triage" in result
    assert "log_analysis" in result
    assert "infra_discovery" in result
    assert "recommendation" in result


def test_requires_human_approval_uses_policy_and_keywords():
    result = _workflow_result()
    context_summary = result["context_summary"]

    assert requires_human_approval("rollback deployment", context_summary) is True
    assert requires_human_approval("summarize logs", context_summary) is False
