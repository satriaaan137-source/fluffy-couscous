"""
Semantic Search - Engine untuk semantic search skills menggunakan Sentence Transformers + Qdrant
"""
from __future__ import annotations

import logging
import time
from typing import Any, Dict, List, Optional

import numpy as np
from pydantic import BaseModel, Field
from sentence_transformers import SentenceTransformer

from .vector_store import VectorStore

logger = logging.getLogger(__name__)


class SearchQuery(BaseModel):
    """Query untuk semantic search"""
    query: str = Field(..., description="Teks query pencarian")
    limit: int = Field(default=10, ge=1, le=50, description="Jumlah hasil maksimal")
    score_threshold: float = Field(
        default=0.4,
        ge=0.0,
        le=1.0,
        description="Skor minimum similarity (0.0-1.0)"
    )
    category_filter: Optional[str] = Field(
        default=None,
        description="Filter berdasarkan kategori skill"
    )
    tags_filter: Optional[List[str]] = Field(
        default=None,
        description="Filter berdasarkan tags"
    )
    active_only: bool = Field(default=True, description="Hanya tampilkan skill aktif")


class SearchResult(BaseModel):
    """Hasil satu skill dari pencarian"""
    skill_id: str = Field(..., description="UUID skill")
    skill_name: str = Field(..., description="Nama skill (snake_case)")
    display_name: str = Field(..., description="Nama tampilan skill")
    description: str = Field(..., description="Deskripsi skill")
    category: str = Field(..., description="Kategori skill")
    score: float = Field(..., description="Skor cosine similarity (0-1)")
    tags: List[str] = Field(default_factory=list, description="Tags skill")
    version: str = Field(default="1.0.0", description="Versi skill")
    requires_confirmation: bool = Field(default=False)

    model_config = {"arbitrary_types_allowed": True}


class SemanticSearchResponse(BaseModel):
    """Response lengkap dari semantic search"""
    query: str = Field(..., description="Query asli")
    results: List[SearchResult] = Field(default_factory=list)
    total_found: int = Field(..., description="Total hasil ditemukan")
    search_time_ms: float = Field(..., description="Waktu pencarian dalam milidetik")
    model_used: str = Field(..., description="Model embedding yang digunakan")


