import json
from pathlib import Path
from typing import Any


CMDB_FILE = Path("data/cmdb/applications.json")


def load_cmdb() -> dict[str, Any]:
    """
    Load the mock CMDB/application inventory.
    """
    if not CMDB_FILE.exists():
        raise FileNotFoundError(f"CMDB file not found: {CMDB_FILE}")

    return json.loads(CMDB_FILE.read_text())


def get_application_profile(application_name: str) -> dict[str, Any]:
    """
    Return the CMDB profile for a specific application.
    """
    cmdb = load_cmdb()

    if application_name not in cmdb:
        raise KeyError(f"Application not found in CMDB: {application_name}")

    return cmdb[application_name]


def get_application_dependencies(application_name: str) -> dict[str, Any]:
    """
    Return only the dependency section for a specific application.
    """
    profile = get_application_profile(application_name)
    return profile.get("dependencies", {})
