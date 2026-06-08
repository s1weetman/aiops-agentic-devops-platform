from pydantic import BaseModel, Field


class DecisionReason(BaseModel):
    summary: str
    policy_references: list[str] = Field(default_factory=list)


class DecisionOutcome(BaseModel):
    decision: str
    next_agent: str | None = None
    approval_required: bool = False


class WorkflowDecision(BaseModel):
    current_step: str
    current_agent: str
    decision: str
    next_agent: str | None = None
    confidence: str
    risk_level: str
    approval_required: bool
    reason: str
    evidence_references: list[str] = Field(default_factory=list)
    allowed_actions: list[str] = Field(default_factory=list)
    blocked_actions: list[str] = Field(default_factory=list)
