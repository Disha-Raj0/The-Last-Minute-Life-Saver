import streamlit as st
import requests
import pandas as pd

st.set_page_config(page_title="Proact Coach", page_icon="🧠")

st.title("🧠 Proact-Coach: Performance Lab")

# Mock Database for the demo
if 'history' not in st.session_state:
    st.session_state.history = [
        {"task_title": "Q1 Report", "completed": True, "deadline_met": True, "completion_time": "14:00", "energy_rating": 4},
        {"task_title": "Email Catchup", "completed": True, "deadline_met": False, "completion_time": "23:30", "energy_rating": 2},
    ]

st.sidebar.header("Log Task Completion")
with st.sidebar.form("log_form"):
    title = st.text_input("Task Title")
    comp = st.checkbox("Completed?")
    ontime = st.checkbox("Met Deadline?")
    time = st.time_input("Time of Completion")
    energy = st.slider("Energy Level (1-5)", 1, 5, 3)
    if st.form_submit_button("Add to History"):
        st.session_state.history.append({
            "task_title": title, "completed": comp, "deadline_met": ontime, 
            "completion_time": time.strftime("%H:%M"), "energy_rating": energy
        })

# Analysis Layout
col1, col2 = st.columns(2)

res = requests.post("http://localhost:8002/analyze", json=st.session_state.history)
if res.status_code == 200:
    data = res.json()
    
    with col1:
        st.metric("Completion Rate", f"{data['completion_rate']}%")
        st.metric("Reliability Score", f"{data['reliability_score']}%")
    
    with col2:
        risk_color = "red" if data['burnout_risk'] == "High" else "orange" if data['burnout_risk'] == "Medium" else "green"
        st.markdown(f"### Burnout Risk: :{risk_color}[{data['burnout_risk']}]")
        st.write(f"**Feedback:** {data['coach_feedback']}")

    st.subheader("💡 Insights")
    for insight in data['insights']:
        st.write(f"- {insight}")

    st.subheader("📊 Historical Data")
    st.table(pd.DataFrame(st.session_state.history))