class SemanticSearch:
    """
    Engine semantic search untuk menemukan skill yang relevan berdasarkan
    query natural language menggunakan Sentence Transformers dan Qdrant.
    
    Flow:
    1. Encode query menjadi embedding vector dengan Sentence Transformers
    2. Cari skill paling mirip di Qdrant menggunakan cosine similarity
    3. Return hasil terurut berdasarkan relevance score
    """

    def __init__(
        self,
        vector_store: VectorStore,
        model_name: str = "all-MiniLM-L6-v2",
    ):
        self.vector_store = vector_store
        self.model_name = model_name
        self._model: Optional[SentenceTransformer] = None
        self._is_initialized = False

    def initialize(self) -> None:
        """
        Muat model Sentence Transformers.
        Model akan didownload otomatis jika belum ada.
        """
        logger.info(f"Memuat model Sentence Transformers: {self.model_name}")
        start = time.time()
        
        try:
            self._model = SentenceTransformer(self.model_name)
            elapsed = (time.time() - start) * 1000
            logger.info(f"Model '{self.model_name}' berhasil dimuat dalam {elapsed:.1f}ms")
            self._is_initialized = True
        except Exception as e:
            logger.error(f"Gagal memuat model: {e}")
            raise RuntimeError(f"Tidak bisa memuat model '{self.model_name}': {e}") from e

    @property
    def model(self) -> SentenceTransformer:
        if self._model is None:
            raise RuntimeError(
                "SemanticSearch belum diinisialisasi. Panggil initialize() terlebih dahulu."
            )
        return self._model

    def encode(self, text: str) -> List[float]:
        """
        Encode teks menjadi embedding vector.
        
        Args:
            text: Teks yang akan di-encode
            
        Returns:
            List float embedding vector
        """
        vector = self.model.encode(text, normalize_embeddings=True)
        return vector.tolist()

    def encode_batch(self, texts: List[str]) -> List[List[float]]:
        """
        Encode banyak teks sekaligus (lebih efisien dari encode satu per satu).
        
        Args:
            texts: List teks yang akan di-encode
            
        Returns:
            List of embedding vectors
        """
        vectors = self.model.encode(texts, normalize_embeddings=True, batch_size=32)
        return vectors.tolist()

    async def search(self, query: SearchQuery) -> SemanticSearchResponse:
        """
        Lakukan semantic search untuk menemukan skill yang relevan.
        
        Args:
            query: SearchQuery berisi teks dan parameter pencarian
            
        Returns:
            SemanticSearchResponse dengan hasil terurut berdasarkan relevance
        """
        start_time = time.time()

        # 1. Encode query menjadi vector
        query_vector = self.encode(query.query)

        # 2. Siapkan filter conditions
        filter_conditions = {}
        if query.active_only:
            filter_conditions["is_active"] = True
        if query.category_filter:
            filter_conditions["category"] = query.category_filter

        # 3. Search di Qdrant
        raw_results = self.vector_store.search(
            query_vector=query_vector,
            limit=query.limit,
            score_threshold=query.score_threshold,
            filter_conditions=filter_conditions if filter_conditions else None,
        )

        # 4. Konversi hasil ke SearchResult
        search_results = []
        for hit in raw_results:
            payload = hit.get("payload", {})
            
            # Filter tags jika ada tags_filter
            if query.tags_filter:
                skill_tags = payload.get("tags", [])
                if not any(tag in skill_tags for tag in query.tags_filter):
                    continue

            search_results.append(
                SearchResult(
                    skill_id=hit["id"],
                    skill_name=payload.get("name", ""),
                    display_name=payload.get("display_name", ""),
                    description=payload.get("description", ""),
                    category=payload.get("category", ""),
                    score=round(hit["score"], 4),
                    tags=payload.get("tags", []),
                    version=payload.get("version", "1.0.0"),
                    requires_confirmation=payload.get("requires_confirmation", False),
                )
            )

        elapsed_ms = (time.time() - start_time) * 1000

        logger.info(
            f"Semantic search '{query.query}' → {len(search_results)} hasil "
            f"dalam {elapsed_ms:.1f}ms"
        )

        return SemanticSearchResponse(
            query=query.query,
            results=search_results,
            total_found=len(search_results),
            search_time_ms=round(elapsed_ms, 2),
            model_used=self.model_name,
        )

    async def find_best_match(
        self,
        query_text: str,
        score_threshold: float = 0.6,
    ) -> Optional[SearchResult]:
        """
        Temukan skill paling relevan untuk query.
        
        Args:
            query_text: Teks query
            score_threshold: Minimum score untuk dianggap match
            
        Returns:
            SearchResult terbaik atau None jika tidak ada yang memenuhi threshold
        """
        response = await self.search(
            SearchQuery(
                query=query_text,
                limit=1,
                score_threshold=score_threshold,
            )
        )
        
        if response.results:
            return response.results[0]
        return None

    def index_skill(
        self,
        skill_id: str,
        skill_name: str,
        searchable_text: str,
        payload: Dict[str, Any],
    ) -> bool:
        """
        Index satu skill ke vector store.
        
        Args:
            skill_id: UUID skill
            skill_name: Nama skill
            searchable_text: Teks gabungan untuk di-embed (nama + deskripsi + tags + contoh)
            payload: Metadata skill untuk disimpan bersama vector
            
        Returns:
            True jika berhasil
        """
        try:
            vector = self.encode(searchable_text)
            success = self.vector_store.upsert(
                skill_id=skill_id,
                vector=vector,
                payload=payload,
            )
            if success:
                logger.info(f"Skill '{skill_name}' berhasil di-index")
            return success
        except Exception as e:
            logger.error(f"Gagal index skill '{skill_name}': {e}")
            return False

    def index_skills_batch(
        self,
        skills_data: List[Dict[str, Any]],
    ) -> int:
        """
        Index banyak skill sekaligus (batch processing).
        
        Args:
            skills_data: List of dicts dengan keys: id, name, searchable_text, payload
            
        Returns:
            Jumlah skill yang berhasil di-index
        """
        if not skills_data:
            return 0

        # Encode semua teks sekaligus untuk efisiensi
        texts = [item["searchable_text"] for item in skills_data]
        vectors = self.encode_batch(texts)

        items = [
            (item["id"], vector, item["payload"])
            for item, vector in zip(skills_data, vectors)
        ]

        count = self.vector_store.batch_upsert(items)
        logger.info(f"Batch index: {count}/{len(skills_data)} skills berhasil di-index")
        return count

    def compute_similarity(self, text1: str, text2: str) -> float:
        """
        Hitung cosine similarity antara dua teks.
        Berguna untuk debugging dan testing.
        
        Returns:
            Float similarity score 0-1
        """
        v1 = np.array(self.encode(text1))
        v2 = np.array(self.encode(text2))
        
        # Cosine similarity (vectors sudah di-normalize)
        similarity = float(np.dot(v1, v2))
        return round(similarity, 4)

    def is_ready(self) -> bool:
        """Cek apakah search engine siap digunakan"""
        return self._is_initialized and self.vector_store.is_healthy()
