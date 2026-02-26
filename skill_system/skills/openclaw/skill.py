"""
OpenClaw Skill - Kemampuan AI Agent untuk mengoperasikan sistem pencengkeram/gripper (claw)
Skill ini mensimulasikan kontrol mekanisme claw/gripper dalam environment AI agent.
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

# UUID tetap untuk skill ini
OPENCLAW_SKILL_ID = "a1b2c3d4-e5f6-7890-abcd-ef1234567890"


class OpenClawSkill(BaseSkill):
    """
    OpenClaw Skill - Mengoperasikan sistem claw/gripper dalam simulasi agent.
    
    Kemampuan yang dimiliki:
    - Membuka claw sepenuhnya
    - Menutup claw untuk menangkap/memegang objek
    - Mengatur tingkat bukaan claw (presisi)
    - Mengambil/melepaskan objek tertentu
    - Melakukan scan/deteksi objek terdekat
    
    Use cases:
    - "buka cakar"
    - "tutup claw untuk pegang objek"
    - "ambil kotak merah"
    - "lepaskan objek yang dipegang"
    - "scan objek terdekat"
    - "buka claw 75%"
    """

    _metadata: SkillMetadata = SkillMetadata(
        id=OPENCLAW_SKILL_ID,
        name="openclaw",
        display_name="Open Claw",
        description=(
            "Skill untuk mengoperasikan mekanisme claw/gripper/pencengkeram dalam environment simulasi. "
            "Memungkinkan agent untuk membuka dan menutup claw, mengambil dan melepaskan objek, "
            "mengatur presisi bukaan claw, serta melakukan deteksi objek di sekitar claw. "
            "Berguna untuk manipulasi objek, pengambilan barang, assembly, dan interaksi fisik dalam simulasi."
        ),
        short_description="Kontrol mekanisme claw/gripper untuk mengambil, memegang, dan melepaskan objek.",
        category=SkillCategory.MANIPULATION,
        version="1.0.0",
        tags=[
            "claw", "gripper", "manipulation", "grab", "grasp", "release",
            "cakar", "pencengkeram", "ambil", "pegang", "lepas",
            "open", "close", "buka", "tutup",
            "object-manipulation", "robotic-arm"
        ],
        keywords=[
            "open claw", "buka cakar", "buka claw", "openclaw",
            "close claw", "tutup claw", "tutup cakar",
            "grab object", "ambil objek", "pegang objek",
            "release object", "lepaskan objek", "drop",
            "gripper control", "kontrol gripper",
            "pick up", "angkat", "raih", "cengkeram",
            "scan objek", "deteksi objek nearby",
            "claw open", "claw close", "claw grab",
            "set claw position", "atur posisi claw",
        ],
        parameters=[
            SkillParameter(
                name="action",
                type="str",
                description="Aksi yang dilakukan: 'open', 'close', 'set_position', 'grab', 'release', 'scan'",
                required=True,
            ),
            SkillParameter(
                name="position",
                type="float",
                description="Posisi bukaan claw (0.0 = tertutup penuh, 1.0 = terbuka penuh). Untuk action 'set_position'",
                required=False,
                default=1.0,
            ),
            SkillParameter(
                name="target",
                type="str",
                description="Nama atau deskripsi objek yang akan diambil. Untuk action 'grab'",
                required=False,
                default="nearest_object",
            ),
            SkillParameter(
                name="force",
                type="float",
                description="Kekuatan cengkraman (0.0-1.0, default 0.5). Untuk action 'close' dan 'grab'",
                required=False,
                default=0.5,
            ),
            SkillParameter(
                name="scan_radius",
                type="float",
                description="Radius scan untuk mendeteksi objek dalam meter. Untuk action 'scan'",
                required=False,
                default=2.0,
            ),
        ],
        examples=[
            "buka cakar",
            "open claw",
            "open the claw fully",
            "tutup claw",
            "close claw",
            "close gripper",
            "ambil kotak merah",
            "grab the red box",
            "pick up nearest object",
            "lepaskan objek",
            "release object",
            "drop item",
            "buka claw 75%",
            "set claw position to 0.75",
            "scan objek di sekitar",
            "detect nearby objects",
            "scan area untuk objek",
            "pegang dengan kuat",
            "grab firmly",
        ],
        requires_confirmation=False,
    )

    @property
    def metadata(self) -> SkillMetadata:
        return self._metadata

    async def execute(self, parameters: Dict[str, Any]) -> SkillResult:
        """
        Eksekusi OpenClaw Skill.
        
        Actions:
        - open: Buka claw sepenuhnya
        - close: Tutup claw (tanpa target spesifik)
        - set_position: Atur posisi bukaan claw ke nilai tertentu
        - grab: Ambil/tangkap objek tertentu
        - release: Lepaskan objek yang sedang dipegang
        - scan: Scan dan deteksi objek terdekat
        """
        start_time = time.time()

        try:
            validated = self.validate_parameters(parameters)
            action = validated["action"].lower()

            if action == "open":
                result = await self._open_claw(validated)
            elif action == "close":
                result = await self._close_claw(validated)
            elif action == "set_position":
                result = await self._set_claw_position(validated)
            elif action == "grab":
                result = await self._grab_object(validated)
            elif action == "release":
                result = await self._release_object(validated)
            elif action == "scan":
                result = await self._scan_objects(validated)
            else:
                return self._error_result(
                    message=f"Action tidak dikenal: '{action}'",
                    error=f"Action '{action}' tidak tersedia. Gunakan: open, close, set_position, grab, release, scan",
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
            logger.error(f"Error eksekusi OpenClaw skill: {e}", exc_info=True)
            return self._error_result(
                message="Terjadi error saat mengeksekusi OpenClaw skill",
                error=str(e),
                execution_time_ms=(time.time() - start_time) * 1000,
            )

    async def _open_claw(self, params: Dict[str, Any]) -> SkillResult:
        """Buka claw sepenuhnya (posisi 1.0)"""
        await asyncio.sleep(0.015)  # Simulasi gerakan mekanis
        
        logger.info("OpenClaw: Membuka claw sepenuhnya")
        
        return self._success_result(
            message="✅ Claw TERBUKA penuh (posisi 1.0 / 100%)",
            data={
                "action": "open",
                "claw_position": 1.0,
                "claw_percentage": 100,
                "status": "open",
                "holding_object": None,
                "description": "Claw telah terbuka penuh. Siap untuk mengambil objek.",
            },
        )

    async def _close_claw(self, params: Dict[str, Any]) -> SkillResult:
        """Tutup claw sepenuhnya"""
        force = float(params.get("force", 0.5))
        force = max(0.0, min(1.0, force))  # Clamp 0-1
        
        await asyncio.sleep(0.015)
        
        logger.info(f"OpenClaw: Menutup claw dengan kekuatan {force}")
        
        return self._success_result(
            message=f"✅ Claw TERTUTUP (kekuatan cengkraman: {int(force*100)}%)",
            data={
                "action": "close",
                "claw_position": 0.0,
                "claw_percentage": 0,
                "force": force,
                "force_percentage": int(force * 100),
                "status": "closed",
                "description": f"Claw tertutup dengan kekuatan {int(force*100)}%.",
            },
        )

    async def _set_claw_position(self, params: Dict[str, Any]) -> SkillResult:
        """Atur posisi bukaan claw ke nilai tertentu"""
        position = float(params.get("position", 1.0))
        
        if not 0.0 <= position <= 1.0:
            return self._error_result(
                message="Posisi claw harus antara 0.0 (tertutup) dan 1.0 (terbuka)",
                error=f"Nilai {position} di luar range valid (0.0-1.0)",
            )
        
        await asyncio.sleep(0.02)
        
        position_pct = int(position * 100)
        
        if position == 0.0:
            status = "fully_closed"
            desc = "Claw tertutup penuh"
        elif position < 0.3:
            status = "nearly_closed"
            desc = "Claw hampir tertutup (modus presisi tinggi)"
        elif position < 0.7:
            status = "half_open"
            desc = "Claw setengah terbuka"
        else:
            status = "mostly_open"
            desc = "Claw sebagian besar terbuka"
        
        logger.info(f"OpenClaw: Mengatur posisi claw ke {position} ({position_pct}%)")
        
        return self._success_result(
            message=f"✅ Posisi claw diatur ke {position_pct}% ({desc})",
            data={
                "action": "set_position",
                "claw_position": position,
                "claw_percentage": position_pct,
                "status": status,
                "description": f"{desc}. Posisi claw: {position_pct}% terbuka.",
            },
        )

    async def _grab_object(self, params: Dict[str, Any]) -> SkillResult:
        """Ambil/tangkap objek tertentu"""
        target = params.get("target", "nearest_object")
        force = float(params.get("force", 0.5))
        force = max(0.0, min(1.0, force))
        
        await asyncio.sleep(0.03)  # Lebih lama - proses pencarian + grab
        
        logger.info(f"OpenClaw: Mengambil objek '{target}' dengan kekuatan {force}")
        
        return self._success_result(
            message=f"✅ Objek '{target}' berhasil diambil (kekuatan: {int(force*100)}%)",
            data={
                "action": "grab",
                "target": target,
                "claw_position": max(0.0, 0.2 - force * 0.2),  # Makin kuat, makin tertutup
                "force": force,
                "force_percentage": int(force * 100),
                "status": "holding",
                "holding_object": target,
                "description": f"Claw sedang memegang '{target}' dengan {int(force*100)}% kekuatan cengkraman.",
            },
        )

    async def _release_object(self, params: Dict[str, Any]) -> SkillResult:
        """Lepaskan objek yang sedang dipegang"""
        await asyncio.sleep(0.015)
        
        logger.info("OpenClaw: Melepaskan objek")
        
        return self._success_result(
            message="✅ Objek berhasil dilepaskan. Claw kembali ke posisi terbuka",
            data={
                "action": "release",
                "claw_position": 1.0,
                "claw_percentage": 100,
                "status": "open",
                "holding_object": None,
                "description": "Objek telah dilepaskan. Claw kembali ke posisi terbuka penuh.",
            },
        )

    async def _scan_objects(self, params: Dict[str, Any]) -> SkillResult:
        """Scan dan deteksi objek terdekat dalam radius tertentu"""
        scan_radius = float(params.get("scan_radius", 2.0))
        
        if scan_radius <= 0:
            return self._error_result(
                message="Radius scan harus lebih dari 0",
                error=f"Nilai scan_radius {scan_radius} tidak valid",
            )
        
        await asyncio.sleep(0.05)  # Scan membutuhkan waktu lebih
        
        # Simulasi hasil scan
        simulated_objects = [
            {"name": "red_box", "distance": round(0.5 + (scan_radius * 0.1), 2), "type": "box", "graspable": True},
            {"name": "metal_cylinder", "distance": round(1.0 + (scan_radius * 0.2), 2), "type": "cylinder", "graspable": True},
            {"name": "flat_disc", "distance": round(1.5 + (scan_radius * 0.15), 2), "type": "disc", "graspable": False},
        ]
        nearby = [obj for obj in simulated_objects if obj["distance"] <= scan_radius]
        
        logger.info(f"OpenClaw: Scan dalam radius {scan_radius}m, ditemukan {len(nearby)} objek")
        
        return self._success_result(
            message=f"✅ Scan selesai: {len(nearby)} objek ditemukan dalam radius {scan_radius}m",
            data={
                "action": "scan",
                "scan_radius_meters": scan_radius,
                "objects_found": len(nearby),
                "objects": nearby,
                "nearest_object": nearby[0] if nearby else None,
                "graspable_objects": [o for o in nearby if o.get("graspable", False)],
                "status": "scan_complete",
                "description": f"Ditemukan {len(nearby)} objek dalam radius {scan_radius}m.",
            },
        )
