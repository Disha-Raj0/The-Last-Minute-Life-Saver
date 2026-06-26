import streamlit as st
import requests
import pandas as pd

st.set_page_config(page_title="Proact Planner", page_icon="🏗️")

st.title("🏗️ Proact-Planner: Goal Deconstructor")

with st.form("goal_form"):
    goal_name = st.text_input("What is your big goal?", placeholder="e.g. Launch a new product")
    deadline = st.date_input("When is the final deadline?")
    submit = st.form_submit_button("Break It Down")

if submit:
    payload = {"goal_name": goal_name, "deadline": str(deadline)}
    res = requests.post("http://localhost:8001/breakdown", json=payload)
    
    if res.status_code == 200:
        data = res.json()
        
        st.header(f"Project: {data['goal']}")
        
        st.subheader("🚀 Next 3 Immediate Actions")
        for action in data['next_actions']:
            st.info(action)
            
        st.subheader("📋 Task Breakdown & Critical Path")
        df = pd.DataFrame(data['tasks'])
        st.table(df)
        
        st.subheader("🎯 Milestones")
        for m in data['milestones']:
            st.write(f"🚩 **{m['deadline']}**: {m['description']}")
    else:
        st.error("Planner API is offline.")