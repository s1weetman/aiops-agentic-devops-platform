import json
from pathlib import Path
from typing import Any


INCIDENT_DIR = Path("data/incidents")


def _incident_files() -> list[Path]:
    return sorted(
        path for path in INCIDENT_DIR.glob("*.json")
        if path.name != "sample_incident.json"
    )


def _load_incident_file(path: Path) -> dict[str, Any]:
    if not path.exists():
        raise FileNotFoundError(f"Incident file not found: {path}")

    incident = json.loads(path.read_text())
    incident["display_name"] = f"{incident['application_name']} - {incident['summary']}"
    return incident


def list_available_incidents() -> list[dict]:
    incidents = []

    for path in _incident_files():
        incident = _load_incident_file(path)
        incident["file_name"] = path.name
        incidents.append(incident)

    return sorted(incidents, key=lambda incident: incident["incident_id"])


def load_incident(incident_id_or_file: str) -> dict:
    for path in _incident_files():
        incident = _load_incident_file(path)
        if incident["incident_id"] == incident_id_or_file or path.name == incident_id_or_file:
            incident["file_name"] = path.name
            return incident

    raise KeyError(f"Incident not found: {incident_id_or_file}")


def get_incident_by_application(application_name: str) -> dict:
    for incident in list_available_incidents():
        if incident["application_name"] == application_name:
            return incident

    raise KeyError(f"Incident not found for application: {application_name}")
