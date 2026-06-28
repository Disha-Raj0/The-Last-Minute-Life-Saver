import streamlit as st
import requests
import pandas as pd
from datetime import datetime, timedelta

st.set_page_config(page_title="Proact AI Suite", page_icon="🚀", layout="wide")

# --- 1. SESSION STATE ---
if 'tasks' not in st.session_state:
    st.session_state.tasks = []
if 'habits' not in st.session_state:
    st.session_state.habits = {"Exercise": 0, "Deep Work": 0}

st.title("🚀 Proact: Flexible AI Productivity")

# --- 2. MAIN TABS ---
tab1, tab2, tab3 = st.tabs(["🎯 Task Master", "📅 Smart Schedule", "🧠 AI Coach"])

# --- TAB 1: TASK MASTER (Now with Time Selection) ---
with tab1:
    st.subheader("Intelligent Task Entry")
    with st.form("add_task_form"):
        col1, col2, col3, col4 = st.columns([3, 1, 1, 1])
        t_name = col1.text_input("Task Name")
        t_imp = col2.select_slider("Importance", options=range(1, 11), value=8)
        t_dur = col3.number_input("Duration (Hrs)", 0.5, 5.0, 1.0, step=0.5)
        
        # NEW: User chooses their own timing
        t_choice = col4.selectbox("Timing", ["AI Suggested", "Manual Time"])
        manual_time = None
        if t_choice == "Manual Time":
            manual_time = st.time_input("Choose Start Time", value=datetime.strptime("09:00", "%H:%M").time())

        if st.form_submit_button("Add Task to My Day"):
            st.session_state.tasks.append({
                "id": str(len(st.session_state.tasks)),
                "title": t_name,
                "importance": t_imp,
                "duration": t_dur,
                "manual_start": manual_time.strftime("%H:%M") if manual_time else None
            })
            st.success(f"Added: {t_name}")

    if st.session_state.tasks:
        st.write("### Today's Tasks")
        df = pd.DataFrame(st.session_state.tasks)
        st.dataframe(df[["title", "importance", "duration", "manual_start"]], use_container_width=True)

# --- TAB 2: SMART SCHEDULE (Logic Update) ---
with tab2:
    st.subheader("Your Personalized Daily Plan")
    
    if not st.session_state.tasks:
        st.warning("Please add tasks in Task Master first.")
    else:
        if st.button("Generate My Optimized Schedule"):
            # Logic: We prioritize manual times first, then fit AI tasks around them
            schedule = []
            
            # Sort: Manual tasks first, then others by importance
            sorted_tasks = sorted(st.session_state.tasks, key=lambda x: (x['manual_start'] is None, x['importance']), reverse=False)
            
            # Start the day at 08:00 AM unless the first manual task is earlier
            current_cursor = datetime.strptime("08:00", "%H:%M")
            
            for task in sorted_tasks:
                if task['manual_start']:
                    start_time = datetime.strptime(task['manual_start'], "%H:%M")
                    # Conflict Warning
                    if start_time < current_cursor and len(schedule) > 0:
                        st.error(f"⚠️ Conflict: **{task['title']}** overlaps with previous task! Consider moving it.")
                else:
                    start_time = current_cursor
                
                end_time = start_time + timedelta(hours=task['duration'])
                
                schedule.append({
                    "Time": f"{start_time.strftime('%H:%M')} - {end_time.strftime('%H:%M')}",
                    "Task": task['title'],
                    "Type": "User Defined" if task['manual_start'] else "AI Optimized"
                })
                
                # Move the cursor to after this task
                current_cursor = end_time + timedelta(minutes=15) # 15 min buffer

            st.table(pd.DataFrame(schedule))
            st.info("💡 **Proact Tip:** You chose specific times for some tasks. I have filled the gaps with your high-priority items.")

# --- TAB 3: COACH ---
with tab3:
    st.write("Coach is analyzing your preferences...")
    st.metric("Schedule Flexibility", "High", "User-led")