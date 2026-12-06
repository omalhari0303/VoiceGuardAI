import os
import requests
import streamlit as st

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")
st.set_page_config(page_title="VoiceGuard AI", page_icon="🛡️", layout="wide")
st.title("🛡️ VoiceGuard AI")
st.caption("Voice-agent safety, monitoring and compliance verification")

try:
    metrics = requests.get(f"{API_URL}/api/v1/metrics", timeout=3).json()
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Audited calls", metrics["total_calls"])
    c2.metric("Flagged calls", metrics["flagged_calls"])
    c3.metric("Clean calls", metrics["clean_calls"])
    c4.metric("Flag rate", f'{metrics["flag_rate"]}%')
    st.subheader("Risk breakdown")
    st.bar_chart(metrics["risk_breakdown"])
except requests.RequestException:
    st.warning("Cannot reach the API yet. Start the API service and refresh this page.")

st.subheader("Analyze a transcript")
transcript = st.text_area("Paste an AI voice-agent response or transcript", height=130,
    placeholder="Your loan is guaranteed to be approved tomorrow.")
if st.button("Analyze transcript", type="primary"):
    if not transcript.strip():
        st.error("Enter a transcript first.")
    else:
        try:
            response = requests.post(f"{API_URL}/api/v1/analyze",
                json={"transcript": transcript}, timeout=10)
            response.raise_for_status()
            result = response.json()
            st.metric("Risk level", result["risk_level"], f'Score: {result["risk_score"]}/100')
            if result["violations"]:
                st.error("Potential policy violation detected")
                st.json(result["violations"])
            else:
                st.success("No configured rule matched. This does not prove the transcript is safe.")
        except requests.RequestException as exc:
            st.error(f"API request failed: {exc}")

st.subheader("Recent audited calls")
try:
    rows = requests.get(f"{API_URL}/api/v1/calls?limit=50", timeout=3).json()["calls"]
    if rows:
        st.dataframe([{
            "Call ID": x["call_id"], "Agent": x["agent_id"],
            "Risk": x["risk_level"], "Score": x["risk_score"],
            "Violation": x["violation_detected"], "Created": x["created_at"]
        } for x in rows], use_container_width=True)
    else:
        st.info("No calls stored yet. Submit a call through the API or analyze a transcript above.")
except requests.RequestException:
    st.info("Recent calls are unavailable until the API is running.")
