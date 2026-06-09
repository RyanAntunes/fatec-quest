from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.question import QuestionGenerateRequest, QuestionResponse, AttemptCreate, AttemptResponse
from app.services.question_service import QuestionService

router = APIRouter(prefix='/questions', tags=['Questions'])


@router.get('/', response_model=list[QuestionResponse])
def list_questions(db: Session = Depends(get_db), _=Depends(get_current_user)):
    return QuestionService(db).list_questions()


@router.post('/generate', response_model=QuestionResponse)
def generate_question(payload: QuestionGenerateRequest, db: Session = Depends(get_db), _=Depends(get_current_user)):
    return QuestionService(db).generate_question(payload)


@router.post('/attempts', response_model=AttemptResponse)
def submit_attempt(
    payload: AttemptCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return QuestionService(db).submit_attempt(current_user, payload)
