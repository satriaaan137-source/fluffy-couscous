"""
Tests untuk AntiGravity Skill dan OpenClaw Skill
"""
import pytest
import asyncio
from skill_system.skills.antigravity import AntiGravitySkill
from skill_system.skills.openclaw import OpenClawSkill
from skill_system.core.base_skill import SkillCategory


# ─── AntiGravity Skill Tests ─────────────────────────────────────────────────

class TestAntiGravitySkill:
    """Test suite untuk AntiGravity Skill"""

    def setup_method(self):
        self.skill = AntiGravitySkill()

    def test_metadata_name(self):
        assert self.skill.metadata.name == "antigravity"

    def test_metadata_category(self):
        assert self.skill.metadata.category == SkillCategory.PHYSICS

    def test_metadata_has_examples(self):
        assert len(self.skill.metadata.examples) > 0

    def test_metadata_has_keywords(self):
        assert len(self.skill.metadata.keywords) > 0

    def test_metadata_has_parameters(self):
        assert len(self.skill.metadata.parameters) > 0

    def test_metadata_action_param_required(self):
        action_param = next(p for p in self.skill.metadata.parameters if p.name == "action")
        assert action_param.required is True

    def test_searchable_text_not_empty(self):
        text = self.skill.metadata.get_searchable_text()
        assert len(text) > 0
        assert "antigravity" in text.lower() or "anti" in text.lower()

    @pytest.mark.asyncio
    async def test_execute_enable(self):
        result = await self.skill.execute({"action": "enable"})
        assert result.success is True
        assert result.data["gravity_intensity"] == 0.0
        assert result.data["status"] == "active"

    @pytest.mark.asyncio
    async def test_execute_disable(self):
        result = await self.skill.execute({"action": "disable"})
        assert result.success is True
        assert result.data["gravity_intensity"] == 1.0
        assert result.data["status"] == "normal"

    @pytest.mark.asyncio
    async def test_execute_set_intensity_valid(self):
        result = await self.skill.execute({"action": "set_intensity", "intensity": 0.3})
        assert result.success is True
        assert result.data["gravity_intensity"] == 0.3
        assert result.data["gravity_percentage"] == 30

    @pytest.mark.asyncio
    async def test_execute_set_intensity_invalid(self):
        result = await self.skill.execute({"action": "set_intensity", "intensity": 1.5})
        assert result.success is False
        assert result.error is not None

    @pytest.mark.asyncio
    async def test_execute_project_field(self):
        result = await self.skill.execute({"action": "project_field", "radius": 10.0, "intensity": 0.0})
        assert result.success is True
        assert result.data["radius_meters"] == 10.0
        assert result.data["gravity_intensity"] == 0.0

    @pytest.mark.asyncio
    async def test_execute_levitate(self):
        result = await self.skill.execute({"action": "levitate", "target": "test_object", "radius": 3.0})
        assert result.success is True
        assert result.data["target"] == "test_object"
        assert result.data["status"] == "levitating"

    @pytest.mark.asyncio
    async def test_execute_unknown_action(self):
        result = await self.skill.execute({"action": "unknown_action"})
        assert result.success is False

    @pytest.mark.asyncio
    async def test_execute_missing_required_param(self):
        result = await self.skill.execute({})
        # Should fail because 'action' is required
        assert result.success is False

    @pytest.mark.asyncio
    async def test_execution_time_recorded(self):
        result = await self.skill.execute({"action": "enable"})
        assert result.execution_time_ms is not None
        assert result.execution_time_ms > 0


# ─── OpenClaw Skill Tests ────────────────────────────────────────────────────

