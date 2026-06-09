from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.report import PerformanceReport
from app.services.report_service import ReportService

router = APIRouter(prefix='/reports', tags=['Reports'])


@router.get('/me', response_model=PerformanceReport)
def my_report(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return ReportService(db).get_user_report(current_user)
