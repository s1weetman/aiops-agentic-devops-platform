from fastapi import APIRouter

from app.graph.workflow import run_incident_workflow
from app.models.schemas import IncidentRequest, WorkflowResponse


router = APIRouter()


@router.get("/health")
def health_check() -> dict:
    return {
        "status": "ok",
        "service": "aiops-agentic-devops-platform"
    }


@router.post("/analyze-incident", response_model=WorkflowResponse)
def analyze_incident(request: IncidentRequest) -> dict:
    result = run_incident_workflow(
        application_name=request.application_name,
        incident_summary=request.incident_summary
    )

    return result
