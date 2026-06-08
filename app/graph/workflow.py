from app.agents.triage_agent import triage_incident
from app.agents.log_analysis_agent import analyze_deployment_logs
from app.agents.infra_discovery_agent import discover_infrastructure
from app.agents.recommendation_agent import generate_recommendation


def run_incident_workflow(application_name: str, incident_summary: str) -> dict:
    """
    Run the full multi-agent DevOps incident workflow.

    Current version uses direct Python orchestration.
    Later version will be upgraded to LangGraph.
    """
    triage = triage_incident(incident_summary)
    log_analysis = analyze_deployment_logs()
    infra_discovery = discover_infrastructure(application_name)

    recommendation = generate_recommendation(
        application_name=application_name,
        triage_result=triage,
        log_analysis=log_analysis,
        infra_discovery=infra_discovery
    )

    return {
        "application_name": application_name,
        "incident_summary": incident_summary,
        "triage": triage,
        "log_analysis": log_analysis,
        "infra_discovery": infra_discovery,
        "recommendation": recommendation
    }


def print_workflow_result(result: dict) -> None:
    """
    Pretty-print the workflow result for local testing.
    """
    print("")
    print("AI Ops Multi-Agent DevOps Assistant Workflow Result")
    print("====================================")
    print(f"Application: {result['application_name']}")
    print(f"Issue Type: {result['triage']['issue_type']}")
    print(f"Priority: {result['triage']['priority']}")
    print(f"Likely Cause: {result['log_analysis']['likely_cause']}")
    print(f"Confidence: {result['log_analysis']['confidence']}")

    print("")
    print("Executive Summary:")
    print(result["recommendation"]["executive_summary"])

    print("")
    print("Recommended Actions:")
    for action in result["recommendation"]["recommended_actions"]:
        print(f"- {action}")

    print("")
    print("Validation Steps:")
    for step in result["recommendation"]["validation_steps"]:
        print(f"- {step}")

    print("")
    print("Rollback Steps:")
    for step in result["recommendation"]["rollback_steps"]:
        print(f"- {step}")


if __name__ == "__main__":
    workflow_result = run_incident_workflow(
        application_name="claims-api",
        incident_summary="The claims-api deployment failed during post-deployment validation."
    )

    print_workflow_result(workflow_result)
