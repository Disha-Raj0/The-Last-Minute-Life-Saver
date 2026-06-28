import streamlit as st
import requests
import pandas as pd
from datetime import datetime, timedelta

# --- PAGE CONFIG ---
st.set_page_config(page_title="Proact AI Suite", page_icon="🚀", layout="wide")

# --- DYNAMIC DATE LOGIC ---
today_date = datetime.now()
day_name = today_date.strftime("%A") # Gets 'Monday', 'Tuesday', etc.
display_date = today_date.strftime("%B %d, %Y")

# --- SESSION STATE ---
if 'tasks' not in st.session_state:
    st.session_state.tasks = []

# --- SIDEBAR SETTINGS ---
with st.sidebar:
    st.title("⚙️ Day Settings")
    # Let user choose when their day starts globally
    day_start_input = st.time_input("When does your work day start?", value=datetime.strptime("08:00", "%H:%M").time())
    st.divider()
    if st.button("Clear All Tasks"):
        st.session_state.tasks = []
        st.rerun()

# --- MAIN INTERFACE ---
st.title(f"🚀 Proact: Your AI-Optimized {day_name}")
st.write(f"Today is **{display_date}**")

# --- TASK ENTRY SECTION ---
with st.expander("➕ Add a Task to your Calendar", expanded=True):
    col1, col2, col3, col4 = st.columns([2, 1, 1, 1])
    
    t_name = col1.text_input("Task Name", placeholder="e.g. Project Proposal")
    t_imp = col2.select_slider("Importance", options=range(1, 11), value=7)
    t_dur = col3.number_input("Effort (Hrs)", 0.5, 8.0, 1.0, step=0.5)
    
    # Choice: AI Suggested or Manual
    t_type = col4.radio("Timing", ["AI Suggests", "I Choose"])
    chosen_time = None
    if t_type == "I Choose":
        chosen_time = col4.time_input("Start Time", value=day_start_input)

    if st.button("Add Task"):
        if t_name:
            st.session_state.tasks.append({
                "title": t_name,
                "importance": t_imp,
                "duration": t_dur,
                "start_time": chosen_time.strftime("%H:%M") if chosen_time else None,
                "type": "Manual" if chosen_time else "AI"
            })
            st.rerun()

# --- SCHEDULING LOGIC ---
if st.session_state.tasks:
    st.subheader(f"The Plan for {day_name}")
    
    if st.button("🪄 Finalize My Schedule"):
        schedule_data = []
        # Sort manual tasks by time, then AI tasks by importance
        manual_tasks = [t for t in st.session_state.tasks if t['type'] == "Manual"]
        manual_tasks.sort(key=lambda x: x['start_time'])
        
        ai_tasks = [t for t in st.session_state.tasks if t['type'] == "AI"]
        ai_tasks.sort(key=lambda x: x['importance'], reverse=True)

        # Start calculating blocks
        current_time = datetime.combine(today_date.date(), day_start_input)
        
        # Merge logic (Simple version: Manuals fixed, AIs fill gaps)
        # For this logic, we will place all tasks in sequence, respecting manual starts where they appear
        all_planned = []
        
        # This is a basic sequential builder that respects user start times
        temp_time = current_time
        for task in (manual_tasks + ai_tasks):
            if task['type'] == "Manual":
                start = datetime.combine(today_date.date(), datetime.strptime(task['start_time'], "%H:%M").time())
            else:
                start = temp_time
            
            end = start + timedelta(hours=task['duration'])
            
            all_planned.append({
                "Start": start.strftime("%H:%M"),
                "End": end.strftime("%H:%M"),
                "Task": task['title'],
                "Mode": "👤 User Choice" if task['type'] == "Manual" else "🤖 AI Optimized"
            })
            temp_time = end + timedelta(minutes=15) # 15m Buffer

        st.table(pd.DataFrame(all_planned))
        st.success(f"Strategy: Your {day_name} is balanced between your fixed commitments and AI priorities.")

else:
    st.info(f"Your {day_name} list is currently empty. Add tasks above to begin.")