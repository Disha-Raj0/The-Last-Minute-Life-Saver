import streamlit as st
import requests
import pandas as pd
from datetime import datetime, timedelta, time
import streamlit.components.v1 as components

# --- PAGE CONFIG ---
st.set_page_config(page_title="Proact AI OS", page_icon="🧠", layout="wide")

# --- DYNAMIC CALENDAR ---
now = datetime.now()
day_str = now.strftime("%A, %B %d, %Y")

# --- CSS STYLING ---
st.markdown("""
    <style>
    .main { background-color: #0e1117; color: white; }
    .stTabs [data-baseweb="tab-list"] { gap: 10px; }
    .stTabs [data-baseweb="tab"] { height: 50px; background-color: #161b22; border-radius: 5px; color: white; }
    .stTabs [aria-selected="true"] { background-color: #ff4b4b !important; }
    .habit-card { background-color: #1c2128; padding: 15px; border-radius: 10px; border-left: 5px solid #ff4b4b; margin-bottom: 10px; }
    </style>
    """, unsafe_allow_html=True)

# --- SESSION STATE ---
if 'tasks' not in st.session_state: st.session_state.tasks = []
if 'habits' not in st.session_state: st.session_state.habits = [{"name": "Exercise", "streak": 5, "target": 7}, {"name": "Read", "streak": 12, "target": 30}]
if 'goals' not in st.session_state: st.session_state.goals = [{"name": "Build AI App", "progress": 65}]
if 'auto_mode' not in st.session_state: st.session_state.auto_mode = False

# --- VOICE ASSISTANCE COMPONENT (JavaScript Bridge) ---
def voice_button():
    components.html("""
        <button id="mic" style="background:#ff4b4b; border:none; border-radius:50%; width:50px; height:50px; cursor:pointer;">🎙️</button>
        <p id="output" style="color:white; font-family:sans-serif; font-size:12px;"></p>
        <script>
            const btn = document.getElementById('mic');
            const recognition = new (window.SpeechRecognition || window.webkitSpeechRecognition)();
            recognition.onresult = (event) => {
                const text = event.results[0][0].transcript;
                document.getElementById('output').innerText = "Heard: " + text;
                window.parent.postMessage({type: 'voice_input', data: text}, '*');
            };
            btn.onclick = () => recognition.start();
        </script>
    """, height=100)

# --- SIDEBAR ---
with st.sidebar:
    st.title("🧠 AI Control")
    st.session_state.auto_mode = st.toggle("Autonomous Mode", value=st.session_state.auto_mode)
    if st.session_state.auto_mode:
        st.info("AI is dynamically adjusting your schedule based on energy patterns.")
    
    st.divider()
    user_start = st.time_input("Daily Start Time", value=time(8, 0))
    st.divider()
    voice_button()
    st.caption("Try: 'Add task Dance for 1 hour'")

# --- MAIN NAVIGATION ---
tab1, tab2, tab3 = st.tabs(["🚀 Daily Plan", "📈 Habits & Goals", "⚙️ AI Settings"])

# --- TAB 1: DAILY PLAN ---
with tab1:
    st.header(f"Your AI-Optimized {now.strftime('%A')}")
    st.subheader(day_str)

    # Task Entry
    with st.expander("➕ New Task", expanded=not st.session_state.tasks):
        c1, c2, c3 = st.columns([3, 1, 1])
        name = c1.text_input("Task Name")
        imp = c2.slider("Importance", 1, 10, 7)
        dur = c3.number_input("Hours", 0.5, 8.0, 1.0)
        if st.button("Add to List"):
            st.session_state.tasks.append({"id": str(len(st.session_state.tasks)), "title": name, "importance": imp, "effort_hours": dur})
            st.rerun()

    if st.session_state.tasks:
        if st.button("🚀 Generate AI Schedule"):
            try:
                # Call Backend
                backend_tasks = [{"id": t['id'], "title": t['title'], "importance": t['importance'], "effort_hours": t['effort_hours'], "is_autonomous": st.session_state.auto_mode} for t in st.session_state.tasks]
                res = requests.post("http://localhost:8000/prioritize", json=backend_tasks).json()

                # Build Time Blocks
                curr = datetime.combine(now.date(), user_start)
                final_sched = []

                for item in res:
                    # If AI broke it down, handle subtasks
                    if item['sub_tasks']:
                        for sub in item['sub_tasks']:
                            start = curr.strftime("%H:%M")
                            curr += timedelta(hours=sub['duration'])
                            final_sched.append({"Time": f"{start} - {curr.strftime('%H:%M')}", "Task": f"➔ {sub['title']}", "Energy": item['energy_window']})
                    else:
                        start = curr.strftime("%H:%M")
                        duration = next(t['effort_hours'] for t in st.session_state.tasks if t['id'] == item['id'])
                        curr += timedelta(hours=duration)
                        final_sched.append({"Time": f"{start} - {curr.strftime('%H:%M')}", "Task": item['title'], "Energy": item['energy_window']})
                    
                    curr += timedelta(minutes=15) # Buffer

                st.table(pd.DataFrame(final_sched))
                if st.session_state.auto_mode:
                    st.success("🤖 Autonomous Mode: Large tasks have been decomposed for better flow.")
            except:
                st.error("Backend offline. Run prioritizer_api.py on port 8000.")

# --- TAB 2: HABITS & GOALS ---
with tab2:
    col_a, col_b = st.columns(2)
    with col_a:
        st.subheader("Daily Habits")
        for h in st.session_state.habits:
            with st.container():
                st.markdown(f"""<div class='habit-card'><b>{h['name']}</b><br>🔥 {h['streak']} Day Streak</div>""", unsafe_allow_html=True)
                st.progress(h['streak'] / h['target'])
    
    with col_b:
        st.subheader("Long-term Goals")
        for g in st.session_state.goals:
            st.write(f"**{g['name']}**")
            st.progress(g['progress'] / 100)
            st.caption(f"{g['progress']}% complete")

# --- TAB 3: SETTINGS ---
with tab3:
    st.subheader("AI Personalization")
    st.radio("Energy Peak", ["Morning Person", "Night Owl", "Biphasic"])
    st.checkbox("Auto-Adjust schedule if tasks are missed")
    st.button("Export Schedule to Calendar")