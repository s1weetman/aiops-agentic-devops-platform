from pathlib import Path

from app.agents.log_analysis_agent import analyze_deployment_logs
from app.graph.workflow import run_incident_workflow
from app.tools.cmdb_tools import load_cmdb
from app.tools.incident_tools import (
    get_incident_by_application,
    list_available_incidents,
    load_incident,
)
from app.tools.log_tools import get_log_file_for_application


SCENARIOS = {
    "claims-api": {
        "incident_file": "claims_api_database_timeout.json",
        "log_file": "claims_api_deployment_failure.log",
        "detected_pattern": "database_timeout",
    },
    "public-website": {
        "incident_file": "public_website_build_failure.json",
        "log_file": "public_website_build_failure.log",
        "detected_pattern": "build_failure",
    },
    "auth-service": {
        "incident_file": "auth_service_ssl_expired.json",
        "log_file": "auth_service_ssl_failure.log",
        "detected_pattern": "ssl_certificate_expiration",
    },
    "payment-api": {
        "incident_file": "payment_api_http_500_spike.json",
        "log_file": "payment_api_http_500.log",
        "detected_pattern": "http_500_spike",
    },
    "migration-validator": {
        "incident_file": "migration_validator_dns_firewall.json",
        "log_file": "migration_validator_dns_firewall.log",
        "detected_pattern": "dns_firewall_failure",
    },
    "k8s-worker-service": {
        "incident_file": "k8s_worker_crashloop.json",
        "log_file": "k8s_worker_crashloop.log",
        "detected_pattern": "kubernetes_crashloop",
    },
}


def test_all_new_incident_files_exist():
    for scenario in SCENARIOS.values():
        assert Path("data/incidents", scenario["incident_file"]).exists()


def test_all_new_log_files_exist():
    for scenario in SCENARIOS.values():
        assert Path("data/logs", scenario["log_file"]).exists()


def test_all_new_cmdb_applications_exist():
    cmdb = load_cmdb()

    for application_name in SCENARIOS:
        assert application_name in cmdb


def test_list_available_incidents_returns_multiple_incidents():
    incidents = list_available_incidents()

    assert len(incidents) >= 6
    assert {incident["application_name"] for incident in incidents} >= set(SCENARIOS)
    assert all(incident["display_name"] for incident in incidents)


def test_each_incident_can_be_loaded():
    for scenario in SCENARIOS.values():
        incident = load_incident(scenario["incident_file"])
        assert incident["application_name"]
        assert incident["source"]


def test_get_incident_by_application_returns_matching_incident():
    for application_name in SCENARIOS:
        incident = get_incident_by_application(application_name)
        assert incident["application_name"] == application_name


def test_get_log_file_for_application_returns_expected_log_files():
    for application_name, scenario in SCENARIOS.items():
        assert get_log_file_for_application(application_name) == scenario["log_file"]


def test_log_analysis_detects_each_scenario_pattern():
    for application_name, scenario in SCENARIOS.items():
        result = analyze_deployment_logs(application_name=application_name)
        assert result["detected_pattern"] == scenario["detected_pattern"]
        assert result["confidence"] == "High"
        assert len(result["evidence"]) > 0


def test_workflow_runs_for_each_application_scenario():
    for application_name in SCENARIOS:
        incident = get_incident_by_application(application_name)
        result = run_incident_workflow(
            application_name=application_name,
            incident_summary=incident["summary"]
        )

        assert result["workflow_trace"]
        assert result["workflow_decisions"]
        assert result["context_summary"]
        assert result["recommendation"]["detected_pattern"] == SCENARIOS[application_name]["detected_pattern"]
