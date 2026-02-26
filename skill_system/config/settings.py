"""
Settings - Konfigurasi aplikasi menggunakan Pydantic Settings
"""
from __future__ import annotations

from functools import lru_cache
from typing import Optional

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Konfigurasi aplikasi dari environment variables atau .env file"""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    # App Config
    app_name: str = Field(default="SkillSystem", description="Nama aplikasi")
    app_version: str = Field(default="0.1.0", description="Versi aplikasi")
    debug: bool = Field(default=False, description="Mode debug")

    # Qdrant Config
    qdrant_host: str = Field(default="localhost", description="Host Qdrant")
    qdrant_port: int = Field(default=6333, description="Port Qdrant")
    qdrant_collection_name: str = Field(default="skills", description="Nama collection Qdrant")
    qdrant_use_memory: bool = Field(
        default=False,
        description="Gunakan Qdrant in-memory (untuk testing)"
    )

    # Embedding Config
    embedding_model: str = Field(
        default="all-MiniLM-L6-v2",
        description="Model Sentence Transformers untuk embedding"
    )
    embedding_dimension: int = Field(
        default=384,
        description="Dimensi vector embedding"
    )

    # API Config
    api_host: str = Field(default="0.0.0.0", description="Host API")
    api_port: int = Field(default=8000, description="Port API")

    # Search Config
    search_default_limit: int = Field(default=10, description="Jumlah default hasil search")
    search_score_threshold: float = Field(
        default=0.5,
        description="Threshold minimum cosine similarity"
    )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Dapatkan settings (cached singleton)"""
    return Settings()
