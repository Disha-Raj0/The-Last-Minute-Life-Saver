from fastapi import FastAPI
from pydantic import BaseModel
from typing import List
from datetime import datetime, timedelta

app = FastAPI(title="Proact-Planner API")

class GoalRequest(BaseModel):
    goal_name: str
    deadline: str # YYYY-MM-DD

@app.post("/breakdown")
async def breakdown_goal(request: GoalRequest):
    # Logic to simulate breaking a goal into tasks with dependencies
    # In a production Proact setup, this would call an LLM (like GPT-4) 
    # to generate the specific steps.
    
    deadline_dt = datetime.strptime(request.deadline, "%Y-%m-%d")
    
    tasks = [
        {
            "id": "T1",
            "title": "Define Scope & Requirements",
            "deadline": (deadline_dt - timedelta(days=2)).strftime("%Y-%m-%d"),
            "dependencies": [],
            "effort_hours": 3
        },
        {
            "id": "T2",
            "title": "Draft Core Content",
            "deadline": (deadline_dt - timedelta(days=1)).strftime("%Y-%m-%d"),
            "dependencies": ["T1"],
            "effort_hours": 6
        },
        {
            "id": "T3",
            "title": "Review & Formatting",
            "deadline": request.deadline,
            "dependencies": ["T2"],
            "effort_hours": 2
        }
    ]
    
    return {
        "goal": request.goal_name,
        "milestones": [
            {"week": 1, "description": "Foundation Built", "deadline": tasks[0]["deadline"]},
            {"week": 1, "description": "Final Delivery", "deadline": request.deadline}
        ],
        "tasks": tasks,
        "next_actions": [tasks[0]["title"], "Set up project folder"]
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)