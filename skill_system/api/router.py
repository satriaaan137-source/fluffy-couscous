"""
API Router - FastAPI endpoints untuk skill search dan eksekusi
"""
from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field

logger = logging.getLogger(__name__)

router = APIRouter()


# ─── Request/Response Models ────────────────────────────────────────────────


class SkillSearchRequest(BaseModel):
    """Request untuk semantic search skill"""
    query: str = Field(..., min_length=1, description="Query pencarian natural language")
    limit: int = Field(default=10, ge=1, le=50, description="Jumlah hasil maksimal")
    score_threshold: float = Field(default=0.4, ge=0.0, le=1.0, description="Minimum similarity score")
    category_filter: Optional[str] = Field(default=None, description="Filter kategori skill")
    tags_filter: Optional[List[str]] = Field(default=None, description="Filter berdasarkan tags")
    active_only: bool = Field(default=True, description="Hanya skill aktif")


class SkillExecuteRequest(BaseModel):
    """Request untuk eksekusi skill"""
    skill_name: str = Field(..., description="Nama skill yang akan dieksekusi (snake_case)")
    parameters: Dict[str, Any] = Field(default_factory=dict, description="Parameter untuk skill")


class SmartExecuteRequest(BaseModel):
    """Request untuk smart execute - cari dan eksekusi skill berdasarkan query"""
    query: str = Field(..., min_length=1, description="Query natural language")
    parameters: Dict[str, Any] = Field(default_factory=dict, description="Parameter untuk skill yang dipilih")
    score_threshold: float = Field(default=0.6, ge=0.0, le=1.0, description="Minimum score untuk auto-select")


class IndexSkillsRequest(BaseModel):
    """Request untuk re-index semua skills"""
    force_reindex: bool = Field(default=False, description="Force re-index meskipun sudah ada")


# ─── Dependency Injection ────────────────────────────────────────────────────


def get_app_state():
    """Dependency untuk mendapatkan app state (akan di-inject dari main app)"""
    from skill_system.app import get_search_engine, get_registry
    return {
        "search": get_search_engine(),
        "registry": get_registry(),
    }


# ─── Routes ─────────────────────────────────────────────────────────────────


@router.get("/health", tags=["System"])
async def health_check():
    """Cek status kesehatan sistem"""
    try:
        state = get_app_state()
        search_engine = state["search"]
        registry = state["registry"]

        return {
            "status": "healthy",
            "search_engine_ready": search_engine.is_ready(),
            "registered_skills": registry.count(),
            "vector_store_count": search_engine.vector_store.count(),
        }
    except Exception as e:
        return {"status": "degraded", "error": str(e)}


@router.post("/skills/search", tags=["Search"])
async def search_skills(request: SkillSearchRequest):
    """
    Semantic search untuk menemukan skill yang relevan.
    
    Menggunakan Sentence Transformers untuk encode query
    dan Qdrant untuk vector similarity search.
    """
    try:
        from skill_system.search import SearchQuery

        state = get_app_state()
        search_engine = state["search"]

        query = SearchQuery(
            query=request.query,
            limit=request.limit,
            score_threshold=request.score_threshold,
            category_filter=request.category_filter,
            tags_filter=request.tags_filter,
            active_only=request.active_only,
        )

        response = await search_engine.search(query)

        return {
            "success": True,
            "query": response.query,
            "results": [r.model_dump() for r in response.results],
            "total_found": response.total_found,
            "search_time_ms": response.search_time_ms,
            "model_used": response.model_used,
        }

    except Exception as e:
        logger.error(f"Error saat search: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/skills/execute", tags=["Execution"])
