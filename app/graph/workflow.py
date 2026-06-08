from app.agents.triage_agent import triage_incident
from app.agents.log_analysis_agent import analyze_deployment_logs
from app.agents.infra_discovery_agent import discover_infrastructure
from app.agents.recommendation_agent import generate_recommendation
from app.graph.decision_engine import (
    decide_after_infra_discovery,
    decide_after_log_analysis,
    decide_after_recommendation,
    decide_after_triage,
)
from app.models.workflow_trace import (
    AgentStepRecord,
    EvidenceRecord,
    HandoffRecord,
    ToolCallRecord,
    WorkflowTrace,
)
from app.tools.context_tools import load_relevant_context_for_incident


def _trace_to_dict(trace: WorkflowTrace) -> dict:
    if hasattr(trace, "model_dump"):
        return trace.model_dump()

    return trace.dict()


def _build_context_summary(context: dict) -> dict:
    global_context = context.get("global_context", {})
    incident_policy = context.get("incident_response_policy", {})
    remediation_policy = context.get("remediation_policy", {})
    routing_policy = context.get("agent_routing_policy", {})
    directory_contexts = context.get("directory_contexts", {})

    project = global_context.get("project", {})
    context_layer = global_context.get("context_layer", {})
    incident_response = incident_policy.get("incident_response", {})
    remediation = remediation_policy.get("remediation_policy", {})
    routing = routing_policy.get("agent_routing", {})

    return {
        "context_purpose": context_layer.get("purpose", "Context purpose unavailable."),
        "global_project_purpose": project.get("description", "Project description unavailable."),
        "operating_model": project.get("operating_model", "unknown"),
        "autonomy_level": project.get("autonomy_level", "unknown"),
        "incident_response_priority_rules": incident_response.get("severity_rules", {}),
        "incident_response_evidence_requirements": incident_response.get("evidence_requirements", []),
        "remediation_guardrail_summary": {
            "default_mode": remediation.get("default_mode", "unknown"),
            "allowed_without_approval": remediation.get("allowed_without_approval", []),
            "requires_human_approval": remediation.get("requires_human_approval", []),
            "prohibited_in_demo": remediation.get("prohibited_in_demo", []),
        },
        "routing_policy_summary": {
            "default_start": routing.get("default_start", "unknown"),
            "routing_rules": routing.get("routing_rules", {}),
            "fail_forward_rules": routing.get("fail_forward_rules", []),
            "decision_outputs": routing.get("decision_outputs", []),
        },
        "directory_contexts_loaded": sorted(directory_contexts.keys()),
        "directory_contexts": directory_contexts,
    }


