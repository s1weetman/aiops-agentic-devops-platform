from app.tools.log_tools import find_errors_in_log


def analyze_deployment_logs(log_file: str = "deployment_failure.log") -> dict:
    """
    Analyze deployment logs and extract likely failure evidence.
    """
    error_lines = find_errors_in_log(log_file)

    likely_cause = "Unknown"
    confidence = "Low"

    for line in error_lines:
        lower_line = line.lower()

        if "connection timeout" in lower_line:
            likely_cause = "Network or database connectivity timeout"
            confidence = "High"
            break

        if "health check failed" in lower_line:
            likely_cause = "Post-deployment health check failure"
            confidence = "Medium"

    return {
        "log_file": log_file,
        "likely_cause": likely_cause,
        "confidence": confidence,
        "evidence": error_lines
    }
