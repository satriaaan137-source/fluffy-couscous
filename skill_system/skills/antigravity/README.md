# AntiGravity Skill

Skill untuk memanipulasi dan mengontrol medan gravitasi dalam environment simulasi AI agent.

## Actions

| Action | Deskripsi | Parameters |
|--------|-----------|------------|
| `enable` | Aktifkan anti-gravitasi penuh | `duration` (optional) |
| `disable` | Nonaktifkan anti-gravitasi | - |
| `set_intensity` | Atur intensitas gravitasi | `intensity` (0.0-1.0) |
| `project_field` | Proyeksikan medan gravitasi di area | `radius`, `intensity`, `duration` |
| `levitate` | Buat objek melayang | `target`, `radius`, `duration` |

## Contoh Query

- "aktifkan anti gravitasi"
- "matikan gravitasi"
- "kurangi gravitasi menjadi 30%"
- "buat objek melayang dalam radius 5 meter"
- "proyeksikan medan nol gravitasi"

## Semantic Search Keywords

Skill ini dapat ditemukan dengan query seperti:
- "zero gravity", "gravitasi nol", "melayang", "levitate"
- "anti gravity", "anti gravitasi"
- "manipulasi gravitasi", "kontrol gravitasi"
- "buat sesuatu melayang"
