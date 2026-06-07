def triage_incident(incident_summary: str) -> dict:
    """
    Basic rule-based triage agent.

    This is intentionally simple for the first version.
    Later, we will enhance this with an LLM.
    """
    summary = incident_summary.lower()

    if "deployment" in summary or "deploy" in summary:
        issue_type = "Deployment Failure"
        next_agent = "Log Analysis Agent"
        priority = "High"
    elif "database" in summary or "connection" in summary or "timeout" in summary:
        issue_type = "Connectivity Issue"
        next_agent = "Infrastructure Discovery Agent"
        priority = "High"
    elif "security" in summary or "vulnerability" in summary:
        issue_type = "Security Finding"
        next_agent = "Security Review Agent"
        priority = "Critical"
    elif "dns" in summary or "ssl" in summary or "certificate" in summary:
        issue_type = "Network / SSL Issue"
        next_agent = "Infrastructure Discovery Agent"
        priority = "Medium"
    else:
        issue_type = "Unknown"
        next_agent = "Human Review"
        priority = "Medium"

    return {
        "incident_summary": incident_summary,
        "issue_type": issue_type,
        "priority": priority,
        "next_agent": next_agent
    }
