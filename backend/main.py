from fastapi import FastAPI
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime, timedelta

app = FastAPI(title="Proact-Scheduler Engine")

class Task(BaseModel):
    title: str
    duration_minutes: int
    is_deep_work: bool

class ScheduleRequest(BaseModel):
    tasks: List[Task]
    work_start_time: str = "08:00"
    energy_profile: str = "morning_person" # or "night_owl"

@app.post("/generate_schedule")
async def generate_schedule(request: ScheduleRequest):
    current_time = datetime.strptime(request.work_start_time, "%H:%M")
    schedule = []
    
    # Sort tasks: Deep work first for morning people
    sorted_tasks = sorted(request.tasks, key=lambda x: x.is_deep_work, reverse=(request.energy_profile == "morning_person"))

    for task in sorted_tasks:
        start_str = current_time.strftime("%H:%M")
        
        # Assign energy level label
        hour = current_time.hour
        energy = "high" if (8 <= hour <= 12) else "medium" if (13 <= hour <= 16) else "low"
        
        end_time = current_time + timedelta(minutes=task.duration_minutes)
        
        schedule.append({
            "time_start": start_str,
            "time_end": end_time.strftime("%H:%M"),
            "task": task.title,
            "duration_minutes": task.duration_minutes,
            "energy_level": energy
        })
        
        # Add a 15-min buffer/break after every task
        current_time = end_time + timedelta(minutes=15)

    return {
        "schedule": schedule,
        "total_focus_time": sum(t.duration_minutes for t in request.tasks if t.is_deep_work),
        "breaks": ["15 min between all tasks"],
        "conflicts_resolved": ["Sequential scheduling applied"],
        "alternative_options": ["Shift deep work to evening if morning is blocked"]
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)