async def execute_skill(request: SkillExecuteRequest):
    """
    Eksekusi skill berdasarkan nama.
    
    Eksekusi langsung skill yang sudah terdaftar di registry.
    """
    try:
        state = get_app_state()
        registry = state["registry"]

        skill = registry.get(request.skill_name)
        if not skill:
            raise HTTPException(
                status_code=404,
                detail=f"Skill '{request.skill_name}' tidak ditemukan"
            )

        if not skill.metadata.is_active:
            raise HTTPException(
                status_code=400,
                detail=f"Skill '{request.skill_name}' sedang tidak aktif"
            )

        result = await skill.execute(request.parameters)

        return {
            "success": result.success,
            "skill_name": result.skill_name,
            "message": result.message,
            "data": result.data,
            "error": result.error,
            "execution_time_ms": result.execution_time_ms,
            "executed_at": result.executed_at.isoformat(),
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error saat eksekusi skill: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/skills/smart-execute", tags=["Execution"])
async def smart_execute(request: SmartExecuteRequest):
    """
    Smart Execute - Cari skill terbaik berdasarkan query lalu eksekusi.
    
    Flow:
    1. Encode query menjadi vector
    2. Cari skill paling relevan di Qdrant
    3. Jika score >= threshold, eksekusi skill tersebut
    4. Return hasil eksekusi + info skill yang dipilih
    """
    try:
        state = get_app_state()
        search_engine = state["search"]
        registry = state["registry"]

        # 1. Cari skill terbaik
        best_match = await search_engine.find_best_match(
            query_text=request.query,
            score_threshold=request.score_threshold,
        )

        if not best_match:
            return {
                "success": False,
                "message": f"Tidak ada skill yang cocok untuk query: '{request.query}' (threshold: {request.score_threshold})",
                "skill_found": None,
                "execution_result": None,
            }

        # 2. Ambil skill dari registry
        skill = registry.get(best_match.skill_name)
        if not skill:
            return {
                "success": False,
                "message": f"Skill '{best_match.skill_name}' ditemukan di vector store tapi tidak ada di registry",
                "skill_found": best_match.model_dump(),
                "execution_result": None,
            }

        # 3. Eksekusi skill
        result = await skill.execute(request.parameters)

        return {
            "success": result.success,
            "message": result.message,
            "skill_found": {
                "name": best_match.skill_name,
                "display_name": best_match.display_name,
                "score": best_match.score,
                "category": best_match.category,
            },
            "execution_result": {
                "data": result.data,
                "error": result.error,
                "execution_time_ms": result.execution_time_ms,
            },
        }

    except Exception as e:
        logger.error(f"Error saat smart execute: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/skills", tags=["Skills"])
async def list_skills(
    category: Optional[str] = Query(default=None, description="Filter berdasarkan kategori"),
    active_only: bool = Query(default=True, description="Hanya tampilkan skill aktif"),
):
    """Daftar semua skill yang terdaftar"""
    try:
        state = get_app_state()
        registry = state["registry"]

        if category:
            from skill_system.core.base_skill import SkillCategory
            try:
                cat_enum = SkillCategory(category)
                skills = registry.get_by_category(cat_enum)
            except ValueError:
                raise HTTPException(
                    status_code=400,
                    detail=f"Kategori '{category}' tidak valid. Pilihan: {[c.value for c in SkillCategory]}"
                )
        else:
            skills = registry.get_all(active_only=active_only)

        return {
            "success": True,
            "total": len(skills),
            "skills": [
                {
                    "id": s.metadata.id,
                    "name": s.metadata.name,
                    "display_name": s.metadata.display_name,
                    "short_description": s.metadata.short_description,
                    "category": s.metadata.category,
                    "version": s.metadata.version,
                    "tags": s.metadata.tags,
                    "is_active": s.metadata.is_active,
                    "requires_confirmation": s.metadata.requires_confirmation,
                }
                for s in skills
            ],
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/skills/{skill_name}", tags=["Skills"])
async def get_skill_detail(skill_name: str):
    """Detail lengkap sebuah skill termasuk parameter"""
    try:
        state = get_app_state()
        registry = state["registry"]

        skill = registry.get(skill_name)
        if not skill:
            raise HTTPException(
                status_code=404,
                detail=f"Skill '{skill_name}' tidak ditemukan"
            )

        meta = skill.metadata
        return {
            "success": True,
            "skill": {
                "id": meta.id,
                "name": meta.name,
                "display_name": meta.display_name,
                "description": meta.description,
                "short_description": meta.short_description,
                "category": meta.category,
                "version": meta.version,
                "tags": meta.tags,
                "keywords": meta.keywords,
                "parameters": [p.model_dump() for p in meta.parameters],
                "examples": meta.examples,
                "author": meta.author,
                "is_active": meta.is_active,
                "requires_confirmation": meta.requires_confirmation,
                "created_at": meta.created_at.isoformat(),
                "updated_at": meta.updated_at.isoformat(),
            },
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/skills/index", tags=["System"])
async def index_skills(request: IndexSkillsRequest):
    """
    Index semua skill ke vector store.
    
    Encode semua skill metadata menjadi embeddings
    dan simpan ke Qdrant untuk semantic search.
    """
    try:
        state = get_app_state()
        search_engine = state["search"]
        registry = state["registry"]

        skills = registry.get_all(active_only=False)

        if not skills:
            return {"success": False, "message": "Tidak ada skill yang terdaftar"}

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

        indexed_count = search_engine.index_skills_batch(skills_data)

        return {
            "success": True,
            "message": f"Berhasil index {indexed_count}/{len(skills)} skills",
            "total_skills": len(skills),
            "indexed_count": indexed_count,
            "total_in_vector_store": search_engine.vector_store.count(),
        }

    except Exception as e:
        logger.error(f"Error saat indexing skills: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/search/similarity", tags=["Search"])
async def compute_similarity(
    text1: str = Query(..., description="Teks pertama"),
    text2: str = Query(..., description="Teks kedua"),
):
    """
    Hitung cosine similarity antara dua teks.
    Berguna untuk debugging dan understanding semantic search.
    """
    try:
        state = get_app_state()
        search_engine = state["search"]

        score = search_engine.compute_similarity(text1, text2)

        return {
            "text1": text1,
            "text2": text2,
            "similarity_score": score,
            "interpretation": (
                "Sangat mirip" if score > 0.8 else
                "Mirip" if score > 0.6 else
                "Agak mirip" if score > 0.4 else
                "Kurang mirip" if score > 0.2 else
                "Tidak mirip"
            ),
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
