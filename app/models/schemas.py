from pydantic import BaseModel, Field


class IncidentRequest(BaseModel):
    application_name: str = Field(..., example="claims-api")
    incident_summary: str = Field(
        ...,
        example="The claims-api deployment failed during post-deployment validation."
    )


class WorkflowResponse(BaseModel):
    application_name: str
    incident_summary: str
    triage: dict
    log_analysis: dict
    infra_discovery: dict
    recommendation: dict
    context_summary: dict
    workflow_decisions: list[dict]
    workflow_trace: dict
