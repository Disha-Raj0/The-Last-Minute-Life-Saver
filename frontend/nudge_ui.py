import streamlit as st
import requests
import time

st.set_page_config(page_title="Proact Nudge", page_icon="🔔")

st.title("🔔 Proact-Nudge Monitor")

# Simulated task data (Your current reality)
tasks = [
    {
        "title": "Project Proposal",
        "deadline": "2026-06-26 15:00",
        "progress_percent": 40,
        "importance": 10
    }
]

st.write("Monitoring your deadlines in real-time...")

# Continuous Loop to check for risks
while True:
    res = requests.post("http://localhost:8003/check_risks", json=tasks)
    if res.status_code == 200:
        data = res.json()
        if data['active_nudges']:
            for nudge in data['active_nudges']:
                st.error(f"**{nudge['severity']} ALERT**: {nudge['message']}")
                st.info(f"👉 **Try this Micro-Action:** {nudge['micro_action']}")
                
                # Firm coaching logic
                if nudge['severity'] == "CRITICAL":
                    st.warning("⚠️ PROACT-FIRM: I am recommending you close all tabs except your Proposal document NOW.")
    
    time.sleep(30) # Check every 30 seconds
    st.rerun()