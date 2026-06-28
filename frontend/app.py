import streamlit as st
import requests
import pandas as pd
from datetime import datetime, timedelta, time

# --- 1. DYNAMIC CALENDAR DATA ---
now = datetime.now()
current_day = now.strftime("%A")        # e.g., Sunday
current_date = now.strftime("%B %d, %Y") # e.g., June 28, 2026

# --- PAGE CONFIGURATION ---
st.set_page_config(page_title="Proact Power-Play", page_icon="🚀", layout="wide")

# Dark Theme UI Customization
st.markdown("""
    <style>
    .main { background-color: #0e1117; color: white; }
    .stButton>button { background-color: #ff4b4b; color: white; border-radius: 8px; width: 100%; }
    .strategy-box { background-color: #163020; border-left: 5px solid #2d7d46; padding: 15px; border-radius: 5px; }
    </style>
    """, unsafe_allow_html=True)

# --- SIDEBAR: GLOBAL SETTINGS ---
with st.sidebar:
    st.title("⚙️ Day Settings")
    st.write(f"📅 **Calendar Date:** {current_date}")
    
    # CHANGE: User chooses their own start time (00:00 to 23:59 supported)
    default_start = time(9, 0) # Default to 09:00
    user_start_time = st.time_input("When does your day start?", value=default_start)
    
    st.divider()
    if st.button("🗑️ Clear All Tasks"):
        st.session_state.tasks = []
        st.rerun()

# --- MAIN HEADING (Dynamic) ---
st.title(f"📊 Your AI-Optimized {current_day}")
st.write(f"Planning for **{current_date}** starting at **{user_start_time.strftime('%H:%M')}**")

# --- SESSION STATE INITIALIZATION ---
if 'tasks' not in st.session_state:
    st.session_state.tasks = []

# --- TASK ENTRY SECTION ---
with st.expander("➕ Add Tomorrow's Tasks", expanded=True):
    col1, col2, col3 = st.columns([3, 1, 1])
    with col1:
        t_name = st.text_input("Task Name", placeholder="e.g. Finish Project Proposal")
    with col2:
        t_imp = st.slider("Importance", 1, 10, 7)
    with col3:
        t_dur = st.number_input("Effort (Hrs)", 0.5, 12.0, 1.0, step=0.5)
    
    if st.button("Add Task"):
        if t_name:
            st.session_state.tasks.append({
                "id": str(len(st.session_state.tasks)),
                "title": t_name,
                "importance": t_imp,
                "urgency": 9, # High default for active planning
                "effort_hours": t_dur
            })
            st.rerun()

# --- OPTIMIZATION & TABLE ---
if st.session_state.tasks:
    if st.button("🚀 Generate Optimized Schedule"):
        try:
            # 1. Get Priorities from Backend
            res = requests.post("http://localhost:8000/prioritize", json=st.session_state.tasks)
            prioritized_tasks = res.json()

            # 2. Build Schedule Logic
            # Base today's date + user's start time
            base_dt = datetime.combine(now.date(), user_start_time)
            current_cursor = base_dt
            
            schedule_list = []
            
            for p_task in prioritized_tasks:
                # Find the duration from original session state
                orig = next(t for t in st.session_state.tasks if t['id'] == p_task['id'])
                duration = orig['effort_hours']
                
                start_str = current_cursor.strftime("%H:%M")
                end_dt = current_cursor + timedelta(hours=duration)
                end_str = end_dt.strftime("%H:%M")
                
                schedule_list.append({
                    "Start": start_str,
                    "End": end_str,
                    "Task": p_task['title'],
                    "Category": p_task['category'],
                    "Score": p_task['priority_score']
                })
                
                # Increment cursor (plus 15 min buffer)
                current_cursor = end_dt + timedelta(minutes=15)

            # 3. Display Results
            st.subheader(f"Optimized Schedule for {current_day}")
            st.table(pd.DataFrame(schedule_list))
            
            # --- STRATEGY BOX ---
            st.markdown(f"""
            <div class="strategy-box">
                <h4 style="margin-top:0; color:#4ade80;">💡 Strategy Insights</h4>
                Since your day starts at <b>{user_start_time.strftime('%H:%M')}</b>, I have placed 
                <b>{schedule_list[0]['Task']}</b> first. This aligns with your peak focus window 
                immediately following your chosen start time.
            </div>
            """, unsafe_allow_html=True)

        except Exception as e:
            st.error(f"Error: Ensure the Prioritizer API is running on Port 8000. (Details: {e})")
else:
    st.info(f"Your task list for {current_day} is empty. Add tasks above to generate a plan.")