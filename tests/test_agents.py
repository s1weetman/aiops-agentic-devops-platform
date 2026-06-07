from app.agents.triage_agent import triage_incident
from app.agents.log_analysis_agent import analyze_deployment_logs
from app.agents.infra_discovery_agent import discover_infrastructure
from app.agents.recommendation_agent import generate_recommendation


def test_triage_deployment_failure():
    result = triage_incident("The deployment failed during validation.")
    assert result["issue_type"] == "Deployment Failure"
    assert result["next_agent"] == "Log Analysis Agent"


def test_log_analysis_finds_timeout():
    result = analyze_deployment_logs()
    assert result["likely_cause"] == "Network or database connectivity timeout"
    assert result["confidence"] == "High"


def test_infra_discovery_claims_api():
    result = discover_infrastructure("claims-api")
    assert result["application_name"] == "claims-api"
    assert result["dependencies"]["database"] == "claims-sql-test"


def test_recommendation_contains_validation_steps():
    triage = triage_incident("The claims-api deployment failed.")
    logs = analyze_deployment_logs()
    infra = discover_infrastructure("claims-api")

    result = generate_recommendation("claims-api", triage, logs, infra)

    assert len(result["recommended_actions"]) > 0
    assert len(result["validation_steps"]) > 0
    assert len(result["rollback_steps"]) > 0
