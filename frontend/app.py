import streamlit as st
import pandas as pd
from datetime import datetime, timedelta, time
import streamlit.components.v1 as components
import re

# --- 1. PAGE CONFIG & THEME ---
st.set_page_config(page_title="Power-Play AI OS", page_icon="🚀", layout="wide")

# Modern Dark UI Styling
st.markdown("""
    <style>
    .main { background-color: #0e1117; color: white; }
    .stTabs [data-baseweb="tab-list"] { gap: 10px; }
    .stTabs [data-baseweb="tab"] { height: 50px; background-color: #161b22; border-radius: 8px; color: white; border: none; }
    .stTabs [aria-selected="true"] { background-color: #ff4b4b !important; }
    .card { background-color: #1c2128; padding: 20px; border-radius: 12px; border: 1px solid #30363d; margin-bottom: 10px; }
    .streak-font { color: #ff4b4b; font-weight: bold; font-size: 18px; }
    footer {visibility: hidden;}
    </style>
    """, unsafe_allow_html=True)

# --- 2. SESSION STATE MANAGEMENT ---
if 'tasks' not in st.session_state: st.session_state.tasks = []
if 'habits' not in st.session_state: st.session_state.habits = []
if 'goals' not in st.session_state: st.session_state.goals = []
if 'auto_mode' not in st.session_state: st.session_state.auto_mode = False
if 'voice_text' not in st.session_state: st.session_state.voice_text = ""

# --- 3. CORE AI LOGIC (Integrated Backend) ---
def run_ai_engine(tasks, auto_mode):
    results = []
    for t in tasks:
        # Energy Mapping
        energy = "High (Morning)" if t['importance'] >= 8 else "Medium (Afternoon)" if t['importance'] >= 5 else "Low (Evening)"
        
        # Autonomous Decomposition
        sub_tasks = []
        if auto_mode and t['duration'] > 2:
            sub_tasks = [
                {"title": f"Setup: {t['title']}", "dur": 0.5},
                {"title": f"Deep Work: {t['title']}", "dur": t['duration'] - 1.0},
                {"title": f"Cleanup: {t['title']}", "dur": 0.5}
            ]
        
        results.append({
            "id": t['id'],
            "title": t['title'],
            "score": t['importance'] * 1.5,
            "window": energy,
            "subs": sub_tasks,
            "duration": t['duration']
        })
    return sorted(results, key=lambda x: x['score'], reverse=True)

# --- 4. VOICE COMMAND PARSER ---
def parse_voice_command(text):
    text = text.lower()
    # Pattern: "Add task [name] for [number] hour"
    task_match = re.search(r"add task (.+) for (\d+) hour", text)
    if task_match:
        name, dur = task_match.groups()
        st.session_state.tasks.append({"id": str(len(st.session_state.tasks)), "title": name.strip(), "importance": 7, "duration": float(dur)})
        return f"Added task: {name}"

    # Pattern: "Add habit [name]"
    habit_match = re.search(r"add habit (.+)", text)
    if habit_match:
        name = habit_match.group(1)
        st.session_state.habits.append({"name": name.strip(), "streak": 0, "done": False})
        return f"Added habit: {name}"
    
    return "Command not recognized. Try: 'Add task [name] for [n] hour'"

# --- 5. DYNAMIC CALENDAR & SIDEBAR ---
now = datetime.now()
day_name = now.strftime("%A")
date_full = now.strftime("%B %d, %Y")

with st.sidebar:
    st.title("🛡️ Power-Play AI")
    st.session_state.auto_mode = st.toggle("Autonomous AI Mode", value=st.session_state.auto_mode)
    user_start_time = st.time_input("Daily Start Time", value=time(8, 0))
    
    st.divider()
    st.subheader("🎙️ Voice Assistant")
    
    # Replacement for st.components.v1.html using iframe approach for voice
    # This JS bridge sends the transcript back to Streamlit via a hidden button click simulation
    voice_component = """
    <div style="text-align:center;">
        <button id="mic_btn" style="background:#ff4b4b; border:none; border-radius:50%; width:60px; height:60px; cursor:pointer; font-size:24px;">🎙️</button>
        <p id="msg" style="color:#8b949e; font-family:sans-serif; font-size:12px; margin-top:10px;">Click to speak</p>
    </div>
    <script>
        const btn = document.getElementById('mic_btn');
        const recognition = new (window.SpeechRecognition || window.webkitSpeechRecognition)();
        recognition.lang = 'en-US';
        
        btn.onclick = () => { recognition.start(); document.getElementById('msg').innerText = "Listening..."; };
        
        recognition.onresult = (event) => {
            const text = event.results[0][0].transcript;
            window.parent.postMessage({type: 'streamlit:setComponentValue', value: text}, '*');
            document.getElementById('msg').innerText = "Sent: " + text;
        };
    </script>
    """
    # Using the newer st.components.v1.html but ensuring it's encapsulated correctly
    voice_data = components.html(voice_component, height=130)
    
    # Process Voice Input
    voice_input = st.text_input("Manual Command Override / Voice Result", key="voice_receiver")
    if voice_input:
        msg = parse_voice_command(voice_input)
        st.toast(msg)

