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

        render_agent_timeline(result["workflow_trace"])

        with st.expander("Full Workflow Trace"):
            st.json(result["workflow_trace"])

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