def run_incident_workflow(application_name: str, incident_summary: str) -> dict:
    """
    Run the full multi-agent DevOps incident workflow.

    Current version uses direct Python orchestration.
    Later version will be upgraded to LangGraph.
    """
    trace_steps = [
        AgentStepRecord(
            agent_name="Intake",
            status="completed",
            action_summary="Incident received and prepared for multi-agent analysis.",
            evidence_found=[
                EvidenceRecord(
                    source="incident_summary",
                    summary="User-provided incident summary captured.",
                    details=[incident_summary]
                )
            ],
            handoff_to="Context Loader"
        )
    ]
    handoffs = [
        HandoffRecord(
            from_agent="Intake",
            to_agent="Context Loader",
            reason="Incident context is ready for policy and guidance loading."
        )
    ]
    context = load_relevant_context_for_incident(application_name, incident_summary)
    context_summary = _build_context_summary(context)
    loaded_directories = context_summary["directory_contexts_loaded"]
    trace_steps.append(
        AgentStepRecord(
            agent_name="Context Loader",
            status="completed",
            action_summary="Loaded enterprise context layer for incident analysis.",
            tools_called=[
                ToolCallRecord(
                    tool_name="load_global_context",
                    input_summary="context/global_context.yaml",
                    output_summary="Loaded global project purpose and operating model."
                ),
                ToolCallRecord(
                    tool_name="load_incident_response_policy",
                    input_summary="context/incident_response_policy.yaml",
                    output_summary="Loaded incident priority, evidence, and escalation rules."
                ),
                ToolCallRecord(
                    tool_name="load_remediation_policy",
                    input_summary="context/remediation_policy.yaml",
                    output_summary="Loaded remediation guardrails and approval policy."
                ),
                ToolCallRecord(
                    tool_name="load_agent_routing_policy",
                    input_summary="context/agent_routing_policy.yaml",
                    output_summary="Loaded agent routing and fail-forward rules."
                )
            ],
            evidence_found=[
                EvidenceRecord(
                    source="context/",
                    summary="Context files loaded successfully.",
                    details=[
                        "global_context.yaml",
                        "incident_response_policy.yaml",
                        "remediation_policy.yaml",
                        "agent_routing_policy.yaml"
                    ]
                ),
                EvidenceRecord(
                    source="context/remediation_policy.yaml",
                    summary="Remediation guardrails loaded.",
                    details=context_summary["remediation_guardrail_summary"]["requires_human_approval"]
                ),
                EvidenceRecord(
                    source="context/agent_routing_policy.yaml",
                    summary="Routing policy loaded.",
                    details=context_summary["routing_policy_summary"]["fail_forward_rules"]
                ),
                EvidenceRecord(
                    source="CONTEXT.md",
                    summary="Directory context descriptions loaded.",
                    details=loaded_directories
                )
            ],
            decision_summary="Use external enterprise context to frame triage, evidence review, and remediation guidance.",
            handoff_to="Triage Agent"
        )
    )
    handoffs.append(
        HandoffRecord(
            from_agent="Context Loader",
            to_agent="Triage Agent",
            reason="Policy context is loaded and ready for initial classification."
        )
    )

    workflow_decisions = []

    triage = triage_incident(incident_summary)
    triage_decision = decide_after_triage(triage, context_summary)
    workflow_decisions.append(triage_decision)
    trace_steps.append(
        AgentStepRecord(
            agent_name="Triage Agent",
            status="completed",
            action_summary=(
                f"Triage Agent classified issue as {triage['issue_type']} "
                f"with {triage['priority']} priority."
            ),
            decision_summary=(
                f"{triage_decision['decision']} -> {triage_decision['next_agent']}. "
                f"{triage_decision['reason']}"
            ),
            workflow_decision=triage_decision,
            handoff_to="Log Analysis Agent"
        )
    )
    handoffs.append(
        HandoffRecord(
            from_agent="Triage Agent",
            to_agent="Log Analysis Agent",
            reason="Deployment failure classification requires log evidence."
        )
    )

    log_analysis = analyze_deployment_logs(application_name=application_name)
    log_decision = decide_after_log_analysis(log_analysis, context_summary)
    workflow_decisions.append(log_decision)
    timeout_evidence = [
        line for line in log_analysis["evidence"]
        if "timeout" in line.lower()
    ]
    log_evidence = timeout_evidence or log_analysis["evidence"]
    trace_steps.append(
        AgentStepRecord(
            agent_name="Log Analysis Agent",
            status="completed",
            action_summary=(
                f"Log Analysis Agent reviewed {log_analysis['log_file']} and "
                f"identified likely cause: {log_analysis['likely_cause']}."
            ),
            tools_called=[
                ToolCallRecord(
                    tool_name="find_errors_in_log",
                    input_summary=f"log_file={log_analysis['log_file']}",
                    output_summary=f"Found {len(log_analysis['evidence'])} error or failure lines."
                )
            ],
            evidence_found=[
                EvidenceRecord(
                    source=log_analysis["log_file"],
                    summary=f"{log_analysis['likely_cause']} evidence found in logs.",
                    details=log_evidence
                )
            ],
            decision_summary=(
                f"{log_decision['decision']} -> {log_decision['next_agent']}. "
                f"{log_decision['reason']}"
            ),
            workflow_decision=log_decision,
            handoff_to="Infrastructure Discovery Agent"
        )
    )
    handoffs.append(
        HandoffRecord(
            from_agent="Log Analysis Agent",
            to_agent="Infrastructure Discovery Agent",
            reason="Timeout evidence requires application dependency context."
        )
    )

    infra_discovery = discover_infrastructure(application_name)
    dependencies = infra_discovery["dependencies"]
    database = dependencies.get("database", "Unknown")
    ports = dependencies.get("network_ports", [])
    infra_decision = decide_after_infra_discovery(infra_discovery, log_analysis, context_summary)
    workflow_decisions.append(infra_decision)
    trace_steps.append(
        AgentStepRecord(
            agent_name="Infrastructure Discovery Agent",
            status="completed",
            action_summary=(
                "Infrastructure Discovery Agent loaded application profile and "
                "dependency context from the mock CMDB."
            ),
            tools_called=[
                ToolCallRecord(
                    tool_name="get_application_profile",
                    input_summary=f"application_name={application_name}",
                    output_summary=(
                        f"Found {infra_discovery['platform']} profile for "
                        f"{infra_discovery['environment']} environment."
                    )
                ),
                ToolCallRecord(
                    tool_name="get_application_dependencies",
                    input_summary=f"application_name={application_name}",
                    output_summary=(
                        f"Found database dependency {database} and network ports {ports}."
                    )
                )
            ],
            evidence_found=[
                EvidenceRecord(
                    source="mock_cmdb",
                    summary="Application dependency evidence found.",
                    details=[
                        f"database={database}",
                        f"network_ports={ports}"
                    ]
                )
            ],
            decision_summary=(
                f"{infra_decision['decision']} -> {infra_decision['next_agent']}. "
                f"{infra_decision['reason']}"
            ),
            workflow_decision=infra_decision,
            handoff_to="Recommendation Agent"
        )
    )
    handoffs.append(
        HandoffRecord(
            from_agent="Infrastructure Discovery Agent",
            to_agent="Recommendation Agent",
            reason="Recommendation planning needs triage, log, and dependency context."
        )
    )

    recommendation = generate_recommendation(
        application_name=application_name,
        triage_result=triage,
        log_analysis=log_analysis,
        infra_discovery=infra_discovery
    )
    recommendation_decision = decide_after_recommendation(recommendation, context_summary)
    workflow_decisions.append(recommendation_decision)
    trace_steps.append(
        AgentStepRecord(
            agent_name="Recommendation Agent",
            status="completed",
            action_summary=(
                "Recommendation Agent generated recommended actions, validation "
                "steps, and rollback steps."
            ),
            evidence_found=[
                EvidenceRecord(
                    source="workflow_context",
                    summary="Recommendation grounded in triage, log, and CMDB evidence.",
                    details=[
                        f"issue_type={triage['issue_type']}",
                        f"likely_cause={log_analysis['likely_cause']}",
                        f"database={database}"
                    ]
                )
            ],
            decision_summary=(
                f"{recommendation_decision['decision']} -> "
                f"{recommendation_decision['next_agent'] or 'Workflow Complete'}. "
                f"{recommendation_decision['reason']}"
            ),
            workflow_decision=recommendation_decision,
            handoff_to=recommendation_decision["next_agent"]
        )
    )
    trace_steps.append(
        AgentStepRecord(
            agent_name="Fail-Forward Decision Engine",
            status="completed",
            action_summary="Evaluated routing and workflow decisions using policy and enterprise context.",
            evidence_found=[
                EvidenceRecord(
                    source="workflow_decisions",
                    summary="Fail-forward decisions recorded for major agent steps.",
                    details=[
                        f"{decision['current_agent']}={decision['decision']}"
                        for decision in workflow_decisions
                    ]
                )
            ],
            decision_summary=(
                "Policy-aware workflow decisions determine next agent, risk level, "
                "confidence, and approval requirements."
            )
        )
    )
    workflow_trace = WorkflowTrace(
        status="completed",
        summary="Workflow completed with triage, evidence gathering, dependency discovery, recommendation generation, and fail-forward decisions.",
        steps=trace_steps,
        handoffs=handoffs
    )

    return {
        "application_name": application_name,
        "incident_summary": incident_summary,
        "triage": triage,
        "log_analysis": log_analysis,
        "infra_discovery": infra_discovery,
        "recommendation": recommendation,
        "context_summary": context_summary,
        "workflow_decisions": workflow_decisions,
        "workflow_trace": _trace_to_dict(workflow_trace)
    }


def print_workflow_result(result: dict) -> None:
    """
    Pretty-print the workflow result for local testing.
    """
    print("")
    print("AI Ops Multi-Agent DevOps Assistant Workflow Result")
    print("====================================")
    print(f"Application: {result['application_name']}")
    print(f"Issue Type: {result['triage']['issue_type']}")
    print(f"Priority: {result['triage']['priority']}")
    print(f"Likely Cause: {result['log_analysis']['likely_cause']}")
    print(f"Confidence: {result['log_analysis']['confidence']}")

    print("")
    print("Executive Summary:")
    print(result["recommendation"]["executive_summary"])

    print("")
    print("Recommended Actions:")
    for action in result["recommendation"]["recommended_actions"]:
        print(f"- {action}")

    print("")
    print("Validation Steps:")
    for step in result["recommendation"]["validation_steps"]:
        print(f"- {step}")

    print("")
    print("Rollback Steps:")
    for step in result["recommendation"]["rollback_steps"]:
        print(f"- {step}")


if __name__ == "__main__":
    workflow_result = run_incident_workflow(
        application_name="claims-api",
        incident_summary="The claims-api deployment failed during post-deployment validation."
    )

    print_workflow_result(workflow_result)
