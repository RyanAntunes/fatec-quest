from functools import lru_cache
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file='.env',
        env_file_encoding='utf-8',
        extra='ignore'
    )

    app_name: str = 'FATEC IA Backend'
    app_env: str = 'development'
    app_debug: bool = True
    api_v1_prefix: str = '/api/v1'

    secret_key: str = Field(..., alias='SECRET_KEY')
    access_token_expire_minutes: int = Field(default=60, alias='ACCESS_TOKEN_EXPIRE_MINUTES')
    database_url: str = Field(..., alias='DATABASE_URL')

    openai_api_key: str | None = Field(default=None, alias='OPENAI_API_KEY')
    openai_model: str = Field(default='gpt-5.4-mini', alias='OPENAI_MODEL')
    openai_review_model: str = Field(default='gpt-5.5', alias='OPENAI_REVIEW_MODEL')
    question_max_generation_attempts: int = Field(default=3, alias='QUESTION_MAX_GENERATION_ATTEMPTS')
    question_min_review_score: int = Field(default=8, alias='QUESTION_MIN_REVIEW_SCORE')

    frontend_url: str = Field(
        default='http://localhost:5173',
        alias='FRONTEND_URL'
    )

    smtp_host: str | None = Field(default=None, alias='SMTP_HOST')
    smtp_port: int = Field(default=587, alias='SMTP_PORT')
    smtp_user: str | None = Field(default=None, alias='SMTP_USER')
    smtp_password: str | None = Field(default=None, alias='SMTP_PASSWORD')
    smtp_from_email: str | None = Field(default=None, alias='SMTP_FROM_EMAIL')
    smtp_from_name: str = Field(default='FATEC Quest', alias='SMTP_FROM_NAME')

    cors_origins: str = Field(
        default='http://localhost:5173,http://localhost:3000',
        alias='CORS_ORIGINS'
    )

    @property
    def cors_origins_list(self) -> list[str]:
        return [
            origin.strip()
            for origin in self.cors_origins.split(',')
            if origin.strip()
        ]


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()