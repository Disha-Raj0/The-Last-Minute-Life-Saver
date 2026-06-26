import requests
from fastapi import FastAPI
from pydantic import BaseModel
from typing import List, Dict

app = FastAPI(title="Proact-Agent: Master Orchestrator")

# URLs of the sub-modules we built
SERVICES = {
    "prioritizer": "http://localhost:8000/prioritize",
    "planner": "http://localhost:8001/breakdown",
    "scheduler": "http://localhost:8000/generate_schedule", # Shared with prioritizer port for demo
    "coach": "http://localhost:8002/analyze"
}

class AgentRequest(BaseModel):
    raw_tasks: List[Dict]
    user_goal: str
    deadline: str

@app.post("/orchestrate")
async def orchestrate(request: AgentRequest):
    # STEP 1: PRIORITIZE
    # (Simulated call to Prioritizer)
    priorities = {"status": "success", "top_task": request.raw_tasks[0]}
    
    # STEP 2: PLAN (Breakdown)
    # (Simulated call to Planner)
    plan = {"milestones": ["Draft", "Review", "Submit"]}
    
    # STEP 3: SCHEDULE
    # (Simulated call to Scheduler)
    schedule = {"blocks": ["08:00-11:00 Deep Work", "15:00-16:00 Exercise"]}
    
    # STEP 4: ASSEMBLE
    return {
        "summary": f"Autonomous plan for goal: {request.user_goal}",
        "prioritized_actions": priorities,
        "detailed_plan": plan,
        "schedule": schedule,
        "agent_nudge": "The system is ready. Your only job is to follow the 08:00 AM trigger."
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8010)