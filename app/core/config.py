"""
╔══════════════════════════════════════════════════════════════╗
║           AI COMPLIANCE CHECKER - CONFIGURATION              ║
║    Centralized settings from environment variables           ║
╚══════════════════════════════════════════════════════════════╝
"""

from pydantic_settings import BaseSettings
from typing import List
import os


class Settings(BaseSettings):
    """Application configuration loaded from environment variables."""

    # --- App ---
    APP_NAME: str = "AI Compliance Checker"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True

    # --- OpenAI ---
    OPENAI_API_KEY: str = ""

    # --- Database ---
    DATABASE_URL: str = "postgresql://postgres:password@localhost:5432/compliance_db"

    # --- Elasticsearch ---
    ELASTICSEARCH_URL: str = "http://localhost:9200"

    # --- Security ---
    SECRET_KEY: str = "your-secret-key"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    # --- CORS ---
    ALLOWED_ORIGINS: str = "http://localhost:3000,http://localhost:8000"

    @property
    def cors_origins(self) -> List[str]:
        return [origin.strip() for origin in self.ALLOWED_ORIGINS.split(",")]

    # --- Rules ---
    RULES_FILE_PATH: str = os.path.join(
        os.path.dirname(os.path.dirname(__file__)), "rules", "compliance_rules.json"
    )

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


# Global settings instance
settings = Settings()