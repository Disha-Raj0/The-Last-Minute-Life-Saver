import streamlit as st
import requests
import pandas as pd
from datetime import datetime

# Page Configuration
st.set_page_config(page_title="Proact AI Productivity Suite", page_icon="🚀", layout="wide")

# Custom CSS for a professional look
st.markdown("""
    <style>
    .main { background-color: #0e1117; }
    .stTabs [data-baseweb="tab-list"] { gap: 24px; }
    .stTabs [data-baseweb="tab"] { height: 50px; white-space: pre-wrap; background-color: #161b22; border-radius: 5px; color: white; }
    .stTabs [aria-selected="true"] { background-color: #238636; border-bottom: 2px solid white; }
    </style>
    """, unsafe_allow_html=True)

# --- 1. SESSION STATE (Ensures data doesn't disappear) ---
if 'tasks' not in st.session_state:
    st.session_state.tasks = []
if 'habits' not in st.session_state:
    st.session_state.habits = {"Exercise": 0, "Deep Work": 0, "Learning": 0}

# --- 2. SIDEBAR (Voice & Goals) ---
with st.sidebar:
    st.title("🎙️ Proact Voice")
    if st.button("Tap to Speak"):
        st.info("Listening for commands...") # Integration point for Voice
    
    st.divider()
    st.header("🔥 Habit Streaks")
    for habit, streak in st.session_state.habits.items():
        st.write(f"{habit}: {'🔥' * streak if streak > 0 else '❄️ (0 days)'}")
    
    if st.button("Log Exercise"): st.session_state.habits["Exercise"] += 1; st.rerun()

# --- 3. MAIN INTERFACE ---
st.title("🚀 Proact: Your AI Productivity Companion")
st.write(f"Today is {datetime.now().strftime('%A, %B %d, %Y')}")

# Create Tabs for the Example Features
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "🎯 Prioritization", 
    "📅 Smart Schedule", 
    "🧠 AI Coach", 
    "🏗️ Goal Planner",
    "🏁 Daily Review"
])

# --- TAB 1: INTELLIGENT PRIORITIZATION ---
with tab1:
    st.subheader("Intelligent Task Prioritization")
    with st.form("add_task_form"):
        col1, col2, col3 = st.columns([3, 1, 1])
        t_name = col1.text_input("What needs to be done?")
        t_imp = col2.select_slider("Importance", options=range(1, 11), value=5)
        t_urg = col3.select_slider("Urgency", options=range(1, 11), value=5)
        if st.form_submit_button("Add Task"):
            st.session_state.tasks.append({"id": str(len(st.session_state.tasks)), "title": t_name, "importance": t_imp, "urgency": t_urg})
            st.rerun()

    if st.session_state.tasks:
        st.write("### Current Task List")
        st.table(pd.DataFrame(st.session_state.tasks))
        if st.button("🤖 Run AI Prioritization Engine"):
            # This calls your backend/prioritizer_api.py
            try:
                res = requests.post("http://localhost:8000/prioritize", json=st.session_state.tasks)
                st.write("### AI Recommended Priorities")
                st.json(res.json())
            except:
                st.error("Error: Ensure prioritizer_api.py is running on port 8000.")

# --- TAB 2: SCHEDULING & CALENDAR ---
with tab2:
    st.subheader("AI-Powered Scheduling Assistance")
    st.info("📅 Calendar Integration: Connected to Google Calendar")
    if st.button("Generate Optimized Time Blocks"):
        st.success("Analysis Complete: 3 Deep Work blocks identified for tomorrow.")
        schedule = [
            {"Time": "08:00 - 10:00", "Activity": "Deep Work: Project Proposal", "Energy": "High"},
            {"Time": "11:00 - 12:00", "Activity": "Email Batching", "Energy": "Low"},
            {"Time": "14:00 - 15:30", "Activity": "Exercise & Reset", "Energy": "Medium"}
        ]
        st.table(pd.DataFrame(schedule))

# --- TAB 3: ANALYST & COACH ---
with tab3:
    st.subheader("Personalized Productivity Recommendations")
    col1, col2 = st.columns(2)
    col1.metric("Efficiency Score", "84%", "+5%")
    col2.metric("Burnout Risk", "Low", "Stable")
    st.markdown("""
    **💡 AI Coach Insights:**
    - You are most productive between **9:00 AM and 11:30 AM**.
    - Your focus drops after 2 hours of coding; try a **15-minute walk** at 3:00 PM.
    - You've missed your Exercise goal 2 days in a row. Let's do a 10-minute session today.
    """)

# --- TAB 4: AUTONOMOUS PLANNING ---
with tab4:
    st.subheader("Autonomous Task Planning & Execution")
    goal = st.text_input("Enter a complex goal:", "Launch my Portfolio Website")
    if st.button("Break Down Goal into Milestones"):
        st.write("### 🏗️ Project Blueprint")
        st.write("- [ ] **Phase 1:** Selection of tech stack and wireframing.")
        st.write("- [ ] **Phase 2:** Content writing and asset collection.")
        st.write("- [ ] **Phase 3:** Deployment to Vercel/Netlify.")

# --- TAB 5: DAILY REVIEW ---
with tab5:
    st.subheader("End-of-Day Review")
    st.write("How did today go?")
    st.text_area("Notes/Wins")
    if st.button("Complete Day & Update Streaks"):
        st.balloons()
        st.success("Day logged! See you tomorrow.")  