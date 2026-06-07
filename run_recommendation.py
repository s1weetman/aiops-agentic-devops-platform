from pprint import pprint

from app.agents.triage_agent import triage_incident
from app.agents.log_analysis_agent import analyze_deployment_logs
from app.agents.infra_discovery_agent import discover_infrastructure
from app.agents.recommendation_agent import generate_recommendation


if __name__ == "__main__":
    app_name = "claims-api"
    incident = "The claims-api deployment failed during post-deployment validation."

    triage = triage_incident(incident)
    logs = analyze_deployment_logs()
    infra = discover_infrastructure(app_name)

    recommendation = generate_recommendation(
        application_name=app_name,
        triage_result=triage,
        log_analysis=logs,
        infra_discovery=infra
    )

    print("Final Recommendation")
    print("--------------------")
    pprint(recommendation)
