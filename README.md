# 🤖 Skill System - AI Agent Vector & Semantic Search

Sistem skill untuk AI Agent/Chatbot dengan **Vector Search** dan **Semantic Search** menggunakan:
- 🔍 **Sentence Transformers** (`all-MiniLM-L6-v2`) untuk embedding local
- 🗄️ **Qdrant** sebagai vector database
- ⚡ **FastAPI** untuk REST API
- 🧠 **AntiGravity Skill** & **OpenClaw Skill** sebagai contoh implementasi

---

## 📐 Arsitektur

```
┌─────────────────────────────────────────────────────────────────┐
│                        FastAPI REST API                          │
│  POST /skills/search │ POST /skills/execute │ POST /smart-execute │
└─────────────────────────────┬───────────────────────────────────┘
                               │
                    ┌──────────▼──────────┐
                    │   SemanticSearch    │
                    │  (SentenceTransf.)  │
                    └──────────┬──────────┘
                               │ embed query
                    ┌──────────▼──────────┐
                    │    VectorStore      │
                    │      (Qdrant)       │
                    └──────────┬──────────┘
                               │ similarity search
                    ┌──────────▼──────────┐
                    │   SkillRegistry     │
                    │  AntiGravity Skill  │
                    │  OpenClaw Skill     │
                    └─────────────────────┘
```

---

## 🚀 Quick Start

### Dengan Docker Compose (Direkomendasikan)

```bash
# Clone dan masuk ke direktori
git clone <repo-url>
cd skill-system

# Jalankan semua service
docker compose up -d

# Cek status
docker compose ps

# Lihat logs
docker compose logs -f skill-api
```

API akan tersedia di: **http://localhost:8000**

### Manual (Development)

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Jalankan Qdrant (via Docker)
docker run -d -p 6333:6333 qdrant/qdrant:v1.11.3

# 3. Jalankan aplikasi
python main.py
```

---

## 📚 API Endpoints

### 🔍 Semantic Search

```http
POST /api/v1/skills/search
Content-Type: application/json

{
  "query": "aktifkan anti gravitasi",
  "limit": 5,
  "score_threshold": 0.4
}
```

**Response:**
```json
{
  "success": true,
  "query": "aktifkan anti gravitasi",
  "results": [
    {
      "skill_name": "antigravity",
      "display_name": "Anti-Gravity",
      "score": 0.8234,
      "category": "physics",
      "description": "Skill untuk memanipulasi medan gravitasi..."
    }
  ],
  "total_found": 1,
  "search_time_ms": 12.5
}
```

---

### ⚡ Eksekusi Skill

```http
POST /api/v1/skills/execute
Content-Type: application/json

{
  "skill_name": "antigravity",
  "parameters": {
    "action": "enable"
  }
}
```

---

### 🧠 Smart Execute (Search + Execute)

```http
POST /api/v1/skills/smart-execute
Content-Type: application/json

{
  "query": "buka cakar dan ambil kotak merah",
  "parameters": {
    "action": "grab",
    "target": "red_box"
  }
}
```

---

### 📋 List Semua Skills

```http
GET /api/v1/skills
GET /api/v1/skills?category=physics
GET /api/v1/skills/{skill_name}
```

---

## 🛠️ Skills yang Tersedia

### 🌌 AntiGravity Skill

| Action | Deskripsi | Contoh Query |
|--------|-----------|--------------|
| `enable` | Aktifkan anti-gravitasi | "aktifkan anti gravitasi" |
| `disable` | Nonaktifkan anti-gravitasi | "matikan gravitasi" |
| `set_intensity` | Atur intensitas (0.0-1.0) | "kurangi gravitasi 30%" |
| `project_field` | Proyeksikan medan di area | "zero gravity radius 5m" |
| `levitate` | Buat objek melayang | "buat objek melayang" |

### 🦾 OpenClaw Skill

| Action | Deskripsi | Contoh Query |
|--------|-----------|--------------|
| `open` | Buka claw sepenuhnya | "buka cakar" |
| `close` | Tutup claw | "tutup claw" |
| `set_position` | Atur posisi bukaan | "buka claw 75%" |
| `grab` | Ambil objek | "ambil kotak merah" |
| `release` | Lepaskan objek | "lepaskan objek" |
| `scan` | Deteksi objek terdekat | "scan objek sekitar" |

---

## 🧩 Menambah Skill Baru

1. **Buat skill class** mewarisi `BaseSkill`:

```python
# skill_system/skills/myskill/skill.py
from skill_system.core.base_skill import BaseSkill, SkillMetadata, SkillResult

class MySkill(BaseSkill):
    _metadata = SkillMetadata(
        name="myskill",
        display_name="My Skill",
        description="Deskripsi lengkap skill...",
        short_description="Deskripsi singkat",
        category=SkillCategory.UTILITY,
        tags=["tag1", "tag2"],
        keywords=["keyword1", "keyword2"],
        examples=["contoh query 1", "example query 2"],
    )
    
    @property
    def metadata(self): return self._metadata
    
    async def execute(self, parameters):
        # Implementasi skill
        return self._success_result("Sukses!", data={"result": "value"})
```

2. **Daftarkan ke app.py**:

```python
from skill_system.skills.myskill import MySkill

_registry.register_all([
    AntiGravitySkill(),
    OpenClawSkill(),
    MySkill(),  # ← tambahkan di sini
])
```

3. Skill akan otomatis **di-index ke Qdrant** dan bisa ditemukan via **semantic search**!

---

## 🧪 Tests

```bash
# Jalankan semua tests
pytest tests/ -v

# Test dengan coverage
pytest tests/ -v --cov=skill_system

# Test spesifik
pytest tests/test_skills.py::TestAntiGravitySkill -v
pytest tests/test_skills.py::TestSemanticSearch -v
```

---

## 📁 Struktur Proyek

```
skill_system/
├── core/
│   ├── base_skill.py       # Abstract base class, SkillMetadata, SkillResult
│   └── skill_registry.py   # Singleton registry untuk semua skills
├── skills/
│   ├── antigravity/
│   │   └── skill.py        # AntiGravity Skill (5 actions)
│   └── openclaw/
│       └── skill.py        # OpenClaw Skill (6 actions)
├── search/
│   ├── vector_store.py     # Qdrant wrapper untuk vector storage
│   └── semantic_search.py  # Sentence Transformers + Qdrant search engine
├── api/
│   └── router.py           # FastAPI routes (8 endpoints)
├── config/
│   └── settings.py         # Pydantic Settings dari .env
└── app.py                  # FastAPI factory + lifespan manager

main.py                     # Entry point
docker-compose.yml          # Qdrant + API services
Dockerfile                  # Multi-stage build
requirements.txt            # Python dependencies
```

---

## 🔧 Konfigurasi Environment

| Variable | Default | Deskripsi |
|----------|---------|-----------|
| `QDRANT_HOST` | `localhost` | Host Qdrant |
| `QDRANT_PORT` | `6333` | Port Qdrant |
| `QDRANT_USE_MEMORY` | `false` | Mode in-memory (untuk testing) |
| `EMBEDDING_MODEL` | `all-MiniLM-L6-v2` | Model Sentence Transformers |
| `EMBEDDING_DIMENSION` | `384` | Dimensi vector |
| `SEARCH_SCORE_THRESHOLD` | `0.5` | Minimum similarity score |
| `DEBUG` | `false` | Mode debug (hot reload) |
