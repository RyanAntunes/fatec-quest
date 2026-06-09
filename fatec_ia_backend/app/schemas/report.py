from pydantic import BaseModel


class PerformanceReport(BaseModel):
    total_attempts: int
    total_correct: int

    accuracy_percentage: float
    by_subject: list[dict]
    recent_feedback: list[dict]

    accuracy: float
    subjects_studied: int
    study_recommendations: int
    summary: str
    weakest_subject: str
    strongest_subject: str
    last_activity: str
    simulations: int
    best_streak: int
    avg_time: str