from fastapi import APIRouter
from app.api.v1.endpoints import auth, users, subjects, questions, reports, admin

api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(users.router)
api_router.include_router(subjects.router)
api_router.include_router(questions.router)
api_router.include_router(reports.router)
api_router.include_router(admin.router)