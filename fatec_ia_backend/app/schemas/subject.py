from pydantic import BaseModel, Field
from app.schemas.common import ORMModel


class SubjectCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    description: str | None = Field(default=None, max_length=255)


class SubjectResponse(ORMModel):
    id: int
    name: str
    description: str | None = None


class ThemeCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    subject_id: int


class ThemeResponse(ORMModel):
    id: int
    name: str
    subject_id: int
