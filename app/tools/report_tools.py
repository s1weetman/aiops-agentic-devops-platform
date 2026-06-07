from datetime import datetime


def generate_basic_incident_report(
    application_name: str,
    issue_type: str,
    evidence: list[str],
    recommendation: str
) -> dict:
    """
    Generate a structured incident report.
    """
    return {
        "application_name": application_name,
        "issue_type": issue_type,
        "evidence": evidence,
        "recommendation": recommendation,
        "generated_at": datetime.utcnow().isoformat() + "Z"
    }
