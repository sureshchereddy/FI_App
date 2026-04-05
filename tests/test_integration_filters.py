"""
Integration tests for filter and search endpoints.
Uses a real in-memory SQLite database — no mocking of the DB layer.
"""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'app', 'backend'))

from database import Base, get_db
from main import app
import models  # noqa: F401 – ensures tables are registered

TEST_DB_URL = "sqlite://"  # in-memory

engine = create_engine(
    TEST_DB_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(bind=engine)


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


def _seed(db, **kwargs):
    defaults = dict(
        filename="test.jpg",
        file_path="/uploads/test.jpg",
        designer="alice",
        garment_type="dress",
        style="formal",
        material="silk",
        color_palette=["red"],
        pattern="solid",
        season="fall/winter",
        occasion="evening",
        consumer_profile="young adult",
        trend_notes="",
        continent="Europe",
        country="France",
        city="Paris",
        year=2024,
        month=10,
        user_tags=[],
        user_notes="",
        user_observations="",
    )
    defaults.update(kwargs)
    img = models.GarmentImage(**defaults)
    db.add(img)
    db.commit()
    db.refresh(img)
    return img


class TestFilterBehavior:
    def test_filter_by_garment_type(self, client):
        db = TestingSessionLocal()
        _seed(db, garment_type="jacket")
        _seed(db, garment_type="dress")
        db.close()

        resp = client.get("/api/images?garment_type=jacket")
        assert resp.status_code == 200
        data = resp.json()
        assert all(img["garment_type"] == "jacket" for img in data)
        assert len(data) == 1

    def test_filter_by_location_continent(self, client):
        db = TestingSessionLocal()
        _seed(db, continent="Europe", country="France", city="Paris")
        _seed(db, continent="Asia", country="Japan", city="Tokyo")
        db.close()

        resp = client.get("/api/images?continent=Asia")
        assert resp.status_code == 200
        data = resp.json()
        assert len(data) == 1
        assert data[0]["country"] == "Japan"

    def test_filter_by_year(self, client):
        db = TestingSessionLocal()
        _seed(db, year=2023)
        _seed(db, year=2024)
        db.close()

        resp = client.get("/api/images?year=2023")
        assert resp.status_code == 200
        data = resp.json()
        assert len(data) == 1
        assert data[0]["year"] == 2023

    def test_filter_by_time_month(self, client):
        db = TestingSessionLocal()
        _seed(db, month=3)
        _seed(db, month=7)
        db.close()

        resp = client.get("/api/images?month=3")
        data = resp.json()
        assert len(data) == 1
        assert data[0]["month"] == 3

    def test_combined_filters(self, client):
        db = TestingSessionLocal()
        _seed(db, garment_type="dress", continent="Europe")
        _seed(db, garment_type="jacket", continent="Europe")
        _seed(db, garment_type="dress", continent="Asia")
        db.close()

        resp = client.get("/api/images?garment_type=dress&continent=Europe")
        data = resp.json()
        assert len(data) == 1

    def test_no_results_for_nonexistent_filter(self, client):
        db = TestingSessionLocal()
        _seed(db)
        db.close()

        resp = client.get("/api/images?garment_type=spacesuit")
        assert resp.json() == []

    def test_filter_options_dynamic(self, client):
        db = TestingSessionLocal()
        _seed(db, garment_type="blazer", continent="Europe")
        _seed(db, garment_type="skirt", continent="Asia")
        db.close()

        resp = client.get("/api/filters")
        assert resp.status_code == 200
        opts = resp.json()
        assert "blazer" in opts["garment_types"]
        assert "skirt" in opts["garment_types"]
        assert "Europe" in opts["continents"]
        assert "Asia" in opts["continents"]

    def test_search_by_description(self, client):
        db = TestingSessionLocal()
        _seed(db, description="embroidered neckline with floral detail")
        _seed(db, description="plain cotton t-shirt")
        db.close()

        resp = client.get("/api/search?q=embroidered+neckline")
        assert resp.status_code == 200
        data = resp.json()
        assert len(data) == 1
        assert "embroidered" in data[0]["description"]

    def test_search_by_user_notes(self, client):
        db = TestingSessionLocal()
        _seed(db, user_notes="artisan market find")
        _seed(db, user_notes="standard retail")
        db.close()

        resp = client.get("/api/search?q=artisan+market")
        data = resp.json()
        assert len(data) == 1
