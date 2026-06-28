from fastapi import FastAPI
from pydantic import BaseModel
from typing import List, Optional
import random

app = FastAPI()

class Task(BaseModel):
    id: str
    title: str
    importance: int
    effort_hours: float
    is_autonomous: bool = False

class SubTask(BaseModel):
    title: str
    duration: float

class PrioritizedTask(BaseModel):
    id: str
    title: str
    priority_score: float
    energy_window: str
    sub_tasks: List[SubTask] = []

@app.post("/prioritize", response_model=List[PrioritizedTask])
async def prioritize(tasks: List[Task]):
    results = []
    for t in tasks:
        # Energy Heuristic: High Importance tasks go to "High Energy" windows
        energy_window = "High (Morning)" if t.importance >= 8 else "Medium (Afternoon)" if t.importance >= 5 else "Low (Evening)"
        
        # Autonomous Logic: Break down tasks > 2 hours
        sub_tasks = []
        if t.is_autonomous and t.effort_hours > 2:
            sub_tasks = [
                SubTask(title=f"Research & Setup: {t.title}", duration=0.5),
                SubTask(title=f"Core Execution: {t.title}", duration=t.effort_hours - 1.0),
                SubTask(title=f"Review & Polish: {t.title}", duration=0.5)
            ]
        
        results.append({
            "id": t.id,
            "title": t.title,
            "priority_score": t.importance * 1.2,
            "energy_window": energy_window,
            "sub_tasks": sub_tasks
        })
    
    results.sort(key=lambda x: x['priority_score'], reverse=True)
    return results

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)