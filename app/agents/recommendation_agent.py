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
    detected_pattern = log_analysis.get("detected_pattern", "unknown")
    dependencies = infra_discovery.get("dependencies", {})
    ports = dependencies.get("network_ports", [])
    database = dependencies.get("database", "Unknown")
    api_endpoints = dependencies.get("api_endpoints", [])

    recommended_actions = []
    validation_steps = []
    rollback_steps = []
    risk_summary = []

    if detected_pattern in {"database_timeout", "health_check_failure"} or "connectivity" in likely_cause.lower() or "timeout" in likely_cause.lower():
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

    if detected_pattern == "build_failure":
        recommended_actions.extend([
            "Validate build environment variables.",
            "Confirm dependency versions.",
            "Review npm and Angular build logs.",
            "Verify approved artifact feed configuration."
        ])
        validation_steps.extend([
            "Rerun npm ci from the CI build image.",
            "Validate CONTENT_API_URL or equivalent environment configuration.",
            f"Confirm content API endpoint is configured: {api_endpoints or 'Unknown'}."
        ])

    if detected_pattern == "ssl_certificate_expiration":
        recommended_actions.extend([
            "Check certificate expiration date.",
            "Validate certificate chain.",
            "Confirm secret, certificate mount, or key vault reference.",
            "Request certificate renewal through the approved process."
        ])
        validation_steps.extend([
            "Run TLS handshake validation against the OAuth provider.",
            "Confirm auth-service readiness probe passes after certificate update."
        ])

    if detected_pattern == "http_500_spike":
        recommended_actions.extend([
            "Review application exceptions.",
            "Validate database health.",
            "Check downstream payment gateway status.",
            "Review recent deployment and change history."
        ])
        validation_steps.extend([
            "Confirm HTTP 500 rate returns to baseline.",
            "Review payment authorization traces after dependency recovery."
        ])

    if detected_pattern == "dns_firewall_failure":
        recommended_actions.extend([
            "Validate DNS resolution.",
            "Confirm firewall path and port access.",
            "Check load balancer VIP and backend health.",
            "Run connectivity tests."
        ])
        validation_steps.extend([
            "Resolve the DNS alias from the validation host.",
            "Test TCP connectivity to the legacy VIP on the required ports."
        ])

    if detected_pattern == "kubernetes_crashloop":
        recommended_actions.extend([
            "Check pod logs.",
            "Describe pod events.",
            "Validate config maps and secrets.",
            "Check readiness and liveness probes.",
            "Validate dependency connectivity."
        ])
        validation_steps.extend([
            "Confirm pod restart count stops increasing.",
            "Confirm queue and cache connectivity from the worker namespace."
        ])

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
        "detected_pattern": detected_pattern,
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
