"""
End-to-end test: upload → classify (mocked) → filter.
The AI classifier is mocked so no real API calls are made.
"""
import io
import sys
import os
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'app', 'backend'))

from database import Base, get_db
from main import app
import models  # noqa: F401

TEST_DB_URL = "sqlite://"
engine = create_engine(
    TEST_DB_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(bind=engine)

MOCK_ATTRS = {
    "description": "A floral summer dress with embroidered neckline captured at an artisan market.",
    "garment_type": "dress",
    "style": "bohemian",
    "material": "cotton",
    "color_palette": ["white", "blue"],
    "pattern": "floral",
    "season": "spring/summer",
    "occasion": "casual",
    "consumer_profile": "young adult",
    "trend_notes": "Artisan-inspired details trending.",
    "continent": "Asia",
    "country": "India",
    "city": "Jaipur",
    "ai_raw": {},
}


@pytest.fixture(autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client():
    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


class TestUploadClassifyFilter:
    def test_full_workflow(self, client):
        # ── 1. Upload ──────────────────────────────────────────────
        img_bytes = io.BytesIO(
            b"\xff\xd8\xff\xe0" + b"\x00" * 100  # minimal JPEG header stub
        )
        with patch("routers.images.classify_image", return_value=MOCK_ATTRS):
            resp = client.post(
                "/api/images",
                files={"file": ("dress.jpg", img_bytes, "image/jpeg")},
                data={"designer": "priya", "year": "2024", "month": "4"},
            )

        assert resp.status_code == 201, resp.text
        image = resp.json()
        image_id = image["id"]

        # ── 2. Verify AI attributes returned ─────────────────────
        assert image["garment_type"] == "dress"
        assert image["style"] == "bohemian"
        assert image["continent"] == "Asia"
        assert image["country"] == "India"
        assert image["designer"] == "priya"

        # ── 3. Add designer annotation ────────────────────────────
        patch_resp = client.patch(
            f"/api/images/{image_id}/annotations",
            json={
                "user_tags": ["summer", "artisan"],
                "user_notes": "Found at artisan market in Jaipur",
                "user_observations": "Great print quality",
            },
        )
        assert patch_resp.status_code == 200
        annotated = patch_resp.json()
        assert annotated["user_tags"] == ["summer", "artisan"]
        # AI field must still be present (not overwritten)
        assert annotated["garment_type"] == "dress"

        # ── 4. Filter by continent ────────────────────────────────
        filter_resp = client.get("/api/images?continent=Asia")
        assert filter_resp.status_code == 200
        filtered = filter_resp.json()
        assert len(filtered) == 1
        assert filtered[0]["id"] == image_id

        # ── 5. Full-text search matches annotation note ───────────
        search_resp = client.get("/api/search?q=artisan+market")
        assert search_resp.status_code == 200
        search_results = search_resp.json()
        assert any(r["id"] == image_id for r in search_results)

        # ── 6. Filter options populated ───────────────────────────
        opts_resp = client.get("/api/filters")
        opts = opts_resp.json()
        assert "dress" in opts["garment_types"]
        assert "Asia" in opts["continents"]
        assert "India" in opts["countries"]
