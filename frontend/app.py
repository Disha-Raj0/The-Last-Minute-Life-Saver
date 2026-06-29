import streamlit as st
import pandas as pd
from datetime import datetime, timedelta, time

# --- PAGE CONFIG ---
st.set_page_config(page_title="Proact Productivity", page_icon="📈", layout="wide")

# --- CUSTOM THEME & CSS ---
st.markdown("""
    <style>
    .main { background-color: #0e1117; color: white; }
    .stTabs [data-baseweb="tab-list"] { gap: 24px; }
    .stTabs [data-baseweb="tab"] { height: 50px; background-color: #161b22; border-radius: 5px; color: white; }
    .stTabs [aria-selected="true"] { background-color: #ff4b4b !important; }
    .task-card { background-color: #1c2128; padding: 15px; border-radius: 10px; border-left: 5px solid #ff4b4b; margin-bottom: 10px; }
    .done-task { opacity: 0.5; text-decoration: line-through; }
    .habit-row { display: flex; justify-content: space-between; align-items: center; background: #161b22; padding: 10px; border-radius: 5px; margin-bottom: 5px; }
    </style>
    """, unsafe_allow_html=True)

# --- INITIALIZE SESSION STATE ---
if 'tasks' not in st.session_state:
    st.session_state.tasks = []
if 'habits' not in st.session_state:
    st.session_state.habits = [{"name": "Morning Meditation", "streak": 5}, {"name": "Deep Work (2h)", "streak": 12}]

# --- DYNAMIC DATE ---
now = datetime.now()
display_date = now.strftime("%A, %B %d, %Y")

# --- SIDEBAR: SETTINGS & HABITS ---
with st.sidebar:
    st.title("⚙️ Proact Control")
    st.write(f"📅 **{display_date}**")
    
    st.divider()
    st.subheader("Daily Settings")
    start_time = st.time_input("Daily Start Time", value=time(8, 0))
    
    st.divider()
    st.subheader("🔥 Habit Streaks")
    
    # Manage Habits
    with st.expander("Edit Habits"):
        new_habit = st.text_input("New Habit Name")
        if st.button("Add Habit") and new_habit:
            st.session_state.habits.append({"name": new_habit, "streak": 0})
            st.rerun()
        
    for idx, habit in enumerate(st.session_state.habits):
        col_h1, col_h2 = st.columns([3, 1])
        col_h1.write(f"{habit['name']} (🔥 {habit['streak']})")
        if col_h2.button("🗑️", key=f"del_{idx}"):
            st.session_state.habits.pop(idx)
            st.rerun()

# --- MAIN INTERFACE ---
st.title("📈 Proact AI Productivity")
tab1, tab2, tab3 = st.tabs(["🎯 Task Master", "📅 Smart Schedule", "🧠 AI Coach"])

# --- TAB 1: TASK MASTER ---
with tab1:
    st.header("Intelligent Task Entry")
    
    # Task Entry Form
    with st.container():
        c1, c2, c3 = st.columns([3, 1, 1])
        t_name = c1.text_input("What is the task name?", placeholder="e.g., Financial Audit")
        t_duration_val = c2.number_input("Duration", min_value=5, value=30, step=5)
        t_unit = c3.selectbox("Unit", ["mins", "hours"])
        
        if st.button("Add Task to List"):
            if t_name:
                # Convert duration to minutes
                total_mins = t_duration_val * 60 if t_unit == "hours" else t_duration_val
                st.session_state.tasks.append({
                    "id": len(st.session_state.tasks),
                    "name": t_name,
                    "duration": total_mins,
                    "done": False
                })
                st.rerun()

    st.divider()
    
    # Current Task List
    st.subheader("Current Task List")
    if not st.session_state.tasks:
        st.info("No tasks added yet. Start by entering a task above.")
    else:
        # Sort so completed tasks go to bottom
        sorted_tasks = sorted(st.session_state.tasks, key=lambda x: x['done'])
        
        for idx, task in enumerate(st.session_state.tasks):
            # Checkbox logic
            status_class = "done-task" if task['done'] else ""
            with st.container():
                col_t1, col_t2, col_t3 = st.columns([4, 1, 1])
                col_t1.markdown(f"<div class='task-card {status_class}'><b>{task['name']}</b> ({task['duration']} mins)</div>", unsafe_allow_html=True)
                
                # Mark as Done toggle
                if col_t2.button("Mark Done" if not task['done'] else "Undo", key=f"check_{task['id']}"):
                    task['done'] = not task['done']
                    st.rerun()
                
                # Delete task
                if col_t3.button("Delete", key=f"delete_{task['id']}"):
                    st.session_state.tasks.pop(idx)
                    st.rerun()

# --- TAB 2: SMART SCHEDULE ---
with tab2:
    st.header("Daily Timeline")
    st.caption(f"Schedule starting at {start_time.strftime('%H:%M')}")
    
    active_tasks = [t for t in st.session_state.tasks if not t['done']]
    
    if not active_tasks:
        st.warning("Please add active tasks in Task Master to generate a schedule.")
    else:
        if st.button("🪄 Generate Optimized Schedule"):
            # Schedule Logic
            current_cursor = datetime.combine(now.date(), start_time)
            schedule_list = []
            
            for task in active_tasks:
                start_str = current_cursor.strftime("%H:%M")
                current_cursor += timedelta(minutes=task['duration'])
                end_str = current_cursor.strftime("%H:%M")
                
                schedule_list.append({
                    "Time Block": f"{start_str} - {end_str}",
                    "Task": task['name'],
                    "Duration": f"{task['duration']} mins"
                })
                # Auto-add 15 min buffer
                current_cursor += timedelta(minutes=15)
                
            st.table(pd.DataFrame(schedule_list))
            st.success("Schedule generated with 15-minute buffers between tasks.")

# --- TAB 3: AI COACH ---
with tab3:
    st.header("AI Personalized Insights")
    
    active_tasks = [t for t in st.session_state.tasks if not t['done']]
    completed_tasks = [t for t in st.session_state.tasks if t['done']]
    
    if not st.session_state.tasks:
        st.write("I need more data! Add some tasks to get coaching insights.")
    else:
        # Logic for Insights
        total_mins = sum(t['duration'] for t in active_tasks)
        deep_work_tasks = [t for t in active_tasks if t['duration'] >= 90]
        
        col_c1, col_c2 = st.columns(2)
        
        with col_c1:
            st.metric("Total Active Load", f"{total_mins} mins")
            st.metric("Completed Tasks", len(completed_tasks))
            
        with col_c2:
            st.metric("Deep Work Blocks", len(deep_work_tasks))
            progress = (len(completed_tasks) / len(st.session_state.tasks)) * 100
            st.write(f"**Day Progress:** {progress:.0f}%")
            st.progress(progress / 100)
            
        st.divider()
        st.subheader("Coach Recommendations")
        
        if total_mins > 480: # 8 hours
            st.error("⚠️ Overload Warning: Your current schedule exceeds 8 hours of active work. Consider moving some tasks to tomorrow to prevent burnout.")
        elif total_mins < 120 and not completed_tasks:
            st.info("💡 Light Load: You have extra capacity today. Is there a goal milestone you can work on?")
            
        if not deep_work_tasks and active_tasks:
            st.warning("⚡ Productivity Tip: None of your current tasks are 'Deep Work' (90+ mins). If you are working on something complex, consider combining sub-tasks into a larger focus block.")
            
        if completed_tasks:
            st.success(f"🎉 Momentum: You've finished {len(completed_tasks)} tasks already! Use this energy to tackle your hardest remaining task now.")