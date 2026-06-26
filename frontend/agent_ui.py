import streamlit as st
import requests

st.set_page_config(page_title="Proact Agent", layout="wide")

st.title("🤖 Proact-Agent: Master Command")

if 'goal' not in st.session_state:
    st.session_state.goal = "Finish Project Proposal"

st.sidebar.header("Agent Context")
goal = st.sidebar.text_input("Core Goal", value=st.session_state.goal)
deadline = st.sidebar.date_input("Hard Deadline")

if st.button("🚀 Run Autonomous Planning"):
    with st.spinner("Agent is reasoning, prioritizing, and scheduling..."):
        # Payload for the Master Agent
        payload = {
            "user_goal": goal,
            "deadline": str(deadline),
            "raw_tasks": [
                {"title": "Proposal Writing", "importance": 10},
                {"title": "Q2 Review", "importance": 7}
            ]
        }
        
        # Real-world: This would hit the orchestrator API
        # res = requests.post("http://localhost:8010/orchestrate", json=payload)
        
        st.success("Reasoning Complete. Plan Generated.")
        
        col1, col2 = st.columns(2)
        with col1:
            st.subheader("🗓️ Optimized Schedule")
            st.write("- **08:00**: Proposal Deep Work")
            st.write("- **13:00**: Q2 Financials")
            st.write("- **16:00**: Exercise")
            
        with col2:
            st.subheader("🚩 Milestones")
            st.info("1. Content Freeze (10:00 AM)")
            st.info("2. Final PDF Export (11:30 AM)")
            st.info("3. Submission (12:00 PM)")

        st.warning("**Agent Nudge:** I have detected you are over-working tonight. Close the agent and start Phase I tomorrow at 08:00.")