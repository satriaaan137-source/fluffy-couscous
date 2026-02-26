"""
Base Skill - Abstract base class and data models for all AI agent skills
"""
from __future__ import annotations

import uuid
from abc import ABC, abstractmethod
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class SkillCategory(str, Enum):
    """Kategori skill agent"""
    PHYSICS = "physics"
    MANIPULATION = "manipulation"
    PERCEPTION = "perception"
    COMMUNICATION = "communication"
    COMPUTATION = "computation"
    NAVIGATION = "navigation"
    UTILITY = "utility"


class SkillParameter(BaseModel):
    """Parameter yang diterima oleh sebuah skill"""
    name: str = Field(..., description="Nama parameter")
    type: str = Field(..., description="Tipe data parameter (str, int, float, bool, dict, list)")
    description: str = Field(..., description="Deskripsi parameter")
    required: bool = Field(default=True, description="Apakah parameter wajib")
    default: Optional[Any] = Field(default=None, description="Nilai default parameter")

    model_config = {"arbitrary_types_allowed": True}


class SkillMetadata(BaseModel):
    """Metadata lengkap sebuah skill"""
    id: str = Field(default_factory=lambda: str(uuid.uuid4()), description="UUID unik skill")
    name: str = Field(..., description="Nama skill (snake_case)")
    display_name: str = Field(..., description="Nama tampilan skill")
    description: str = Field(..., description="Deskripsi lengkap skill")
    short_description: str = Field(..., description="Deskripsi singkat skill (max 150 karakter)")
    category: SkillCategory = Field(..., description="Kategori skill")
    version: str = Field(default="1.0.0", description="Versi skill")
    tags: List[str] = Field(default_factory=list, description="Tag untuk pencarian")
    keywords: List[str] = Field(default_factory=list, description="Kata kunci untuk semantic search")
    parameters: List[SkillParameter] = Field(default_factory=list, description="Daftar parameter skill")
    examples: List[str] = Field(
        default_factory=list,
        description="Contoh query/perintah yang cocok untuk skill ini"
    )
    author: str = Field(default="system", description="Pembuat skill")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    is_active: bool = Field(default=True, description="Status aktif skill")
    requires_confirmation: bool = Field(
        default=False,
        description="Apakah skill membutuhkan konfirmasi sebelum eksekusi"
    )

    def get_searchable_text(self) -> str:
        """Gabungkan semua teks yang bisa di-index untuk vector search"""
        parts = [
            self.display_name,
            self.description,
            self.short_description,
            " ".join(self.tags),
            " ".join(self.keywords),
            " ".join(self.examples),
        ]
        return " ".join(filter(None, parts))

    model_config = {"arbitrary_types_allowed": True}


class SkillResult(BaseModel):
    """Hasil eksekusi skill"""
    skill_id: str = Field(..., description="ID skill yang dieksekusi")
    skill_name: str = Field(..., description="Nama skill yang dieksekusi")
    success: bool = Field(..., description="Status keberhasilan eksekusi")
    data: Optional[Dict[str, Any]] = Field(default=None, description="Data hasil eksekusi")
    message: str = Field(..., description="Pesan hasil")
    error: Optional[str] = Field(default=None, description="Pesan error jika gagal")
    execution_time_ms: Optional[float] = Field(default=None, description="Waktu eksekusi dalam ms")
    executed_at: datetime = Field(default_factory=datetime.utcnow)

    model_config = {"arbitrary_types_allowed": True}


class BaseSkill(ABC):
    """
    Abstract base class untuk semua AI agent skills.
    
    Setiap skill harus:
    1. Mewarisi kelas ini
    2. Mendefinisikan metadata() yang mengembalikan SkillMetadata
    3. Mengimplementasikan execute() yang menjalankan logika skill
    """

    @property
    @abstractmethod
    def metadata(self) -> SkillMetadata:
        """Metadata skill ini"""
        ...

    @abstractmethod
    async def execute(self, parameters: Dict[str, Any]) -> SkillResult:
        """
        Eksekusi skill dengan parameter yang diberikan.
        
        Args:
            parameters: Dict parameter sesuai dengan metadata.parameters
            
        Returns:
            SkillResult berisi hasil eksekusi
        """
        ...

    def validate_parameters(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validasi dan normalisasi parameter yang diberikan.
        
        Args:
            parameters: Raw parameter dict
            
        Returns:
            Validated parameter dict dengan default values
            
        Raises:
            ValueError: Jika parameter required tidak ada atau tipe salah
        """
        validated = {}
        
        for param in self.metadata.parameters:
            if param.name in parameters:
                validated[param.name] = parameters[param.name]
            elif param.required:
                raise ValueError(
                    f"Parameter required '{param.name}' tidak ditemukan untuk skill '{self.metadata.name}'"
                )
            elif param.default is not None:
                validated[param.name] = param.default
                
        return validated

    def _success_result(
        self,
        message: str,
        data: Optional[Dict[str, Any]] = None,
        execution_time_ms: Optional[float] = None,
    ) -> SkillResult:
        """Helper untuk membuat SkillResult sukses"""
        return SkillResult(
            skill_id=self.metadata.id,
            skill_name=self.metadata.name,
            success=True,
            data=data,
            message=message,
            execution_time_ms=execution_time_ms,
        )

    def _error_result(
        self,
        message: str,
        error: str,
        execution_time_ms: Optional[float] = None,
    ) -> SkillResult:
        """Helper untuk membuat SkillResult error"""
        return SkillResult(
            skill_id=self.metadata.id,
            skill_name=self.metadata.name,
            success=False,
            data=None,
            message=message,
            error=error,
            execution_time_ms=execution_time_ms,
        )

    def __repr__(self) -> str:
        return f"<Skill: {self.metadata.name} v{self.metadata.version}>"
