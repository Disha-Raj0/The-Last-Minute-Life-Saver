import streamlit as st
import requests
import pandas as pd
from datetime import datetime, timedelta

st.set_page_config(page_title="Proact Scheduler", page_icon="📅")

st.title("📅 Proact Scheduler: Tomorrow's Power-Play")
st.write("Since you have no meetings tomorrow, we are optimizing for **Maximum Output.**")

# 1. Task Input Section
with st.expander("➕ Add Tomorrow's Tasks", expanded=True):
    col1, col2, col3 = st.columns([3, 1, 1])
    with col1: task_name = st.text_input("Task Name", placeholder="e.g. Finish Project Proposal")
    with col2: importance = st.slider("Importance", 1, 10, 5)
    with col3: hours = st.number_input("Effort (Hrs)", 0.5, 8.0, 1.0)
    
    if st.button("Add Task"):
        if 'task_list' not in st.session_state: st.session_state.task_list = []
        st.session_state.task_list.append({
            "id": str(len(st.session_state.task_list)),
            "title": task_name,
            "importance": importance,
            "urgency": 9 if "Proposal" in task_name else 5, # High urgency for Friday deadlines
            "effort_hours": hours
        })

# 2. Schedule Generation
if 'task_list' in st.session_state and len(st.session_state.task_list) > 0:
    if st.button("🚀 Generate Optimized Schedule"):
        # First, call the Prioritizer API
        try:
            res = requests.post("http://localhost:8000/prioritize", json=st.session_state.task_list)
            prioritized_data = res.json()
            
            # Simple Time Blocking Logic
            start_time = datetime.strptime("08:00", "%H:%M")
            schedule_items = []
            
            for p_task in prioritized_data:
                # Find the original task to get effort_hours
                orig_task = next(t for t in st.session_state.task_list if t['id'] == p_task['id'])
                
                end_time = start_time + timedelta(hours=orig_task['effort_hours'])
                
                schedule_items.append({
                    "Start": start_time.strftime("%H:%M"),
                    "End": end_time.strftime("%H:%M"),
                    "Task": p_task['title'],
                    "Category": p_task['category'],
                    "Score": p_task['priority_score']
                })
                # Add 15 min buffer
                start_time = end_time + timedelta(minutes=15)

            st.subheader("Your AI-Optimized Friday")
            st.table(pd.DataFrame(schedule_items))
            st.success("Strategy: You're tackling your high-score tasks during your morning peak.")
            
        except Exception as e:
            st.error("Make sure prioritizer_api.py is running on port 8000!")

# 3. Clean up
if st.sidebar.button("Clear All Tasks"):
    st.session_state.task_list = []
    st.rerun()