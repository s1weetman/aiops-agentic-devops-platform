import os
import requests
import streamlit as st


API_URL = os.getenv("API_URL", "http://127.0.0.1:8000/analyze-incident")


def render_backend_unreachable_error() -> None:
    st.error(
        "Backend API is not reachable. Start the FastAPI backend with "
        "`uvicorn app.main:app --reload`, or run the full app with "
        "`docker compose up --build`."
    )


def render_enterprise_context(context_summary: dict) -> None:
    st.subheader("Enterprise Context Loaded")
    st.write(context_summary.get("context_purpose", "Context purpose unavailable."))

    remediation_guardrails = context_summary.get("remediation_guardrail_summary", {})
    routing_policy = context_summary.get("routing_policy_summary", {})

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("**Incident Response Policy**")
        severity_rules = context_summary.get("incident_response_priority_rules", {})
        for severity, rule in severity_rules.items():
            st.write(f"- **{severity.title()}**: {rule.get('action', 'No action defined')}")

        st.markdown("**Remediation Guardrails**")
        st.write(f"- Default mode: `{remediation_guardrails.get('default_mode', 'unknown')}`")
        st.write(
            f"- Human approval required for "
            f"{len(remediation_guardrails.get('requires_human_approval', []))} action types"
        )

    with col2:
        st.markdown("**Routing Policy**")
        st.write(f"- Default start: `{routing_policy.get('default_start', 'unknown')}`")
        st.write(f"- Decision outputs: {len(routing_policy.get('decision_outputs', []))}")
        st.write(f"- Fail-forward rules: {len(routing_policy.get('fail_forward_rules', []))}")

        st.markdown("**Directory Context Loaded**")
        loaded_directories = context_summary.get("directory_contexts_loaded", [])
        st.write(f"- {len(loaded_directories)} directory context files loaded")

    with st.expander("Directory Context Loaded"):
        for directory_path in context_summary.get("directory_contexts_loaded", []):
            st.markdown(f"**{directory_path}/CONTEXT.md**")
            st.caption(context_summary.get("directory_contexts", {}).get(directory_path, ""))


def render_agent_timeline(workflow_trace: dict) -> None:
    st.subheader("Agent Execution Timeline")

    for step in workflow_trace.get("steps", []):
        with st.container(border=True):
            col1, col2 = st.columns([1, 3])

            with col1:
                st.markdown(f"**{step['agent_name']}**")
                st.caption(step["status"].title())

            with col2:
                st.write(step["action_summary"])

                if step.get("decision_summary"):
                    st.markdown(f"**Decision:** {step['decision_summary']}")

                workflow_decision = step.get("workflow_decision")
                if workflow_decision:
                    st.write(
                        f"Risk: `{workflow_decision['risk_level']}` | "
                        f"Approval required: `{workflow_decision['approval_required']}`"
                    )

                if step.get("handoff_to"):
                    st.markdown(f"**Handoff:** {step['agent_name']} -> {step['handoff_to']}")

                tools_called = step.get("tools_called", [])
                if tools_called:
                    st.markdown("**Tools Called**")
                    for tool_call in tools_called:
                        st.write(
                            f"- `{tool_call['tool_name']}`: "
                            f"{tool_call['output_summary']}"
                        )

                evidence_found = step.get("evidence_found", [])
                if evidence_found:
                    st.markdown("**Evidence Found**")
                    for evidence in evidence_found:
                        st.write(f"- {evidence['summary']}")
                        for detail in evidence.get("details", []):
                            st.caption(detail)


def render_fail_forward_decisions(workflow_decisions: list[dict]) -> None:
    st.subheader("Fail-Forward Decisions")

    risk_indicators = {
        "low": "Low risk",
        "medium": "Medium risk",
        "high": "High risk",
        "unknown": "Unknown risk",
    }

    for decision in workflow_decisions:
        with st.container(border=True):
            col1, col2, col3, col4 = st.columns(4)

            with col1:
                st.markdown(f"**{decision['current_agent']}**")
                st.caption(decision["current_step"])

            with col2:
                st.write(f"Decision: `{decision['decision']}`")
                st.write(f"Next: `{decision.get('next_agent') or 'Workflow Complete'}`")

            with col3:
                st.write(f"Confidence: `{decision['confidence']}`")
                st.write(risk_indicators.get(decision["risk_level"], decision["risk_level"]))

            with col4:
                if decision["approval_required"]:
                    st.warning("Human approval required")
                else:
                    st.success("No approval required")

            st.write(decision["reason"])

            if decision.get("evidence_references"):
                st.markdown("**Evidence References**")
                for evidence_reference in decision["evidence_references"]:
                    st.caption(evidence_reference)


st.set_page_config(
    page_title="AI Ops Multi-Agent DevOps Assistant",
    page_icon="🤖",
    layout="wide"
)

st.title("AI Ops Multi-Agent DevOps Assistant")
st.write(
    "Multi-agent DevOps incident triage, log analysis, infrastructure discovery, "
    "and remediation recommendation demo."
)

application_name = st.selectbox(
    "Application",
    options=["claims-api", "public-website"]
)

incident_summary = st.text_area(
    "Incident Summary",
    value="The claims-api deployment failed during post-deployment validation."
)

if st.button("Analyze Incident"):
    payload = {
        "application_name": application_name,
        "incident_summary": incident_summary
    }

    try:
        with st.spinner("Agents are analyzing the incident..."):
            response = requests.post(API_URL, json=payload, timeout=30)
    except (requests.exceptions.ConnectionError, requests.exceptions.Timeout):
        render_backend_unreachable_error()
        st.stop()

    if response.status_code == 200:
        result = response.json()

        render_enterprise_context(result["context_summary"])

        with st.expander("Raw Context Summary"):
            st.json(result["context_summary"])

        render_agent_timeline(result["workflow_trace"])

        with st.expander("Full Workflow Trace"):
            st.json(result["workflow_trace"])

        render_fail_forward_decisions(result["workflow_decisions"])

        with st.expander("Raw Workflow Decisions"):
            st.json(result["workflow_decisions"])

        st.subheader("Executive Summary")
        st.write(result["recommendation"]["executive_summary"])

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("Issue Type", result["triage"]["issue_type"])

        with col2:
            st.metric("Priority", result["triage"]["priority"])

        with col3:
            st.metric("Confidence", result["log_analysis"]["confidence"])

        st.subheader("Likely Cause")
        st.write(result["log_analysis"]["likely_cause"])

        st.subheader("Recommended Actions")
        for action in result["recommendation"]["recommended_actions"]:
            st.write(f"- {action}")

        st.subheader("Validation Steps")
        for step in result["recommendation"]["validation_steps"]:
            st.write(f"- {step}")

        st.subheader("Rollback Steps")
        for step in result["recommendation"]["rollback_steps"]:
            st.write(f"- {step}")

        with st.expander("View Full Agent Output"):
            st.json(result)

    else:
        st.error(f"API error: {response.status_code}")
        st.text(response.text)
