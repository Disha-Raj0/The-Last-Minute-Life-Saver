import streamlit as st
import requests

st.set_page_config(page_title="Proact Reviewer", page_icon="🏁")

st.title("🏁 End-of-Day Review")

# Simulated Task List
tasks = {
    "t1": "Client Meeting Prep",
    "t2": "Project Proposal",
    "t3": "Exercise",
    "t4": "Emails"
}

st.subheader("What did you actually finish?")
completed = []
for tid, title in tasks.items():
    if st.checkbox(title, key=tid):
        completed.append(tid)

if st.button("Close My Day"):
    payload = {
        "planned_ids": list(tasks.keys()),
        "completed_ids": completed,
        "current_streak": 3 # Example current streak
    }
    
    res = requests.post("http://localhost:8004/generate_review", json=payload)
    
    if res.status_code == 200:
        data = res.json()
        st.balloons()
        st.header(f"Daily Score: {data['score']}%")
        st.success(f"New Streak: {data['streak']} Days")
        st.info(f"**Feedback:** {data['feedback']}")
        st.warning(f"**Note:** {data['tomorrow_adjustment']}")
    else:
        st.error("Review API Offline.")