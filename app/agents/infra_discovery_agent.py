from app.tools.cmdb_tools import get_application_profile, get_application_dependencies


def discover_infrastructure(application_name: str) -> dict:
    """
    Discover application infrastructure and dependencies from mock CMDB data.
    """
    profile = get_application_profile(application_name)
    dependencies = get_application_dependencies(application_name)

    return {
        "application_name": application_name,
        "environment": profile.get("environment"),
        "platform": profile.get("platform"),
        "runtime": profile.get("runtime"),
        "business_function": profile.get("business_function"),
        "dependencies": dependencies,
        "owners": profile.get("owners", {}),
        "risk_notes": profile.get("risk_notes", [])
    }
