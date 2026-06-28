from fastapi import FastAPI
from pydantic import BaseModel
from typing import List

app = FastAPI(title="Proact-Prioritizer-Engine")

class Task(BaseModel):
    id: str
    title: str
    importance: int
    urgency: int
    effort_hours: float

class PrioritizedTask(BaseModel):
    id: str
    title: str
    priority_score: float
    category: str

@app.post("/prioritize", response_model=List[PrioritizedTask])
async def prioritize(tasks: List[Task]):
    results = []
    for t in tasks:
        # Scoring: Importance (70%) + Urgency (30%)
        score = (t.importance * 0.7) + (t.urgency * 0.3)
        
        # Categorization logic
        if t.importance >= 8:
            cat = "Critical (Deep Work)"
        elif t.importance >= 5:
            cat = "Decide (Schedule)"
        else:
            cat = "Shallow (Batching)"
            
        results.append({
            "id": t.id,
            "title": t.title,
            "priority_score": round(score, 2),
            "category": cat
        })
    
    # Sort by score highest to lowest
    results.sort(key=lambda x: x['priority_score'], reverse=True)
    return results

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)