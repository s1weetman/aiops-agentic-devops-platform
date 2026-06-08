def triage_incident(incident_summary: str) -> dict:
    """
    Basic rule-based triage agent.

    This is intentionally simple for the first version.
    Later, we will enhance this with an LLM.
    """
    summary = incident_summary.lower()

    if "build" in summary or "angular" in summary or "npm" in summary:
        issue_type = "Build Failure"
        next_agent = "Log Analysis Agent"
        priority = "Medium"
    elif "ssl" in summary or "certificate" in summary or "tls" in summary:
        issue_type = "SSL / Certificate Issue"
        next_agent = "Log Analysis Agent"
        priority = "High"
    elif "http 500" in summary or "500" in summary or "deadlock" in summary:
        issue_type = "HTTP 500 Application Error"
        next_agent = "Log Analysis Agent"
        priority = "Critical" if "critical" in summary else "High"
    elif "dns" in summary or "firewall" in summary:
        issue_type = "DNS / Firewall Issue"
        next_agent = "Log Analysis Agent"
        priority = "High"
    elif "crashloopbackoff" in summary or "crash loop" in summary or "readiness probe" in summary or "pod" in summary:
        issue_type = "Kubernetes Runtime Issue"
        next_agent = "Log Analysis Agent"
        priority = "High"
    elif "deployment" in summary or "deploy" in summary:
        issue_type = "Deployment Failure"
        next_agent = "Log Analysis Agent"
        priority = "High"
    elif "database" in summary or "connection" in summary or "timeout" in summary:
        issue_type = "Connectivity Issue"
        next_agent = "Log Analysis Agent"
        priority = "High"
    elif "security" in summary or "vulnerability" in summary:
        issue_type = "Security Finding"
        next_agent = "Security Review Agent"
        priority = "Critical"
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
