from sqlalchemy import String, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.base import Base


class Subject(Base):
    __tablename__ = 'subjects'

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    description: Mapped[str | None] = mapped_column(String(255), nullable=True)

    themes = relationship('Theme', back_populates='subject', cascade='all, delete-orphan')
    questions = relationship('Question', back_populates='subject')


class Theme(Base):
    __tablename__ = 'themes'

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    subject_id: Mapped[int] = mapped_column(ForeignKey('subjects.id'), nullable=False)

    subject = relationship('Subject', back_populates='themes')
    questions = relationship('Question', back_populates='theme')