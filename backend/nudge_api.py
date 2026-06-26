from fastapi import FastAPI
from pydantic import BaseModel
from datetime import datetime, timedelta
import random

app = FastAPI(title="Proact-Nudge Engine")

class TaskStatus(BaseModel):
    title: str
    deadline: str  # YYYY-MM-DD HH:MM
    progress_percent: int
    importance: int

NUDGE_TEMPLATES = [
    "I see you're stalled on '{task}'. Can you give me just 5 minutes of focus?",
    "The deadline for '{task}' is breathing down our neck. Let's do one micro-step.",
    "Don't aim for perfection on '{task}' right now. Just aim for 'done'.",
    "You're drifting! Let's get back to '{task}'. What's the very next sentence you need to write?"
]

MICRO_ACTIONS = [
    "Open the document and read the last paragraph.",
    "Draft just the bullet points for the next section.",
    "Clear your desk of everything except the one thing you need for this task.",
    "Set a timer for 10 minutes and sprint."
]

@app.post("/check_risks")
async def check_risks(tasks: list[TaskStatus]):
    now = datetime.now()
    nudges = []

    for task in tasks:
        deadline_dt = datetime.strptime(task.deadline, "%Y-%m-%d %H:%M")
        time_left = deadline_dt - now
        
        # Risk Condition: Less than 18 hours left and progress < 50%
        if time_left < timedelta(hours=18) and task.progress_percent < 50:
            nudges.append({
                "task": task.title,
                "severity": "CRITICAL" if time_left < timedelta(hours=6) else "WARNING",
                "message": random.choice(NUDGE_TEMPLATES).format(task=task.title),
                "micro_action": random.choice(MICRO_ACTIONS)
            })

    return {"active_nudges": nudges, "timestamp": now.isoformat()}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8003)