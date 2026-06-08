from pathlib import Path


LOG_DIR = Path("data/logs")

APPLICATION_LOG_FILES = {
    "claims-api": "claims_api_deployment_failure.log",
    "public-website": "public_website_build_failure.log",
    "auth-service": "auth_service_ssl_failure.log",
    "payment-api": "payment_api_http_500.log",
    "migration-validator": "migration_validator_dns_firewall.log",
    "k8s-worker-service": "k8s_worker_crashloop.log",
}


def get_log_file_for_application(application_name: str) -> str:
    """
    Return the synthetic log file associated with an application scenario.
    """
    return APPLICATION_LOG_FILES.get(application_name, "deployment_failure.log")


def read_deployment_log(log_file: str = "deployment_failure.log") -> str:
    """
    Read a deployment log from the local data/logs directory.
    """
    log_path = LOG_DIR / log_file

    if not log_path.exists():
        raise FileNotFoundError(f"Log file not found: {log_path}")

    return log_path.read_text()


def find_errors_in_log(log_file: str = "deployment_failure.log") -> list[str]:
    """
    Return log lines that contain common error indicators.
    """
    log_content = read_deployment_log(log_file)
    error_keywords = [
        "ERROR",
        "FAILED",
        "FAILURE",
        "TIMEOUT",
        "EXCEPTION",
        "WARN",
        "HTTP 500",
        "CRASHLOOPBACKOFF",
    ]

    matching_lines = []

    for line in log_content.splitlines():
        upper_line = line.upper()
        if any(keyword in upper_line for keyword in error_keywords):
            matching_lines.append(line)

    return matching_lines
