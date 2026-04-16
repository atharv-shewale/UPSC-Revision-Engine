from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import field_validator
from typing import Optional
import logging

logger = logging.getLogger(__name__)

class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", 
        env_file_encoding="utf-8", 
        extra="ignore"
    )

    # App Settings
    APP_ENV: str = "development"
    APP_DEBUG: bool = True
    APP_HOST: str = "0.0.0.0"
    APP_PORT: int = 8000
    FRONTEND_URL: str = "http://localhost:3000"

    # PostgreSQL
    POSTGRES_USER: str = "upsc_user"
    POSTGRES_PASSWORD: str = "upsc_secret_2024"
    POSTGRES_DB: str = "upsc_revision_db"
    POSTGRES_HOST: str = "postgres"
    POSTGRES_PORT: int = 5432
    DATABASE_URL: str = "postgresql+asyncpg://upsc_user:upsc_secret_2024@postgres:5432/upsc_revision_db"

    # Redis
    REDIS_URL: str = "redis://redis:6379/0"

    # Qdrant Vector DB
    QDRANT_HOST: str = "qdrant"
    QDRANT_PORT: int = 6333
    QDRANT_API_KEY: Optional[str] = None

    # Neo4j Knowledge Graph
    NEO4J_URI: str = "bolt://neo4j:7687"
    NEO4J_USER: str = "neo4j"
    NEO4J_PASSWORD: str = "upsc_neo4j_2024"

    # Ollama API
    OLLAMA_BASE_URL: str = "http://host.docker.internal:11434"
    LLM_MODEL: str = "llama3"

    # Embedding Model
    EMBEDDING_MODEL: str = "BAAI/bge-base-en-v1.5"
    EMBEDDING_DIMENSION: int = 768

    # JWT Auth
    JWT_SECRET_KEY: str = ""  # MUST be set via environment variable
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRATION_MINUTES: int = 1440

    # Celery
    CELERY_BROKER_URL: str = "redis://redis:6379/0"
    CELERY_RESULT_BACKEND: str = "redis://redis:6379/1"

    @field_validator('JWT_SECRET_KEY', mode='after')
    def validate_jwt_secret(cls, v):
        """Ensure JWT_SECRET_KEY is not empty or default."""
        if not v or len(v) < 32:
            raise ValueError(
                "JWT_SECRET_KEY must be set via environment variable and be at least 32 characters long. "
                "This is a security requirement. Set it in your .env file or environment."
            )
        if "your-super" in v or "change-in-production" in v:
            raise ValueError(
                "JWT_SECRET_KEY cannot use default/placeholder value. "
                "Generate a secure key and set it via environment variable."
            )
        return v
    
    @field_validator('APP_DEBUG', mode='after')
    def validate_debug_mode(cls, v):
        """Warn if debug mode is enabled in production."""
        import os
        if v and os.getenv('APP_ENV', 'development') == 'production':
            logger.warning("WARNING: Debug mode is enabled in production. This is a security risk.")
        return v

settings = Settings()
