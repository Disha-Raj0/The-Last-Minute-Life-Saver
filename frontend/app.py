import streamlit as st
import requests
import pandas as pd

st.set_page_config(page_title="Proact Scheduler", layout="wide")

st.title("📅 Proact-Scheduler Dashboard")
st.sidebar.header("User Settings")
energy = st.sidebar.selectbox("Energy Profile", ["morning_person", "night_owl"])
start_time = st.sidebar.text_input("Work Start Time", value="08:00")

st.subheader("Current Tasks")
if 'task_list' not in st.session_state:
    st.session_state.task_list = [
        {"title": "Client Meeting Prep", "duration_minutes": 120, "is_deep_work": True},
        {"title": "Project Proposal", "duration_minutes": 180, "is_deep_work": True},
        {"title": "Email Batching", "duration_minutes": 45, "is_deep_work": False}
    ]

# Display current tasks
df_tasks = pd.DataFrame(st.session_state.task_list)
st.table(df_tasks)

if st.button("Generate Optimized Schedule"):
    payload = {
        "tasks": st.session_state.task_list,
        "work_start_time": start_time,
        "energy_profile": energy
    }
    
    # Call the Backend API
    response = requests.post("http://localhost:8000/generate_schedule", json=payload)
    
    if response.status_code == 200:
        data = response.json()
        st.success("Schedule Optimized!")
        
        # Display as Table
        st.table(pd.DataFrame(data['schedule']))
        
        # Show JSON for API export
        with st.expander("View Raw JSON"):
            st.json(data)
    else:
        st.error("Failed to connect to Scheduler Backend.")