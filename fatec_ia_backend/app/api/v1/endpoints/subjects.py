from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.deps import get_current_admin, get_current_user
from app.db.session import get_db
from app.schemas.subject import SubjectCreate, SubjectResponse, ThemeCreate, ThemeResponse
from app.services.subject_service import SubjectService

router = APIRouter(prefix='/catalog', tags=['Catalog'])


@router.get('/subjects', response_model=list[SubjectResponse])
def list_subjects(db: Session = Depends(get_db), _=Depends(get_current_user)):
    return SubjectService(db).list_subjects()


@router.post('/subjects', response_model=SubjectResponse)
def create_subject(payload: SubjectCreate, db: Session = Depends(get_db), _=Depends(get_current_admin)):
    return SubjectService(db).create_subject(payload)


@router.get('/themes', response_model=list[ThemeResponse])
def list_themes(subject_id: int | None = Query(default=None), db: Session = Depends(get_db), _=Depends(get_current_user)):
    return SubjectService(db).list_themes(subject_id)


@router.post('/themes', response_model=ThemeResponse)
def create_theme(payload: ThemeCreate, db: Session = Depends(get_db), _=Depends(get_current_admin)):
    return SubjectService(db).create_theme(payload)