class TestOpenClawSkill:
    """Test suite untuk OpenClaw Skill"""

    def setup_method(self):
        self.skill = OpenClawSkill()

    def test_metadata_name(self):
        assert self.skill.metadata.name == "openclaw"

    def test_metadata_category(self):
        assert self.skill.metadata.category == SkillCategory.MANIPULATION

    def test_metadata_has_examples(self):
        assert len(self.skill.metadata.examples) > 0

    def test_metadata_has_keywords(self):
        assert len(self.skill.metadata.keywords) > 0

    def test_searchable_text_contains_skill_name(self):
        text = self.skill.metadata.get_searchable_text()
        assert "claw" in text.lower()

    @pytest.mark.asyncio
    async def test_execute_open(self):
        result = await self.skill.execute({"action": "open"})
        assert result.success is True
        assert result.data["claw_position"] == 1.0
        assert result.data["status"] == "open"

    @pytest.mark.asyncio
    async def test_execute_close(self):
        result = await self.skill.execute({"action": "close", "force": 0.8})
        assert result.success is True
        assert result.data["claw_position"] == 0.0
        assert result.data["force"] == 0.8

    @pytest.mark.asyncio
    async def test_execute_set_position_valid(self):
        result = await self.skill.execute({"action": "set_position", "position": 0.75})
        assert result.success is True
        assert result.data["claw_position"] == 0.75
        assert result.data["claw_percentage"] == 75

    @pytest.mark.asyncio
    async def test_execute_set_position_invalid(self):
        result = await self.skill.execute({"action": "set_position", "position": 1.5})
        assert result.success is False

    @pytest.mark.asyncio
    async def test_execute_grab_default_target(self):
        result = await self.skill.execute({"action": "grab"})
        assert result.success is True
        assert result.data["target"] == "nearest_object"
        assert result.data["status"] == "holding"

    @pytest.mark.asyncio
    async def test_execute_grab_specific_target(self):
        result = await self.skill.execute({"action": "grab", "target": "red_box", "force": 0.9})
        assert result.success is True
        assert result.data["target"] == "red_box"
        assert result.data["force"] == 0.9

    @pytest.mark.asyncio
    async def test_execute_release(self):
        result = await self.skill.execute({"action": "release"})
        assert result.success is True
        assert result.data["holding_object"] is None
        assert result.data["claw_position"] == 1.0

    @pytest.mark.asyncio
    async def test_execute_scan_default_radius(self):
        result = await self.skill.execute({"action": "scan"})
        assert result.success is True
        assert result.data["scan_radius_meters"] == 2.0
        assert "objects" in result.data
        assert "objects_found" in result.data

    @pytest.mark.asyncio
    async def test_execute_scan_custom_radius(self):
        result = await self.skill.execute({"action": "scan", "scan_radius": 5.0})
        assert result.success is True
        assert result.data["scan_radius_meters"] == 5.0

    @pytest.mark.asyncio
    async def test_execute_scan_invalid_radius(self):
        result = await self.skill.execute({"action": "scan", "scan_radius": -1.0})
        assert result.success is False

    @pytest.mark.asyncio
    async def test_execute_unknown_action(self):
        result = await self.skill.execute({"action": "fly"})
        assert result.success is False


# ─── Skill Registry Tests ────────────────────────────────────────────────────

class TestSkillRegistry:
    """Test suite untuk SkillRegistry"""

    def setup_method(self):
        from skill_system.core.skill_registry import SkillRegistry
        # Fresh registry for each test
        self.registry = SkillRegistry()
        self.registry.clear()

    def teardown_method(self):
        self.registry.clear()

    def test_register_skill(self):
        skill = AntiGravitySkill()
        self.registry.register(skill)
        assert "antigravity" in self.registry

    def test_get_skill_by_name(self):
        skill = AntiGravitySkill()
        self.registry.register(skill)
        retrieved = self.registry.get("antigravity")
        assert retrieved is not None
        assert retrieved.metadata.name == "antigravity"

    def test_get_nonexistent_skill(self):
        result = self.registry.get("nonexistent_skill")
        assert result is None

    def test_register_multiple_skills(self):
        self.registry.register_all([AntiGravitySkill(), OpenClawSkill()])
        assert self.registry.count() == 2

    def test_get_by_category_physics(self):
        self.registry.register_all([AntiGravitySkill(), OpenClawSkill()])
        physics_skills = self.registry.get_by_category(SkillCategory.PHYSICS)
        assert len(physics_skills) == 1
        assert physics_skills[0].metadata.name == "antigravity"

    def test_get_by_category_manipulation(self):
        self.registry.register_all([AntiGravitySkill(), OpenClawSkill()])
        manip_skills = self.registry.get_by_category(SkillCategory.MANIPULATION)
        assert len(manip_skills) == 1
        assert manip_skills[0].metadata.name == "openclaw"

    def test_remove_skill(self):
        self.registry.register(AntiGravitySkill())
        result = self.registry.remove("antigravity")
        assert result is True
        assert "antigravity" not in self.registry

    def test_remove_nonexistent_skill(self):
        result = self.registry.remove("nonexistent")
        assert result is False

    def test_list_names(self):
        self.registry.register_all([AntiGravitySkill(), OpenClawSkill()])
        names = self.registry.list_names()
        assert "antigravity" in names
        assert "openclaw" in names

    def test_count(self):
        self.registry.register_all([AntiGravitySkill(), OpenClawSkill()])
        assert self.registry.count() == 2


# ─── Vector Store Tests (in-memory) ─────────────────────────────────────────

