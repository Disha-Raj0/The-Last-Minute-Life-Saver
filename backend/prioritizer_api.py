from fastapi import FastAPI
from pydantic import BaseModel
from typing import List, Optional

app = FastAPI(title="Proact-Prioritizer API")

class Task(BaseModel):
    id: str
    title: str
    importance: int  # 1-10
    urgency: int     # 1-10 (10 being due today/tomorrow)
    effort_hours: float

class PrioritizedTask(BaseModel):
    id: str
    title: str
    priority_score: float
    category: str
    reasoning: str

@app.post("/prioritize", response_model=List[PrioritizedTask])
async def prioritize_tasks(tasks: List[Task]):
    prioritized = []
    
    for task in tasks:
        # Weighted Scoring Logic
        # Importance is weighted 70%, Urgency 30%
        score = (task.importance * 0.7) + (task.urgency * 0.3)
        
        # Categorization based on Eisenhower Matrix
        if task.importance >= 7 and task.urgency >= 7:
            category = "Do (Urgent & Important)"
            reasoning = "Critical path task with immediate impact."
        elif task.importance >= 7 and task.urgency < 7:
            category = "Decide (Schedule)"
            reasoning = "High value, but can be planned for peak energy."
        elif task.importance < 7 and task.urgency >= 7:
            category = "Delegate / Minimize"
            reasoning = "Urgent but low long-term value."
        else:
            category = "Delete / Postpone"
            reasoning = "Low value and low urgency."

        prioritized.append(PrioritizedTask(
            id=task.id,
            title=task.title,
            priority_score=round(score, 2),
            category=category,
            reasoning=reasoning
        ))

    # Sort by score descending
    prioritized.sort(key=lambda x: x.priority_score, reverse=True)
    return prioritized

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)