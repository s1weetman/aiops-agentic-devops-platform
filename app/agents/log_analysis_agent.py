from app.tools.log_tools import find_errors_in_log, get_log_file_for_application


def analyze_deployment_logs(
    log_file: str | None = None,
    application_name: str | None = None
) -> dict:
    """
    Analyze deployment logs and extract likely failure evidence.
    """
    if log_file is None:
        log_file = get_log_file_for_application(application_name or "")

    error_lines = find_errors_in_log(log_file)

    likely_cause = "Unknown"
    confidence = "Low"
    detected_pattern = "unknown"

    for line in error_lines:
        lower_line = line.lower()

        if "connection timeout" in lower_line and detected_pattern != "dns_firewall_failure":
            likely_cause = "Network or database connectivity timeout"
            confidence = "High"
            detected_pattern = "database_timeout"
            break

        if "build failed" in lower_line or "npm" in lower_line or "angular" in lower_line:
            likely_cause = "Frontend build or configuration failure"
            confidence = "High"
            detected_pattern = "build_failure"

        if "certificate expired" in lower_line or "tls handshake" in lower_line:
            likely_cause = "SSL certificate expiration"
            confidence = "High"
            detected_pattern = "ssl_certificate_expiration"

        if "http 500" in lower_line or "gateway timeout" in lower_line or "deadlock" in lower_line:
            likely_cause = "Application or dependency error causing HTTP 500 spike"
            confidence = "High"
            detected_pattern = "http_500_spike"

        if "dns" in lower_line or "firewall" in lower_line:
            likely_cause = "DNS or firewall path validation failure"
            confidence = "High"
            detected_pattern = "dns_firewall_failure"

        if "crashloopbackoff" in lower_line or "readiness probe failed" in lower_line:
            likely_cause = "Kubernetes pod crash loop or dependency failure"
            confidence = "High"
            detected_pattern = "kubernetes_crashloop"

        if "health check failed" in lower_line:
            likely_cause = "Post-deployment health check failure"
            confidence = "Medium"
            detected_pattern = "health_check_failure"

    return {
        "log_file": log_file,
        "likely_cause": likely_cause,
        "confidence": confidence,
        "detected_pattern": detected_pattern,
        "evidence": error_lines
    }
