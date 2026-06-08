from app.models.workflow_decision import WorkflowDecision


def _decision_to_dict(decision: WorkflowDecision) -> dict:
    if hasattr(decision, "model_dump"):
        return decision.model_dump()

    return decision.dict()


def _remediation_guardrails(context_summary: dict) -> dict:
    return context_summary.get("remediation_guardrail_summary", {})


def _allowed_actions(context_summary: dict) -> list[str]:
    return _remediation_guardrails(context_summary).get("allowed_without_approval", [])


def _blocked_actions(context_summary: dict) -> list[str]:
    guardrails = _remediation_guardrails(context_summary)
    blocked_actions = []
    blocked_actions.extend(guardrails.get("requires_human_approval", []))
    blocked_actions.extend(guardrails.get("prohibited_in_demo", []))
    return blocked_actions


def _routing_rules(context_summary: dict) -> dict:
    return context_summary.get("routing_policy_summary", {}).get("routing_rules", {})


def _normalize_action(action: str) -> str:
    return action.lower().replace("-", " ").replace("_", " ")


def requires_human_approval(action: str, context_summary: dict) -> bool:
    normalized_action = _normalize_action(action)
    approval_actions = _remediation_guardrails(context_summary).get("requires_human_approval", [])

    if any(required_action in normalized_action for required_action in approval_actions):
        return True

    approval_keywords = ["firewall", "dns", "rollback", "redeploy", "restart", "scale", "secret"]
    return any(keyword in normalized_action for keyword in approval_keywords)


def _recommendation_action_text(recommendation: dict) -> list[str]:
    action_text = []
    action_text.extend(recommendation.get("recommended_actions", []))
    action_text.extend(recommendation.get("validation_steps", []))
    action_text.extend(recommendation.get("rollback_steps", []))
    return action_text


def determine_remediation_risk(recommendation: dict, context_summary: dict) -> str:
    recommended_actions = _recommendation_action_text(recommendation)

    if any(requires_human_approval(action, context_summary) for action in recommended_actions):
        return "medium"

    if recommended_actions:
        return "low"

    return "unknown"


def decide_after_triage(triage_result: dict, context_summary: dict) -> dict:
    issue_type = triage_result.get("issue_type", "Unknown")
    priority = triage_result.get("priority", "Medium")
    next_agent = triage_result.get("next_agent", "Human Review")
    routing_key = issue_type.lower().replace(" / ", "_").replace(" ", "_")
    routing_rule = _routing_rules(context_summary).get(routing_key, {})

    if next_agent == "Human Review":
        decision = "escalate_to_human"
        risk_level = "unknown"
        reason = "Unknown incidents are routed to human review according to the routing policy."
    else:
        decision = "continue_analysis"
        risk_level = "low"
        reason = f"{issue_type} incidents require {next_agent} according to the routing policy."

    return _decision_to_dict(
        WorkflowDecision(
            current_step="after_triage",
            current_agent="Triage Agent",
            decision=decision,
            next_agent=routing_rule.get("next_agents", [next_agent])[0] if routing_rule else next_agent,
            confidence=priority,
            risk_level=risk_level,
            approval_required=False,
            reason=reason,
            evidence_references=[
                f"issue_type={issue_type}",
                f"priority={priority}"
            ],
            allowed_actions=_allowed_actions(context_summary),
            blocked_actions=_blocked_actions(context_summary)
        )
    )


def decide_after_log_analysis(log_analysis: dict, context_summary: dict) -> dict:
    confidence = log_analysis.get("confidence", "Low")
    evidence = log_analysis.get("evidence", [])
    detected_pattern = log_analysis.get("detected_pattern", "unknown")
    timeout_evidence = [
        line for line in evidence
        if "timeout" in line.lower()
    ]

    if confidence == "High" and (timeout_evidence or detected_pattern != "unknown"):
        decision = "continue_analysis"
        next_agent = "Infrastructure Discovery Agent"
        risk_level = "low"
        reason = "High-confidence log evidence was found, so dependency context should be checked next."
    elif confidence == "Low":
        decision = "request_more_context"
        next_agent = "Human Review"
        risk_level = "unknown"
        reason = "Low-confidence log analysis requires additional evidence before recommendation."
    else:
        decision = "continue_analysis"
        next_agent = "Infrastructure Discovery Agent"
        risk_level = "medium"
        reason = "Log evidence is sufficient to continue, but review is recommended."

    return _decision_to_dict(
        WorkflowDecision(
            current_step="after_log_analysis",
            current_agent="Log Analysis Agent",
            decision=decision,
            next_agent=next_agent,
            confidence=confidence,
            risk_level=risk_level,
            approval_required=False,
            reason=reason,
            evidence_references=timeout_evidence or evidence,
            allowed_actions=_allowed_actions(context_summary),
            blocked_actions=_blocked_actions(context_summary)
        )
    )


def decide_after_infra_discovery(
    infra_discovery: dict,
    log_analysis: dict,
    context_summary: dict
) -> dict:
    dependencies = infra_discovery.get("dependencies", {})
    database = dependencies.get("database")
    has_dependency_context = any(value for value in dependencies.values())
    network_ports = dependencies.get("network_ports", [])
    confidence = log_analysis.get("confidence", "Low")

    if has_dependency_context and network_ports:
        decision = "generate_recommendation"
        next_agent = "Recommendation Agent"
        risk_level = "medium"
        reason = "CMDB confirms dependency context and required network port."
    else:
        decision = "escalate_to_human"
        next_agent = "Human Review"
        risk_level = "unknown"
        reason = "Dependency context is missing or incomplete, so human review is required."

    return _decision_to_dict(
        WorkflowDecision(
            current_step="after_infra_discovery",
            current_agent="Infrastructure Discovery Agent",
            decision=decision,
            next_agent=next_agent,
            confidence=confidence,
            risk_level=risk_level,
            approval_required=False,
            reason=reason,
            evidence_references=[
                f"database={database or 'Unknown'}",
                f"dependencies={sorted(dependencies.keys())}",
                f"network_ports={network_ports}"
            ],
            allowed_actions=_allowed_actions(context_summary),
            blocked_actions=_blocked_actions(context_summary)
        )
    )


def decide_after_recommendation(recommendation: dict, context_summary: dict) -> dict:
    risk_level = determine_remediation_risk(recommendation, context_summary)
    recommended_actions = _recommendation_action_text(recommendation)
    approval_required = any(
        requires_human_approval(action, context_summary)
        for action in recommended_actions
    )

    if approval_required:
        decision = "request_human_approval"
        next_agent = "Human Approval Agent"
        reason = "Recommended actions include operational remediation steps that should be reviewed before execution."
    else:
        decision = "complete_workflow"
        next_agent = None
        reason = "Recommendation is documentation-only or diagnostic and does not require approval."

    return _decision_to_dict(
        WorkflowDecision(
            current_step="after_recommendation",
            current_agent="Recommendation Agent",
            decision=decision,
            next_agent=next_agent,
            confidence=recommendation.get("confidence", "Unknown"),
            risk_level=risk_level,
            approval_required=approval_required,
            reason=reason,
            evidence_references=[
                "recommended_actions",
                "remediation_policy.requires_human_approval"
            ],
            allowed_actions=_allowed_actions(context_summary),
            blocked_actions=_blocked_actions(context_summary)
        )
    )