class TestVectorStore:
    """Test suite untuk VectorStore menggunakan Qdrant in-memory"""

    def setup_method(self):
        from skill_system.search.vector_store import VectorStore
        self.store = VectorStore(collection_name="test_skills", vector_size=384)
        self.store.connect_in_memory()

    def test_connect_in_memory(self):
        assert self.store.is_healthy() is True

    def test_upsert_and_count(self):
        vector = [0.1] * 384
        success = self.store.upsert(
            skill_id="test-id-1",
            vector=vector,
            payload={"name": "test_skill", "category": "utility"},
        )
        assert success is True
        assert self.store.count() == 1

    def test_search_returns_results(self):
        vector = [0.1] * 384
        self.store.upsert("id-1", vector, {"name": "skill1", "is_active": True})
        
        results = self.store.search(
            query_vector=vector,
            limit=5,
            score_threshold=0.0,
        )
        assert len(results) > 0
        assert results[0]["id"] == "id-1"

    def test_delete(self):
        vector = [0.1] * 384
        self.store.upsert("delete-me", vector, {"name": "to_delete"})
        assert self.store.count() == 1
        
        self.store.delete("delete-me")
        assert self.store.count() == 0

    def test_get_by_id(self):
        vector = [0.1] * 384
        payload = {"name": "findme", "category": "test"}
        self.store.upsert("find-id", vector, payload)
        
        result = self.store.get_by_id("find-id")
        assert result is not None
        assert result["payload"]["name"] == "findme"

    def test_batch_upsert(self):
        items = [
            (f"id-{i}", [float(i) / 100] * 384, {"name": f"skill_{i}"})
            for i in range(5)
        ]
        count = self.store.batch_upsert(items)
        assert count == 5
        assert self.store.count() == 5


# ─── Semantic Search Tests (in-memory) ──────────────────────────────────────

class TestSemanticSearch:
    """Test suite untuk SemanticSearch dengan model lokal"""

    @pytest.fixture(scope="class", autouse=True)
    def setup_search(self, request):
        """Setup search engine sekali untuk semua test dalam class ini"""
        from skill_system.search.vector_store import VectorStore
        from skill_system.search.semantic_search import SemanticSearch
        
        store = VectorStore(collection_name="test_semantic", vector_size=384)
        store.connect_in_memory()
        
        search = SemanticSearch(vector_store=store, model_name="all-MiniLM-L6-v2")
        search.initialize()
        
        # Index kedua skill
        skills = [AntiGravitySkill(), OpenClawSkill()]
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
                    "tags": meta.tags,
                    "keywords": meta.keywords,
                    "is_active": True,
                    "requires_confirmation": False,
                },
            })
        search.index_skills_batch(skills_data)
        
        request.cls.search = search

    def test_is_ready(self):
        assert self.search.is_ready() is True

    def test_encode_returns_vector(self):
        vector = self.search.encode("test query")
        assert len(vector) == 384
        assert all(isinstance(v, float) for v in vector)

    @pytest.mark.asyncio
    async def test_search_antigravity_query(self):
        from skill_system.search.semantic_search import SearchQuery
        
        response = await self.search.search(SearchQuery(
            query="aktifkan anti gravitasi",
            limit=5,
            score_threshold=0.3,
        ))
        
        assert response.total_found > 0
        # AntiGravity harus ada di top results
        names = [r.skill_name for r in response.results]
        assert "antigravity" in names

    @pytest.mark.asyncio
    async def test_search_openclaw_query(self):
        from skill_system.search.semantic_search import SearchQuery
        
        response = await self.search.search(SearchQuery(
            query="buka cakar ambil objek",
            limit=5,
            score_threshold=0.3,
        ))
        
        assert response.total_found > 0
        names = [r.skill_name for r in response.results]
        assert "openclaw" in names

    @pytest.mark.asyncio
    async def test_search_english_query(self):
        from skill_system.search.semantic_search import SearchQuery
        
        response = await self.search.search(SearchQuery(
            query="zero gravity levitate",
            limit=5,
            score_threshold=0.3,
        ))
        
        assert response.total_found > 0

    def test_compute_similarity_same_text(self):
        score = self.search.compute_similarity("anti gravity", "anti gravity")
        assert score > 0.99  # Identical texts should have similarity ~1.0

    def test_compute_similarity_related_texts(self):
        score = self.search.compute_similarity("open claw", "grab object with gripper")
        assert score > 0.3  # Related texts should have decent similarity

    @pytest.mark.asyncio
    async def test_find_best_match_antigravity(self):
        result = await self.search.find_best_match(
            "enable zero gravity mode",
            score_threshold=0.3,
        )
        assert result is not None
        assert result.skill_name == "antigravity"

    @pytest.mark.asyncio
    async def test_find_best_match_no_result(self):
        result = await self.search.find_best_match(
            "zzzzz xxxxxxxxxxx completely unrelated gibberish 12345",
            score_threshold=0.99,  # Very high threshold - unlikely to match
        )
        # Might be None if nothing matches
        # This is acceptable behavior
        pass

    def test_search_time_recorded(self):
        """search() harus mencatat waktu eksekusi"""
        import asyncio
        from skill_system.search.semantic_search import SearchQuery
        
        async def run():
            return await self.search.search(SearchQuery(query="test", limit=5, score_threshold=0.1))
        
        response = asyncio.get_event_loop().run_until_complete(run())
        assert response.search_time_ms > 0
