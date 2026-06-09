from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import (
    get_password_hash,
    verify_password,
    create_access_token,
    create_password_reset_token,
    verify_password_reset_token,
)
from app.models.user import User
from app.schemas.auth import UserRegister, ForgotPasswordRequest, ResetPasswordRequest
from app.services.email_service import EmailService


class AuthService:
    def __init__(self, db: Session):
        self.db = db

    def get_user_by_email(self, email: str) -> User | None:
        return self.db.scalar(select(User).where(User.email == email))

    def get_user_by_id(self, user_id: int) -> User | None:
        return self.db.get(User, user_id)

    def register(self, payload: UserRegister) -> User:
        if self.get_user_by_email(payload.email):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail='E-mail já cadastrado.',
            )

        user = User(
            name=payload.name,
            email=payload.email,
            password_hash=get_password_hash(payload.password),
            is_verified=True,
        )

        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)

        return user

    def authenticate(self, email: str, password: str) -> str:
        user = self.get_user_by_email(email)

        if not user or not verify_password(password, user.password_hash):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail='Credenciais inválidas.',
            )

        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail='Usuário inativo.',
            )

        return create_access_token(str(user.id))

    def forgot_password(self, payload: ForgotPasswordRequest) -> dict:
        user = self.get_user_by_email(payload.email)

        response = {
            'message': 'Se o e-mail estiver cadastrado, enviaremos um link de recuperação de senha.'
        }

        if not user:
            return response

        token = create_password_reset_token(user.email)
        reset_link = f'{settings.frontend_url}/reset-password?token={token}'

        EmailService.send_password_reset_email(user.email, reset_link)

        return response

    def reset_password(self, payload: ResetPasswordRequest) -> dict:
        email = verify_password_reset_token(payload.token)

        user = self.get_user_by_email(email)

        if not user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail='Token inválido ou usuário não encontrado.',
            )

        user.password_hash = get_password_hash(payload.new_password)

        self.db.commit()

        return {
            'message': 'Senha alterada com sucesso. Você já pode fazer login.'
        }