from pathlib import Path
from typing import Any

import yaml


PROJECT_ROOT = Path(__file__).resolve().parents[2]
CONTEXT_DIR = PROJECT_ROOT / "context"

KNOWN_YAML_CONTEXT_FILES = {
    "context/global_context.yaml",
    "context/incident_response_policy.yaml",
    "context/remediation_policy.yaml",
    "context/agent_routing_policy.yaml",
}

KNOWN_DIRECTORY_CONTEXTS = {
    "app",
    "app/agents",
    "app/tools",
    "data",
    "data/logs",
    "data/cmdb",
    "mcp_server",
    "k8s",
}

BLOCKED_FILENAMES = {".env"}
BLOCKED_NAME_PARTS = {"secret", "credential", "token", "key"}


def _relative_project_path(path: Path) -> str:
    return path.relative_to(PROJECT_ROOT).as_posix()


def _is_safe_project_file(path: Path) -> bool:
    try:
        resolved_path = path.resolve()
        resolved_path.relative_to(PROJECT_ROOT)
    except ValueError:
        return False

    path_parts = {part.lower() for part in resolved_path.parts}
    name = resolved_path.name.lower()

    if name in BLOCKED_FILENAMES:
        return False

    if any(blocked_part in name for blocked_part in BLOCKED_NAME_PARTS):
        return False

    if path_parts.intersection(BLOCKED_FILENAMES):
        return False

    return True


def _resolve_known_yaml_context(path: str) -> tuple[Path | None, dict[str, Any] | None]:
    candidate = (PROJECT_ROOT / path).resolve()

    if not _is_safe_project_file(candidate):
        return None, {"error": "unsafe_path", "path": path}

    relative_path = _relative_project_path(candidate)
    if relative_path not in KNOWN_YAML_CONTEXT_FILES:
        return None, {"error": "unknown_context_file", "path": path}

    return candidate, None


def load_yaml_context(path: str) -> dict:
    context_path, error = _resolve_known_yaml_context(path)
    if error:
        return error

    if context_path is None or not context_path.exists():
        return {"error": "context_file_missing", "path": path}

    try:
        with context_path.open("r", encoding="utf-8") as file:
            return yaml.safe_load(file) or {}
    except yaml.YAMLError as exc:
        return {"error": "invalid_yaml", "path": path, "details": str(exc)}
    except OSError as exc:
        return {"error": "context_file_unreadable", "path": path, "details": str(exc)}


def load_text_context(path: str) -> str:
    candidate = (PROJECT_ROOT / path).resolve()

    if not _is_safe_project_file(candidate):
        return f"Context file blocked by safe path policy: {path}"

    try:
        relative_path = _relative_project_path(candidate)
    except ValueError:
        return f"Context file is outside the project directory: {path}"

    approved_context_files = {
        f"{directory_path}/CONTEXT.md"
        for directory_path in KNOWN_DIRECTORY_CONTEXTS
    }

    if relative_path not in approved_context_files:
        return f"Context file is not an approved CONTEXT.md file: {path}"

    if not candidate.exists():
        return f"Context file not found: {path}"

    try:
        return candidate.read_text(encoding="utf-8")
    except OSError as exc:
        return f"Context file could not be read: {path}. Error: {exc}"


def load_global_context() -> dict:
    return load_yaml_context("context/global_context.yaml")


def load_incident_response_policy() -> dict:
    return load_yaml_context("context/incident_response_policy.yaml")


def load_remediation_policy() -> dict:
    return load_yaml_context("context/remediation_policy.yaml")


def load_agent_routing_policy() -> dict:
    return load_yaml_context("context/agent_routing_policy.yaml")


def load_directory_context(directory_path: str) -> str:
    normalized_directory = directory_path.strip("/").replace("\\", "/")

    if normalized_directory not in KNOWN_DIRECTORY_CONTEXTS:
        return f"Directory context is not approved for loading: {directory_path}"

    return load_text_context(f"{normalized_directory}/CONTEXT.md")


def load_relevant_context_for_incident(application_name: str, incident_summary: str) -> dict:
    directory_contexts = {
        directory_path: load_directory_context(directory_path)
        for directory_path in sorted(KNOWN_DIRECTORY_CONTEXTS)
    }

    return {
        "application_name": application_name,
        "incident_summary": incident_summary,
        "global_context": load_global_context(),
        "incident_response_policy": load_incident_response_policy(),
        "remediation_policy": load_remediation_policy(),
        "agent_routing_policy": load_agent_routing_policy(),
        "directory_contexts": directory_contexts,
    }
