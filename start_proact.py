import subprocess
import time

def start_services():
    # Start Backend APIs
    apis = [
        ["uvicorn", "backend.prioritizer_api:app", "--port", "8000"],
        ["uvicorn", "backend.planner_api:app", "--port", "8001"],
        ["uvicorn", "backend.coach_api:app", "--port", "8002"],
        ["uvicorn", "backend.nudge_api:app", "--port", "8003"],
        ["uvicorn", "backend.agent_api:app", "--port", "8010"]
    ]
    
    for api in apis:
        subprocess.Popen(api)
        print(f"Started API: {api[1]}")

    time.sleep(2) # Wait for APIs to warm up

    # Start Streamlit Dashboards
    uis = [
        ["streamlit", "run", "frontend/agent_ui.py", "--server.port", "8505"],
        ["streamlit", "run", "frontend/nudge_ui.py", "--server.port", "8504"]
    ]
    
    for ui in uis:
        subprocess.Popen(ui)
        print(f"Started UI: {ui[2]}")

if __name__ == "__main__":
    start_services()
    print("\n🚀 PROACT SUITE IS LIVE!")
    print("Master Dashboard: http://localhost:8505")
    try:
        while True: time.sleep(1)
    except KeyboardInterrupt:
        print("\nShutting down Proact...")