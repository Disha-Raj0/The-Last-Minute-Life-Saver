import streamlit as st
import requests
import pandas as pd
from datetime import datetime, timedelta, time
import streamlit.components.v1 as components
import json

# --- CONFIG & CALENDAR ---
st.set_page_config(page_title="Power-Play AI OS", page_icon="🚀", layout="wide")
now = datetime.now()
day_name = now.strftime("%A")
date_full = now.strftime("%B %d, %Y")

# --- CUSTOM THEME ---
st.markdown("""
    <style>
    .main { background-color: #0e1117; color: white; }
    .stTabs [data-baseweb="tab-list"] { gap: 10px; }
    .stTabs [data-baseweb="tab"] { height: 50px; background-color: #161b22; border-radius: 8px; color: white; }
    .stTabs [aria-selected="true"] { background-color: #ff4b4b !important; }
    .card { background-color: #1c2128; padding: 20px; border-radius: 12px; border: 1px solid #30363d; margin-bottom: 10px; }
    .streak-font { color: #ff4b4b; font-weight: bold; font-size: 20px; }
    </style>
    """, unsafe_allow_html=True)

# --- INITIALIZE STATE ---
if 'tasks' not in st.session_state: st.session_state.tasks = []
if 'habits' not in st.session_state: st.session_state.habits = []
if 'goals' not in st.session_state: st.session_state.goals = []
if 'auto_mode' not in st.session_state: st.session_state.auto_mode = False

# --- VOICE BRIDGE COMPONENT ---
def voice_assistant():
    components.html("""
        <div style="background:#1c2128; padding:10px; border-radius:10px; text-align:center;">
            <button id="mic" style="background:#ff4b4b; border:none; border-radius:50%; width:60px; height:60px; cursor:pointer; font-size:24px;">🎙️</button>
            <p id="status" style="color:#8b949e; font-family:sans-serif; font-size:12px; margin-top:10px;">Click to command</p>
        </div>
        <script>
            const btn = document.getElementById('mic');
            const status = document.getElementById('status');
            const recognition = new (window.SpeechRecognition || window.webkitSpeechRecognition)();
            
            recognition.onstart = () => { status.innerText = "Listening..."; btn.style.boxShadow = "0 0 15px #ff4b4b"; };
            recognition.onend = () => { status.innerText = "Click to command"; btn.style.boxShadow = "none"; };
            
            recognition.onresult = (event) => {
                const text = event.results[0][0].transcript.toLowerCase();
                window.parent.postMessage({type: 'voice_command', data: text}, '*');
            };
            btn.onclick = () => recognition.start();
        </script>
    """, height=120)

# --- SIDEBAR & SETTINGS ---
with st.sidebar:
    st.title("🛡️ Command Center")
    st.session_state.auto_mode = st.toggle("Autonomous AI Mode", value=st.session_state.auto_mode)
    user_start = st.time_input("Daily Start Time", value=time(8, 0))
    st.divider()
    st.subheader("Voice Assistant")
    voice_assistant()
    st.caption("Try: 'Add task coding for 2 hours' or 'Add habit meditate'")

# --- MASTER NAVIGATION ---
tab1, tab2, tab3 = st.tabs(["📅 Execution Plan", "🔥 Habits Tracker", "🎯 Long-Term Goals"])

# --- TAB 1: SCHEDULE ---
with tab1:
    st.header(f"Your AI-Optimized {day_name}")
    st.caption(date_full)

    with st.expander("➕ Manual Task Entry"):
        c1, c2, c3 = st.columns([3, 1, 1])
        name = c1.text_input("Task Name")
        imp = c2.slider("Importance", 1, 10, 7)
        dur = c3.number_input("Effort (Hrs)", 0.5, 12.0, 1.0)
        if st.button("Add Task"):
            st.session_state.tasks.append({"id": str(len(st.session_state.tasks)), "title": name, "importance": imp, "effort_hours": dur})
            st.rerun()

    if st.session_state.tasks:
        if st.button("🚀 Optimize My 24-Hour Schedule"):
            try:
                res = requests.post("http://localhost:8000/prioritize", json=[{**t, "is_autonomous": st.session_state.auto_mode} for t in st.session_state.tasks]).json()
                curr = datetime.combine(now.date(), user_start)
                final_sched = []
                for item in res:
                    if item['sub_tasks']:
                        for sub in item['sub_tasks']:
                            start = curr.strftime("%H:%M")
                            curr += timedelta(hours=sub['duration'])
                            final_sched.append({"Time": f"{start} - {curr.strftime('%H:%M')}", "Task": f"➔ {sub['title']}", "Window": item['energy_window']})
                    else:
                        start = curr.strftime("%H:%M")
                        duration = next(t['effort_hours'] for t in st.session_state.tasks if t['id'] == item['id'])
                        curr += timedelta(hours=duration)
                        final_sched.append({"Time": f"{start} - {curr.strftime('%H:%M')}", "Task": item['title'], "Window": item['energy_window']})
                    curr += timedelta(minutes=15)
                st.table(pd.DataFrame(final_sched))
            except: st.error("Prioritizer API Offline (Port 8000)")

# --- TAB 2: HABITS (CRUD) ---
with tab2:
    st.header("🔥 Daily Habit Streaks")
    
    with st.expander("➕ Define New Habit"):
        hc1, hc2 = st.columns(2)
        h_name = hc1.text_input("Habit Name (e.g. Reading)")
        h_target = hc2.number_input("Target Days", 1, 365, 30)
        if st.button("Create Habit"):
            st.session_state.habits.append({"name": h_name, "streak": 0, "target": h_target, "done": False})
            st.rerun()

    for idx, h in enumerate(st.session_state.habits):
        with st.container():
            st.markdown(f"""<div class='card'><b>{h['name']}</b> | Goal: {h['target']} Days</div>""", unsafe_allow_html=True)
            col1, col2, col3 = st.columns([2, 1, 1])
            col1.progress(min(h['streak'] / h['target'], 1.0))
            col2.markdown(f"<span class='streak-font'>{h['streak']} Days</span>", unsafe_allow_html=True)
            if col3.button("Mark Done", key=f"done_{idx}"):
                st.session_state.habits[idx]['streak'] += 1
                st.balloons()
            if col3.button("🗑️", key=f"del_h_{idx}"):
                st.session_state.habits.pop(idx)
                st.rerun()

# --- TAB 3: GOALS (CRUD) ---
with tab3:
    st.header("🎯 Long-Term Ambitions")
    with st.expander("➕ Add New Goal"):
        g_name = st.text_input("Goal Description")
        g_deadline = st.date_input("Target Completion Date")
        if st.button("Set Goal"):
            st.session_state.goals.append({"name": g_name, "deadline": str(g_deadline), "progress": 0})
            st.rerun()

    for idx, g in enumerate(st.session_state.goals):
        with st.container():
            st.markdown(f"<div class='card'><b>{g['name']}</b><br><small>Deadline: {g['deadline']}</small></div>", unsafe_allow_html=True)
            new_prog = st.slider("Progress %", 0, 100, g['progress'], key=f"prog_{idx}")
            st.session_state.goals[idx]['progress'] = new_prog
            if st.button("Delete Goal", key=f"del_g_{idx}"):
                st.session_state.goals.pop(idx)
                st.rerun()