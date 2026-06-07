from app.agents.triage_agent import triage_incident


if __name__ == "__main__":
    incident = "The claims-api deployment failed during post-deployment validation."

    result = triage_incident(incident)

    print("Triage Result")
    print("-------------")
    for key, value in result.items():
        print(f"{key}: {value}")
