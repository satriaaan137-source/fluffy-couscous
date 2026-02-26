"""
Skill Registry - Central registry untuk mendaftarkan dan mengelola skills
"""
from __future__ import annotations

import logging
from typing import Dict, List, Optional, Type

from .base_skill import BaseSkill, SkillCategory, SkillMetadata

logger = logging.getLogger(__name__)


class SkillRegistry:
    """
    Registry terpusat untuk semua skills yang tersedia.
    
    Pattern: Singleton-like registry yang menyimpan semua skill instances
    dan menyediakan akses berdasarkan nama, kategori, atau ID.
    """

    _instance: Optional[SkillRegistry] = None
    _skills: Dict[str, BaseSkill] = {}

    def __new__(cls) -> SkillRegistry:
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._skills = {}
        return cls._instance

    def register(self, skill: BaseSkill) -> None:
        """
        Daftarkan skill ke registry.
        
        Args:
            skill: Instance skill yang akan didaftarkan
            
        Raises:
            ValueError: Jika skill dengan nama sama sudah terdaftar
        """
        name = skill.metadata.name
        if name in self._skills:
            logger.warning(f"Skill '{name}' sudah terdaftar, menimpa registrasi lama")
        
        self._skills[name] = skill
        logger.info(f"Skill '{name}' berhasil didaftarkan (kategori: {skill.metadata.category})")

    def register_all(self, skills: List[BaseSkill]) -> None:
        """Daftarkan banyak skill sekaligus"""
        for skill in skills:
            self.register(skill)

    def get(self, name: str) -> Optional[BaseSkill]:
        """
        Ambil skill berdasarkan nama.
        
        Args:
            name: Nama skill (snake_case)
            
        Returns:
            BaseSkill instance atau None jika tidak ditemukan
        """
        return self._skills.get(name)

    def get_by_id(self, skill_id: str) -> Optional[BaseSkill]:
        """Ambil skill berdasarkan ID UUID"""
        for skill in self._skills.values():
            if skill.metadata.id == skill_id:
                return skill
        return None

    def get_by_category(self, category: SkillCategory) -> List[BaseSkill]:
        """Ambil semua skill dalam kategori tertentu"""
        return [
            skill for skill in self._skills.values()
            if skill.metadata.category == category and skill.metadata.is_active
        ]

    def get_all(self, active_only: bool = True) -> List[BaseSkill]:
        """
        Ambil semua skill yang terdaftar.
        
        Args:
            active_only: Jika True, hanya kembalikan skill yang aktif
        """
        skills = list(self._skills.values())
        if active_only:
            skills = [s for s in skills if s.metadata.is_active]
        return skills

    def get_all_metadata(self, active_only: bool = True) -> List[SkillMetadata]:
        """Ambil semua metadata skill"""
        return [skill.metadata for skill in self.get_all(active_only=active_only)]

    def remove(self, name: str) -> bool:
        """
        Hapus skill dari registry.
        
        Returns:
            True jika berhasil dihapus, False jika tidak ditemukan
        """
        if name in self._skills:
            del self._skills[name]
            logger.info(f"Skill '{name}' dihapus dari registry")
            return True
        return False

    def clear(self) -> None:
        """Hapus semua skill dari registry (berguna untuk testing)"""
        self._skills.clear()
        logger.warning("Registry skill dikosongkan")

    def list_names(self) -> List[str]:
        """Daftar nama semua skill terdaftar"""
        return list(self._skills.keys())

    def count(self, active_only: bool = True) -> int:
        """Jumlah skill terdaftar"""
        return len(self.get_all(active_only=active_only))

    def __contains__(self, name: str) -> bool:
        return name in self._skills

    def __len__(self) -> int:
        return len(self._skills)

    def __repr__(self) -> str:
        return f"<SkillRegistry: {len(self._skills)} skills>"
