from pathlib import Path


LOG_DIR = Path("data/logs")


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
    error_keywords = ["ERROR", "FAILED", "TIMEOUT", "EXCEPTION"]

    matching_lines = []

    for line in log_content.splitlines():
        upper_line = line.upper()
        if any(keyword in upper_line for keyword in error_keywords):
            matching_lines.append(line)

    return matching_lines