# --- 6. MAIN INTERFACE ---
st.title(f"🚀 Your AI-Optimized {day_name}")
st.caption(f"📅 {date_full} | 24-Hour Scheduling Active")

tab1, tab2, tab3 = st.tabs(["📅 Execution Plan", "🔥 Habits Tracker", "🎯 Long-Term Goals"])

# --- TAB 1: SCHEDULE ---
with tab1:
    with st.expander("➕ Add Task Manually"):
        c1, c2, c3 = st.columns([3, 1, 1])
        t_name = c1.text_input("Task Name")
        t_imp = c2.slider("Importance", 1, 10, 7)
        t_dur = c3.number_input("Duration (Hrs)", 0.5, 12.0, 1.0)
        if st.button("Add Task"):
            st.session_state.tasks.append({"id": str(len(st.session_state.tasks)), "title": t_name, "importance": t_imp, "duration": t_dur})
            st.rerun()

    if st.session_state.tasks:
        if st.button("🚀 Generate AI Schedule"):
            optimized = run_ai_engine(st.session_state.tasks, st.session_state.auto_mode)
            curr = datetime.combine(now.date(), user_start_time)
            schedule_data = []

            for item in optimized:
                if item['subs']:
                    for s in item['subs']:
                        start = curr.strftime("%H:%M")
                        curr += timedelta(hours=s['dur'])
                        schedule_data.append({"Time": f"{start} - {curr.strftime('%H:%M')}", "Task": f"➔ {s['title']}", "Energy": item['window']})
                else:
                    start = curr.strftime("%H:%M")
                    curr += timedelta(hours=item['duration'])
                    schedule_data.append({"Time": f"{start} - {curr.strftime('%H:%M')}", "Task": item['title'], "Energy": item['window']})
                curr += timedelta(minutes=15) # 15 min buffer

            st.table(pd.DataFrame(schedule_data))
        
        # Delete Tasks
        with st.expander("🗑️ Manage Tasks"):
            for i, t in enumerate(st.session_state.tasks):
                if st.button(f"Delete {t['title']}", key=f"del_{i}"):
                    st.session_state.tasks.pop(i)
                    st.rerun()

# --- TAB 2: HABITS ---
with tab2:
    st.header("Daily Habits")
    h_col1, h_col2 = st.columns([2, 1])
    with h_col1:
        new_h = st.text_input("Add Habit (e.g., Meditate)")
    if st.button("Add Habit") and new_h:
        st.session_state.habits.append({"name": new_h, "streak": 0, "done": False})
        st.rerun()

    for idx, h in enumerate(st.session_state.habits):
        with st.container():
            st.markdown(f"""<div class='card'><b>{h['name']}</b> | Streak: <span class='streak-font'>{h['streak']} days</span></div>""", unsafe_allow_html=True)
            c1, c2, c3 = st.columns([1,1,1])
            if c1.button("✅ Done", key=f"done_{idx}"):
                st.session_state.habits[idx]['streak'] += 1
                st.session_state.habits[idx]['done'] = True
                st.toast("Habit Logged!")
            if c2.button("✏️ Edit", key=f"edit_{idx}"):
                st.session_state.habits[idx]['name'] = st.text_input("New Name", value=h['name'])
            if c3.button("🗑️ Delete", key=f"h_del_{idx}"):
                st.session_state.habits.pop(idx)
                st.rerun()

# --- TAB 3: GOALS ---
with tab3:
    st.header("Long-Term Goals")
    g_name = st.text_input("Goal Name")
    g_date = st.date_input("Target Date")
    if st.button("Add Goal"):
        st.session_state.goals.append({"name": g_name, "date": str(g_date), "progress": 0})
        st.rerun()

    for idx, g in enumerate(st.session_state.goals):
        with st.container():
            st.markdown(f"""<div class='card'><b>{g['name']}</b><br>Target: {g['date']}</div>""", unsafe_allow_html=True)
            prog = st.slider("Progress", 0, 100, g['progress'], key=f"g_prog_{idx}")
            st.session_state.goals[idx]['progress'] = prog
            if st.button("Delete Goal", key=f"g_del_{idx}"):
                st.session_state.goals.pop(idx)
                st.rerun()