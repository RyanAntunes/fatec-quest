from pydantic import BaseModel, Field
from app.schemas.common import ORMModel


class QuestionGenerateRequest(BaseModel):
    subject_id: int
    theme_id: int | None = None
    difficulty: str = Field(pattern='^(easy|medium|hard)$')


class QuestionResponse(ORMModel):
    id: int
    subject_id: int
    theme_id: int | None = None
    difficulty: str
    statement: str
    alternatives: dict
    explanation: str


class AttemptCreate(BaseModel):
    question_id: int
    selected_answer: str = Field(pattern='^[A-Ea-e]$')
    response_time_seconds: int | None = Field(default=None, ge=0)


class AttemptResponse(ORMModel):
    id: int
    question_id: int
    selected_answer: str
    is_correct: bool
    generated_feedback: str | None = None
