"""
Vector Store - Qdrant-based vector storage untuk skill embeddings
"""
from __future__ import annotations

import logging
import uuid
from typing import Any, Dict, List, Optional, Tuple

from qdrant_client import QdrantClient
from qdrant_client.http import models as qdrant_models
from qdrant_client.http.exceptions import UnexpectedResponse

logger = logging.getLogger(__name__)


class VectorStore:
    """
    Layer abstraksi di atas Qdrant untuk menyimpan dan mencari skill embeddings.
    
    Mendukung:
    - Upsert embeddings dengan metadata payload
    - Similarity search dengan score threshold
    - Filtering berdasarkan metadata (kategori, tags, dll)
    - Batch operations untuk efisiensi
    """

    def __init__(
        self,
        host: str = "localhost",
        port: int = 6333,
        collection_name: str = "skills",
        vector_size: int = 384,
    ):
        self.host = host
        self.port = port
        self.collection_name = collection_name
        self.vector_size = vector_size
        self._client: Optional[QdrantClient] = None

    def connect(self) -> None:
        """Inisialisasi koneksi ke Qdrant"""
        try:
            self._client = QdrantClient(host=self.host, port=self.port)
            logger.info(f"Terhubung ke Qdrant di {self.host}:{self.port}")
            self._ensure_collection_exists()
        except Exception as e:
            logger.error(f"Gagal terhubung ke Qdrant: {e}")
            raise ConnectionError(f"Tidak bisa terhubung ke Qdrant: {e}") from e

    def connect_in_memory(self) -> None:
        """Gunakan Qdrant in-memory untuk testing/development"""
        self._client = QdrantClient(":memory:")
        logger.info("Menggunakan Qdrant in-memory mode")
        self._ensure_collection_exists()

    @property
    def client(self) -> QdrantClient:
        if self._client is None:
            raise RuntimeError("VectorStore belum terhubung. Panggil connect() atau connect_in_memory() terlebih dahulu.")
        return self._client

    def _ensure_collection_exists(self) -> None:
        """Buat collection jika belum ada"""
        try:
            existing = self.client.get_collections().collections
            names = [c.name for c in existing]
            
            if self.collection_name not in names:
                self.client.create_collection(
                    collection_name=self.collection_name,
                    vectors_config=qdrant_models.VectorParams(
                        size=self.vector_size,
                        distance=qdrant_models.Distance.COSINE,
                    ),
                )
                logger.info(f"Collection '{self.collection_name}' dibuat dengan ukuran vektor {self.vector_size}")
            else:
                logger.info(f"Collection '{self.collection_name}' sudah ada")
        except Exception as e:
            logger.error(f"Error saat memeriksa/membuat collection: {e}")
            raise

    def upsert(
        self,
        skill_id: str,
        vector: List[float],
        payload: Dict[str, Any],
    ) -> bool:
        """
        Simpan atau update skill embedding dan metadata.
        
        Args:
            skill_id: UUID skill sebagai point ID
            vector: Embedding vector (harus sesuai vector_size)
            payload: Metadata skill yang disimpan bersama vector
            
        Returns:
            True jika berhasil
        """
        try:
            self.client.upsert(
                collection_name=self.collection_name,
                points=[
                    qdrant_models.PointStruct(
                        id=str(skill_id),
                        vector=vector,
                        payload=payload,
                    )
                ],
            )
            logger.debug(f"Berhasil upsert skill '{payload.get('name', skill_id)}'")
            return True
        except Exception as e:
            logger.error(f"Gagal upsert skill {skill_id}: {e}")
            return False

    def batch_upsert(
        self,
        items: List[Tuple[str, List[float], Dict[str, Any]]],
        batch_size: int = 100,
    ) -> int:
        """
        Simpan banyak skill sekaligus.
        
        Args:
            items: List of (skill_id, vector, payload) tuples
            batch_size: Jumlah item per batch
            
        Returns:
            Jumlah item yang berhasil disimpan
        """
        success_count = 0
        
        for i in range(0, len(items), batch_size):
            batch = items[i:i + batch_size]
            points = [
                qdrant_models.PointStruct(
                    id=str(skill_id),
                    vector=vector,
                    payload=payload,
                )
                for skill_id, vector, payload in batch
            ]
            
            try:
                self.client.upsert(
                    collection_name=self.collection_name,
                    points=points,
                )
                success_count += len(batch)
                logger.debug(f"Batch upsert {len(batch)} skills berhasil")
            except Exception as e:
                logger.error(f"Gagal batch upsert: {e}")
        
        return success_count

    def search(
        self,
        query_vector: List[float],
        limit: int = 10,
        score_threshold: float = 0.5,
        filter_conditions: Optional[Dict[str, Any]] = None,
    ) -> List[Dict[str, Any]]:
        """
        Cari skill berdasarkan similarity dengan query vector.
        
        Args:
            query_vector: Vector untuk dibandingkan
            limit: Jumlah maksimal hasil
            score_threshold: Skor minimum cosine similarity (0-1)
            filter_conditions: Filter tambahan berdasarkan payload fields
            
        Returns:
            List of dicts dengan keys: id, score, payload
        """
        query_filter = None
        if filter_conditions:
            must_conditions = []
            for field, value in filter_conditions.items():
                if isinstance(value, list):
                    must_conditions.append(
                        qdrant_models.FieldCondition(
                            key=field,
                            match=qdrant_models.MatchAny(any=value),
                        )
                    )
                else:
                    must_conditions.append(
                        qdrant_models.FieldCondition(
                            key=field,
                            match=qdrant_models.MatchValue(value=value),
                        )
                    )
            query_filter = qdrant_models.Filter(must=must_conditions)

        try:
            results = self.client.search(
                collection_name=self.collection_name,
                query_vector=query_vector,
                limit=limit,
                score_threshold=score_threshold,
                query_filter=query_filter,
                with_payload=True,
            )
            
            return [
                {
                    "id": str(hit.id),
                    "score": hit.score,
                    "payload": hit.payload,
                }
                for hit in results
            ]
        except Exception as e:
            logger.error(f"Error saat search: {e}")
            return []

    def delete(self, skill_id: str) -> bool:
        """Hapus skill dari vector store"""
        try:
            self.client.delete(
                collection_name=self.collection_name,
                points_selector=qdrant_models.PointIdsList(points=[str(skill_id)]),
            )
            return True
        except Exception as e:
            logger.error(f"Gagal menghapus skill {skill_id}: {e}")
            return False

    def get_by_id(self, skill_id: str) -> Optional[Dict[str, Any]]:
        """Ambil skill berdasarkan ID"""
        try:
            results = self.client.retrieve(
                collection_name=self.collection_name,
                ids=[str(skill_id)],
                with_payload=True,
            )
            if results:
                return {"id": str(results[0].id), "payload": results[0].payload}
            return None
        except Exception as e:
            logger.error(f"Error saat retrieve skill {skill_id}: {e}")
            return None

    def count(self) -> int:
        """Jumlah skill dalam vector store"""
        try:
            result = self.client.count(collection_name=self.collection_name)
            return result.count
        except Exception as e:
            logger.error(f"Error saat count: {e}")
            return 0

    def clear_collection(self) -> bool:
        """Hapus semua data dari collection"""
        try:
            self.client.delete_collection(self.collection_name)
            self._ensure_collection_exists()
            logger.warning(f"Collection '{self.collection_name}' dikosongkan")
            return True
        except Exception as e:
            logger.error(f"Gagal mengosongkan collection: {e}")
            return False

    def is_healthy(self) -> bool:
        """Cek status koneksi Qdrant"""
        try:
            self.client.get_collections()
            return True
        except Exception:
            return False
