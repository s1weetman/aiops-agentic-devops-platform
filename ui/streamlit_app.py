import os
import requests
import streamlit as st


API_URL = os.getenv("API_URL", "http://127.0.0.1:8000/analyze-incident")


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

    with st.spinner("Agents are analyzing the incident..."):
        response = requests.post(API_URL, json=payload, timeout=30)

    if response.status_code == 200:
        result = response.json()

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
