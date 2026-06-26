from fastapi import FastAPI
from pydantic import BaseModel
from typing import List

app = FastAPI(title="Proact-Reviewer Engine")

class DailyReport(BaseModel):
    planned_ids: List[str]
    completed_ids: List[str]
    current_streak: int

@app.post("/generate_review")
async def generate_review(report: DailyReport):
    planned_count = len(report.planned_ids)
    completed_count = len(report.completed_ids)
    
    # Calculate Completion Rate
    rate = (completed_count / planned_count) * 100 if planned_count > 0 else 0
    
    # Analyze Wins vs. Risks
    win = "You mastered your schedule!" if rate >= 80 else "You focused on the wrong things."
    
    # Streak Logic
    new_streak = report.current_streak + 1 if rate >= 70 else 0
    
    # Suggestions for Tomorrow
    adjustment = "Tomorrow: Focus on the ONE thing you missed today first thing in the morning."
    
    return {
        "score": round(rate, 2),
        "streak": new_streak,
        "celebration": "🏆 Gold Star Day!" if rate == 100 else "💪 Solid Effort.",
        "feedback": win,
        "tomorrow_adjustment": adjustment
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8004)