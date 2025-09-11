import os
import sys
from pathlib import Path
import pytest

# Ajouter src au path
sys.path.append(str(Path(__file__).parent.parent / "src"))

from fastapi.testclient import TestClient
from api.main import app
from db.init_db import init_db
from ingestion.pipeline import IngestionPipeline


@pytest.fixture(scope="session", autouse=True)
def setup_db_and_data():
	# reset SQLite pour tests
	db_path = Path("data/turfrace.db")
	if db_path.exists():
		db_path.unlink()
	init_db()
	# ingestion stubs
	rows = IngestionPipeline().run(date="2024-01-15")
	assert rows >= 1
	yield


def get_client():
	return TestClient(app)


def test_get_races_db_filter_by_date():
	client = get_client()
	r = client.get("/api/v1/races", params={"date": "2024-01-15", "limit": 5})
	assert r.status_code == 200
	data = r.json()
	assert data["success"] is True
	assert data["count"] >= 1
	assert data["source"] in ["db", "collector"]


def test_get_races_filter_bet_type():
	client = get_client()
	r = client.get("/api/v1/races", params={"date": "2024-01-15", "bet_type": "quinte"})
	assert r.status_code == 200
	data = r.json()
	assert data["success"] is True
	# si db, on peut avoir 0 ou plus selon stubs et filtres
	assert "data" in data


def test_get_race_details_and_horses():
	client = get_client()
	# récupérer une course pour obtenir un race_id
	r = client.get("/api/v1/races", params={"date": "2024-01-15", "limit": 1})
	assert r.status_code == 200
	payload = r.json()
	assert payload["success"] is True
	assert payload["count"] >= 0
	if payload["count"] == 0:
		pytest.skip("Aucune course en DB")
	race_id = payload["data"][0]["race_id"]

	# détails
	rd = client.get(f"/api/v1/races/{race_id}")
	assert rd.status_code == 200
	assert rd.json()["success"] is True

	# partants
	rh = client.get(f"/api/v1/races/{race_id}/horses")
	assert rh.status_code == 200
	assert rh.json()["success"] is True