from app.tools.log_tools import read_deployment_log, find_errors_in_log
from app.tools.cmdb_tools import get_application_profile, get_application_dependencies


def test_read_deployment_log():
    content = read_deployment_log()
    assert "claims-api" in content
    assert "Health check failed" in content


def test_find_errors_in_log():
    errors = find_errors_in_log()
    assert len(errors) > 0
    assert any("Connection timeout" in line for line in errors)


def test_get_application_profile():
    profile = get_application_profile("claims-api")
    assert profile["application_name"] == "claims-api"
    assert profile["platform"] == "AWS Lambda"


def test_get_application_dependencies():
    dependencies = get_application_dependencies("claims-api")
    assert dependencies["database"] == "claims-sql-test"
    assert 1521 in dependencies["network_ports"]
