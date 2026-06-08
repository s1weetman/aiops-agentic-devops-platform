from pydantic import BaseModel, Field


class ToolCallRecord(BaseModel):
    tool_name: str
    input_summary: str
    output_summary: str
    status: str = "completed"


class EvidenceRecord(BaseModel):
    source: str
    summary: str
    details: list[str] = Field(default_factory=list)


class HandoffRecord(BaseModel):
    from_agent: str
    to_agent: str
    reason: str


class AgentStepRecord(BaseModel):
    agent_name: str
    status: str
    action_summary: str
    tools_called: list[ToolCallRecord] = Field(default_factory=list)
    evidence_found: list[EvidenceRecord] = Field(default_factory=list)
    decision_summary: str | None = None
    workflow_decision: dict | None = None
    handoff_to: str | None = None


class WorkflowTrace(BaseModel):
    status: str
    summary: str
    steps: list[AgentStepRecord] = Field(default_factory=list)
    handoffs: list[HandoffRecord] = Field(default_factory=list)
