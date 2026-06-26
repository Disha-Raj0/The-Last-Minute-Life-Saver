from fastapi import FastAPI
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

app = FastAPI(title="Proact-Coach Analyst")

class TaskLog(BaseModel):
    task_title: str
    completed: bool
    deadline_met: bool
    completion_time: str # HH:MM
    energy_rating: int # 1-5

class PerformanceReport(BaseModel):
    completion_rate: float
    reliability_score: float
    burnout_risk: str
    insights: List[str]
    coach_feedback: str

@app.post("/analyze", response_model=PerformanceReport)
async def analyze_performance(history: List[TaskLog]):
    if not history:
        return PerformanceReport(
            completion_rate=0, reliability_score=0, burnout_risk="Unknown",
            insights=["No data yet. Start tracking!"], coach_feedback="Let's get to work."
        )

    total = len(history)
    completed = sum(1 for log in history if log.completed)
    on_time = sum(1 for log in history if log.deadline_met)
    
    # Logic to detect late night work (after 10 PM)
    late_work_count = 0
    for log in history:
        hour = int(log.completion_time.split(":")[0])
        if hour >= 22 or hour <= 4:
            late_work_count += 1

    completion_rate = (completed / total) * 100
    reliability = (on_time / total) * 100
    
    # Determine Burnout Risk
    risk = "Low"
    if late_work_count > 2: risk = "High"
    elif late_work_count > 0: risk = "Medium"

    insights = []
    if completion_rate > 80: insights.append("High output detected.")
    if late_work_count > 0: insights.append(f"Detected {late_work_count} late-night sessions. Watch sleep hygiene.")
    if reliability < 70: insights.append("Deadlines are slipping. Re-evaluate effort estimates.")

    feedback = "You're a powerhouse, but you're redlining. Slow down to speed up." if risk == "High" else "Solid consistency. Keep the momentum."

    return PerformanceReport(
        completion_rate=round(completion_rate, 2),
        reliability_score=round(reliability, 2),
        burnout_risk=risk,
        insights=insights,
        coach_feedback=feedback
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8002)