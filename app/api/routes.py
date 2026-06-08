from fastapi import APIRouter, HTTPException

from app.graph.workflow import run_incident_workflow
from app.models.schemas import IncidentRequest, WorkflowResponse
from app.tools.incident_tools import list_available_incidents, load_incident


router = APIRouter()


@router.get("/health")
def health_check() -> dict:
    return {
        "status": "ok",
        "service": "aiops-agentic-devops-platform"
    }


@router.get("/incidents")
def get_incidents() -> list[dict]:
    return list_available_incidents()


@router.get("/incidents/{incident_id}")
def get_incident(incident_id: str) -> dict:
    try:
        return load_incident(incident_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.post("/analyze-incident", response_model=WorkflowResponse)
def analyze_incident(request: IncidentRequest) -> dict:
    result = run_incident_workflow(
        application_name=request.application_name,
        incident_summary=request.incident_summary
    )

    return result
