from sqlalchemy import select
from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from app.models.subject import Subject, Theme
from app.schemas.subject import SubjectCreate, ThemeCreate


class SubjectService:
    def __init__(self, db: Session):
        self.db = db

    def list_subjects(self) -> list[Subject]:
        return list(self.db.scalars(select(Subject).order_by(Subject.name)).all())

    def create_subject(self, payload: SubjectCreate) -> Subject:
        exists = self.db.scalar(select(Subject).where(Subject.name == payload.name))
        if exists:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail='Disciplina já cadastrada.')
        subject = Subject(name=payload.name, description=payload.description)
        self.db.add(subject)
        self.db.commit()
        self.db.refresh(subject)
        return subject

    def list_themes(self, subject_id: int | None = None) -> list[Theme]:
        stmt = select(Theme).order_by(Theme.name)
        if subject_id:
            stmt = stmt.where(Theme.subject_id == subject_id)
        return list(self.db.scalars(stmt).all())

    def create_theme(self, payload: ThemeCreate) -> Theme:
        subject = self.db.get(Subject, payload.subject_id)
        if not subject:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Disciplina não encontrada.')
        theme = Theme(name=payload.name, subject_id=payload.subject_id)
        self.db.add(theme)
        self.db.commit()
        self.db.refresh(theme)
        return theme
