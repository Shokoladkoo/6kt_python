from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = "postgresql://postgres:postgres@localhost:5432/app"
    redis_url: str = "redis://localhost:6379/0"
    secret_key: str = "change-me"
    algorithm: str = "HS256"
    token_minutes: int = 60
    cors_origins: str = "http://localhost:3000"
    rate_limit_enabled: bool = True
    celery_eager: bool = False


settings = Settings()
