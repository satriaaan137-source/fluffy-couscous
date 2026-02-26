"""
App - Inisialisasi dan konfigurasi FastAPI application
"""
from __future__ import annotations

import logging
from contextlib import asynccontextmanager
from typing import Optional

from fastapi import FastAPI

from skill_system.config import get_settings
from skill_system.core import SkillRegistry
from skill_system.search import SemanticSearch, VectorStore
from skill_system.skills import AntiGravitySkill, OpenClawSkill

logger = logging.getLogger(__name__)

# ─── Global State ────────────────────────────────────────────────────────────

_registry: Optional[SkillRegistry] = None
_search_engine: Optional[SemanticSearch] = None
_vector_store: Optional[VectorStore] = None


def get_registry() -> SkillRegistry:
    """Get global skill registry"""
    if _registry is None:
        raise RuntimeError("Registry belum diinisialisasi")
    return _registry


def get_search_engine() -> SemanticSearch:
    """Get global semantic search engine"""
    if _search_engine is None:
        raise RuntimeError("Search engine belum diinisialisasi")
    return _search_engine


# ─── Startup / Shutdown ──────────────────────────────────────────────────────


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifecycle manager - startup dan shutdown"""
    # ── STARTUP ──
    logger.info("🚀 Memulai Skill System...")
    
    settings = get_settings()
    
    global _registry, _search_engine, _vector_store

    # 1. Inisialisasi Vector Store
    _vector_store = VectorStore(
        host=settings.qdrant_host,
        port=settings.qdrant_port,
        collection_name=settings.qdrant_collection_name,
        vector_size=settings.embedding_dimension,
    )
    
    if settings.qdrant_use_memory:
        logger.info("🗄️  Menggunakan Qdrant in-memory")
        _vector_store.connect_in_memory()
    else:
        try:
            logger.info(f"🗄️  Menghubungkan ke Qdrant di {settings.qdrant_host}:{settings.qdrant_port}")
            _vector_store.connect()
        except ConnectionError as e:
            logger.warning(f"⚠️  Tidak bisa terhubung ke Qdrant ({e}), beralih ke in-memory mode")
            _vector_store.connect_in_memory()

    # 2. Inisialisasi Semantic Search Engine
    _search_engine = SemanticSearch(
        vector_store=_vector_store,
        model_name=settings.embedding_model,
    )
    logger.info(f"🧠 Memuat model embedding: {settings.embedding_model}")
    _search_engine.initialize()

    # 3. Daftarkan Skills ke Registry
    _registry = SkillRegistry()
    _registry.register_all([
        AntiGravitySkill(),
        OpenClawSkill(),
    ])
    logger.info(f"📋 {_registry.count()} skills terdaftar: {_registry.list_names()}")

    # 4. Index semua skills ke Vector Store
    skills = _registry.get_all()
    skills_data = []
    for skill in skills:
        meta = skill.metadata
        skills_data.append({
            "id": meta.id,
            "name": meta.name,
            "searchable_text": meta.get_searchable_text(),
            "payload": {
                "name": meta.name,
                "display_name": meta.display_name,
                "description": meta.description,
                "short_description": meta.short_description,
                "category": meta.category.value,
                "version": meta.version,
                "tags": meta.tags,
                "keywords": meta.keywords,
                "is_active": meta.is_active,
                "requires_confirmation": meta.requires_confirmation,
            },
        })
    
    indexed = _search_engine.index_skills_batch(skills_data)
    logger.info(f"🔍 {indexed} skills berhasil di-index ke vector store")
    logger.info("✅ Skill System siap digunakan!")

    yield  # ← Aplikasi berjalan di sini

    # ── SHUTDOWN ──
    logger.info("🛑 Mematikan Skill System...")
    _registry = None
    _search_engine = None
    _vector_store = None


# ─── FastAPI App ─────────────────────────────────────────────────────────────


def create_app() -> FastAPI:
    """Factory function untuk membuat FastAPI app"""
    settings = get_settings()
    
    app = FastAPI(
        title="Skill System API",
        description=(
            "AI Agent Skill System dengan Vector Search dan Semantic Search. "
            "Gunakan natural language query untuk menemukan dan mengeksekusi skills."
        ),
        version=settings.app_version,
        lifespan=lifespan,
        docs_url="/docs",
        redoc_url="/redoc",
    )

    # Register router
    from skill_system.api import router
    app.include_router(router, prefix="/api/v1")

    @app.get("/", tags=["Root"])
    async def root():
        return {
            "name": settings.app_name,
            "version": settings.app_version,
            "docs": "/docs",
            "api": "/api/v1",
            "health": "/api/v1/health",
        }

    return app
