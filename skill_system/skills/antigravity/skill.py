"""
AntiGravity Skill - Kemampuan AI Agent untuk memanipulasi gravitasi virtual/simulasi
Skill ini mensimulasikan kontrol gravitasi dalam environment AI agent.
"""
from __future__ import annotations

import asyncio
import logging
import time
from typing import Any, Dict

from skill_system.core.base_skill import (
    BaseSkill,
    SkillCategory,
    SkillMetadata,
    SkillParameter,
    SkillResult,
)

logger = logging.getLogger(__name__)

# UUID tetap untuk skill ini (agar konsisten saat re-indexing)
ANTIGRAVITY_SKILL_ID = "7f3e8a1c-2b4d-4f6e-9a8b-1c2d3e4f5a6b"


class AntiGravitySkill(BaseSkill):
    """
    AntiGravity Skill - Memanipulasi gravitasi dalam simulasi environment.
    
    Kemampuan yang dimiliki:
    - Mengaktifkan/menonaktifkan mode anti-gravitasi
    - Mengatur intensitas gravitasi (0.0 = nol gravitasi, 1.0 = gravitasi normal)
    - Memproyeksikan medan gravitasi di area tertentu
    - Membuat objek melayang dalam radius tertentu
    
    Use cases:
    - "aktifkan anti gravitasi"
    - "matikan gravitasi di area ini"
    - "buat objek melayang"
    - "kurangi gravitasi menjadi 50%"
    - "proyeksikan medan nol gravitasi dalam radius 5 meter"
    """

    _metadata: SkillMetadata = SkillMetadata(
        id=ANTIGRAVITY_SKILL_ID,
        name="antigravity",
        display_name="Anti-Gravity",
        description=(
            "Skill untuk memanipulasi dan mengontrol medan gravitasi dalam environment simulasi. "
            "Memungkinkan agent untuk mengaktifkan mode anti-gravitasi, mengatur intensitas gravitasi, "
            "memproyeksikan medan gravitasi nol di area tertentu, dan membuat objek melayang. "
            "Berguna untuk navigasi di ruang tanpa gravitasi, levitasi objek, dan manipulasi fisika simulasi."
        ),
        short_description="Kontrol dan manipulasi medan gravitasi dalam environment simulasi agent.",
        category=SkillCategory.PHYSICS,
        version="1.0.0",
        tags=[
            "gravity", "anti-gravity", "physics", "levitation", "zero-gravity",
            "float", "gravitasi", "anti-gravitasi", "fisika", "melayang",
            "gravitational-field", "space", "weightless"
        ],
        keywords=[
            "antigravity", "anti gravity", "zero gravity", "levitate", "float",
            "gravitasi nol", "anti gravitasi", "melayang", "weightlessness",
            "gravitational manipulation", "gravity control", "gravity off",
            "matikan gravitasi", "aktifkan anti gravitasi", "kurangi gravitasi",
            "gravity field", "medan gravitasi"
        ],
        parameters=[
            SkillParameter(
                name="action",
                type="str",
                description="Aksi yang akan dilakukan: 'enable', 'disable', 'set_intensity', 'project_field', 'levitate'",
                required=True,
            ),
            SkillParameter(
                name="intensity",
                type="float",
                description="Intensitas gravitasi (0.0 = nol gravitasi, 1.0 = normal). Hanya untuk action 'set_intensity'",
                required=False,
                default=0.0,
            ),
            SkillParameter(
                name="radius",
                type="float",
                description="Radius medan gravitasi dalam meter. Untuk action 'project_field' dan 'levitate'",
                required=False,
                default=5.0,
            ),
            SkillParameter(
                name="target",
                type="str",
                description="Target objek yang akan dilevitasi. Untuk action 'levitate'",
                required=False,
                default="all",
            ),
            SkillParameter(
                name="duration",
                type="float",
                description="Durasi efek dalam detik (0 = permanen)",
                required=False,
                default=0.0,
            ),
        ],
        examples=[
            "aktifkan anti gravitasi",
            "enable anti gravity mode",
            "matikan gravitasi",
            "disable gravity",
            "kurangi gravitasi menjadi 30%",
            "set gravity intensity to 0.3",
            "buat objek melayang",
            "levitate objects in area",
            "proyeksikan medan nol gravitasi dalam radius 10 meter",
            "create zero gravity field 5 meters radius",
            "aktifkan mode melayang",
            "buat saya melayang",
            "zero gravity please",
            "gravitasi nol di sini",
        ],
        requires_confirmation=False,
    )

    @property
    def metadata(self) -> SkillMetadata:
        return self._metadata

    async def execute(self, parameters: Dict[str, Any]) -> SkillResult:
        """
        Eksekusi AntiGravity Skill.
        
        Actions:
        - enable: Aktifkan mode anti-gravitasi penuh
        - disable: Nonaktifkan anti-gravitasi (kembali ke normal)
        - set_intensity: Atur intensitas gravitasi ke nilai tertentu
        - project_field: Proyeksikan medan gravitasi di radius tertentu
        - levitate: Buat objek tertentu melayang
        """
        start_time = time.time()

        try:
            validated = self.validate_parameters(parameters)
            action = validated["action"].lower()

            if action == "enable":
                result = await self._enable_antigravity(validated)
            elif action == "disable":
                result = await self._disable_antigravity(validated)
            elif action == "set_intensity":
                result = await self._set_gravity_intensity(validated)
            elif action == "project_field":
                result = await self._project_gravity_field(validated)
            elif action == "levitate":
                result = await self._levitate_objects(validated)
            else:
                return self._error_result(
                    message=f"Action tidak dikenal: '{action}'",
                    error=f"Action '{action}' tidak tersedia. Gunakan: enable, disable, set_intensity, project_field, levitate",
                )

            execution_time = (time.time() - start_time) * 1000
            result.execution_time_ms = execution_time
            return result

        except ValueError as e:
            return self._error_result(
                message="Parameter tidak valid",
                error=str(e),
                execution_time_ms=(time.time() - start_time) * 1000,
            )
        except Exception as e:
            logger.error(f"Error eksekusi AntiGravity skill: {e}", exc_info=True)
            return self._error_result(
                message="Terjadi error saat mengeksekusi AntiGravity skill",
                error=str(e),
                execution_time_ms=(time.time() - start_time) * 1000,
            )

    async def _enable_antigravity(self, params: Dict[str, Any]) -> SkillResult:
        """Aktifkan mode anti-gravitasi penuh"""
        await asyncio.sleep(0.01)  # Simulasi proses async
        
        duration = params.get("duration", 0.0)
        duration_text = f"selama {duration} detik" if duration > 0 else "secara permanen"
        
        logger.info(f"AntiGravity: Mengaktifkan anti-gravitasi {duration_text}")
        
        return self._success_result(
            message=f"✅ Mode anti-gravitasi AKTIF {duration_text}. Gravitasi = 0.0",
            data={
                "action": "enable",
                "gravity_intensity": 0.0,
                "status": "active",
                "duration": duration,
                "effect": "zero_gravity",
                "description": "Gravitasi telah dinonaktifkan. Semua objek dalam environment akan melayang bebas.",
            },
        )

    async def _disable_antigravity(self, params: Dict[str, Any]) -> SkillResult:
        """Nonaktifkan anti-gravitasi, kembalikan ke normal"""
        await asyncio.sleep(0.01)
        
        logger.info("AntiGravity: Menonaktifkan anti-gravitasi, kembali ke normal")
        
        return self._success_result(
            message="✅ Anti-gravitasi DINONAKTIFKAN. Gravitasi kembali ke normal (1.0)",
            data={
                "action": "disable",
                "gravity_intensity": 1.0,
                "status": "normal",
                "effect": "gravity_restored",
                "description": "Gravitasi normal telah dipulihkan.",
            },
        )

    async def _set_gravity_intensity(self, params: Dict[str, Any]) -> SkillResult:
        """Atur intensitas gravitasi ke nilai tertentu"""
        intensity = float(params.get("intensity", 0.0))
        
        if not 0.0 <= intensity <= 1.0:
            return self._error_result(
                message="Intensitas gravitasi harus antara 0.0 dan 1.0",
                error=f"Nilai {intensity} di luar range yang valid (0.0-1.0)",
            )
        
        await asyncio.sleep(0.01)
        
        intensity_pct = int(intensity * 100)
        
        if intensity == 0.0:
            status_text = "nol gravitasi (melayang bebas)"
            effect = "zero_gravity"
        elif intensity < 0.3:
            status_text = "gravitasi sangat rendah"
            effect = "very_low_gravity"
        elif intensity < 0.7:
            status_text = "gravitasi berkurang"
            effect = "reduced_gravity"
        else:
            status_text = "mendekati gravitasi normal"
            effect = "near_normal_gravity"
        
        logger.info(f"AntiGravity: Intensitas gravitasi diatur ke {intensity} ({intensity_pct}%)")
        
        return self._success_result(
            message=f"✅ Intensitas gravitasi diatur ke {intensity_pct}% ({status_text})",
            data={
                "action": "set_intensity",
                "gravity_intensity": intensity,
                "gravity_percentage": intensity_pct,
                "status": effect,
                "description": f"Gravitasi saat ini {intensity_pct}% dari normal. Kondisi: {status_text}",
            },
        )

    async def _project_gravity_field(self, params: Dict[str, Any]) -> SkillResult:
        """Proyeksikan medan gravitasi nol di radius tertentu"""
        radius = float(params.get("radius", 5.0))
        intensity = float(params.get("intensity", 0.0))
        duration = float(params.get("duration", 0.0))
        
        if radius <= 0:
            return self._error_result(
                message="Radius harus lebih dari 0",
                error=f"Nilai radius {radius} tidak valid",
            )
        
        await asyncio.sleep(0.02)  # Sedikit lebih lama untuk field projection
        
        area = 3.14159 * (radius ** 2)
        duration_text = f"selama {duration}s" if duration > 0 else "permanen"
        intensity_pct = int(intensity * 100)
        
        logger.info(f"AntiGravity: Memproyeksikan medan gravitasi {intensity_pct}% dalam radius {radius}m")
        
        return self._success_result(
            message=f"✅ Medan gravitasi {intensity_pct}% diproyeksikan dalam radius {radius}m ({area:.1f}m²) {duration_text}",
            data={
                "action": "project_field",
                "radius_meters": radius,
                "area_sq_meters": round(area, 2),
                "gravity_intensity": intensity,
                "gravity_percentage": intensity_pct,
                "duration": duration,
                "status": "field_active",
                "description": f"Medan gravitasi aktif dalam area {area:.1f}m². Objek dalam radius {radius}m mengalami gravitasi {intensity_pct}% dari normal.",
            },
        )

    async def _levitate_objects(self, params: Dict[str, Any]) -> SkillResult:
        """Buat objek melayang dalam radius tertentu"""
        target = params.get("target", "all")
        radius = float(params.get("radius", 5.0))
        duration = float(params.get("duration", 0.0))
        
        await asyncio.sleep(0.01)
        
        duration_text = f"selama {duration} detik" if duration > 0 else "hingga dibatalkan"
        
        logger.info(f"AntiGravity: Levitasi target='{target}', radius={radius}m")
        
        return self._success_result(
            message=f"✅ Objek '{target}' dalam radius {radius}m sedang melayang {duration_text}",
            data={
                "action": "levitate",
                "target": target,
                "radius_meters": radius,
                "duration": duration,
                "status": "levitating",
                "gravity_intensity": 0.0,
                "description": f"Target '{target}' berhasil dilevitasi dalam radius {radius}m.",
            },
        )
