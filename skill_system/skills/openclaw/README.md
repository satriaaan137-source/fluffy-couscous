# OpenClaw Skill

Skill untuk mengoperasikan mekanisme claw/gripper/pencengkeram dalam environment simulasi AI agent.

## Actions

| Action | Deskripsi | Parameters |
|--------|-----------|------------|
| `open` | Buka claw sepenuhnya | - |
| `close` | Tutup claw | `force` (0.0-1.0) |
| `set_position` | Atur posisi bukaan claw | `position` (0.0-1.0) |
| `grab` | Ambil/tangkap objek | `target`, `force` |
| `release` | Lepaskan objek yang dipegang | - |
| `scan` | Deteksi objek terdekat | `scan_radius` |

## Contoh Query

- "buka cakar / open claw"
- "tutup claw / close gripper"
- "ambil kotak merah / grab red box"
- "lepaskan objek / release object"
- "scan objek terdekat / scan nearby objects"
- "buka claw 75% / set claw position to 0.75"

## Semantic Search Keywords

Skill ini dapat ditemukan dengan query seperti:
- "claw", "cakar", "gripper", "pencengkeram"
- "ambil", "pegang", "grab", "pick up"
- "lepas", "release", "drop"
- "buka", "tutup", "open", "close"
- "scan objek", "detect objects"
