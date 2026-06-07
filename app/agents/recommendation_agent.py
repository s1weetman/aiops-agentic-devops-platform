def generate_recommendation(
    application_name: str,
    triage_result: dict,
    log_analysis: dict,
    infra_discovery: dict
) -> dict:
    """
    Generate a DevOps recommendation based on triage, logs, and infrastructure context.
    """
    likely_cause = log_analysis.get("likely_cause", "Unknown")
    confidence = log_analysis.get("confidence", "Low")
    dependencies = infra_discovery.get("dependencies", {})
    ports = dependencies.get("network_ports", [])
    database = dependencies.get("database", "Unknown")

    recommended_actions = []
    validation_steps = []
    rollback_steps = []
    risk_summary = []

    if "connectivity" in likely_cause.lower() or "timeout" in likely_cause.lower():
        recommended_actions.extend([
            f"Validate DNS resolution for database host '{database}'.",
            "Confirm firewall rules allow required application-to-database traffic.",
            "Verify database listener/service is online.",
            "Run connectivity test from application runtime to database endpoint."
        ])

        if 1521 in ports:
            validation_steps.append("Test TCP connectivity to database port 1521.")

    if "health check" in likely_cause.lower():
        recommended_actions.append("Review health check endpoint configuration and response behavior.")

    validation_steps.extend([
        "Rerun post-deployment health check.",
        "Review application logs after redeployment.",
        "Confirm no new errors appear during validation window."
    ])

    rollback_steps.extend([
        "Confirm previous artifact version is available.",
        "Redeploy previous stable version if validation continues to fail.",
        "Verify rollback health check completes successfully."
    ])

    for note in infra_discovery.get("risk_notes", []):
        risk_summary.append(note)

    return {
        "application_name": application_name,
        "issue_type": triage_result.get("issue_type"),
        "priority": triage_result.get("priority"),
        "likely_cause": likely_cause,
        "confidence": confidence,
        "risk_summary": risk_summary,
        "recommended_actions": recommended_actions,
        "validation_steps": validation_steps,
        "rollback_steps": rollback_steps,
        "executive_summary": (
            f"{application_name} appears to have failed deployment validation due to "
            f"{likely_cause.lower()}. The confidence level is {confidence} based on log evidence "
            f"and infrastructure dependency data."
        )
    }
