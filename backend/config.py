from pathlib import Path

from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    app_name: str = "AI OS"
    debug: bool = True

    database_url: str = "postgresql+asyncpg://aios:aios@localhost:5432/aios"
    database_url_sync: str = "postgresql+psycopg2://aios:aios@localhost:5432/aios"

    redis_url: str = "redis://localhost:6379/0"

    secret_key: str = "change-me-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60

    groq_api_key: str = ""
    groq_model: str = "llama-3.3-70b-versatile"
    openrouter_api_key: str = ""
    openrouter_model: str = "openai/gpt-4o"
    openai_api_key: str = ""
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    vector_db_type: str = "chroma"
    chroma_persist_dir: str = "./chroma_db"

    google_client_id: str = ""
    google_client_secret: str = ""
    google_redirect_uri: str = "http://localhost:8000/api/v1/integrations/google/callback"
    github_token: str = ""

    slack_bot_token: str = ""
    slack_signing_secret: str = ""

    linkedin_client_id: str = ""
    linkedin_client_secret: str = ""
    linkedin_redirect_uri: str = "http://localhost:8000/api/v1/integrations/linkedin/callback"

    class Config:
        env_file = str(Path(__file__).parent / ".env")


@lru_cache
def get_settings() -> Settings:
    return Settings()
