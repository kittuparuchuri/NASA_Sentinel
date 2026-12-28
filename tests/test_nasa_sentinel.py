from fastapi.testclient import TestClient

from nasa_sentinel.api import create_app
from nasa_sentinel.eonet import parse
from nasa_sentinel.store import Store

PAYLOAD = {"events": [{"id": "E1", "title": "Test fire", "categories": [{"id": "wildfires"}],
                       "geometry": [{"date": "2026-01-01", "coordinates": [-97.0, 33.0]}]}]}
AUTH = {"X-API-Key": "k"}


def client(tmp_path):
    return TestClient(create_app(Store(str(tmp_path / "db")), "k", lambda: parse(PAYLOAD)))


def test_requires_key(tmp_path):
    assert client(tmp_path).get("/alerts").status_code == 401


def test_sync_is_idempotent_and_ack_survives(tmp_path):
    api = client(tmp_path)
    api.put("/assets", headers=AUTH, json={"id": "s1", "name": "Store", "lat": 33.0, "lon": -97.0})
    api.post("/sync", headers=AUTH)
    alert = api.get("/alerts", headers=AUTH).json()[0]
    assert alert["severity"] == "critical"
    api.post(f"/alerts/{alert['id']}/ack", headers=AUTH)
    api.post("/sync", headers=AUTH)
    after = api.get("/alerts", headers=AUTH).json()
    assert len(after) == 1 and after[0]["acknowledged"] == 1


def test_polygon_coordinates_are_flattened():
    payload = {"events": [{**PAYLOAD["events"][0],
               "geometry": [{"date": "d", "coordinates": [[[1, 2], [3, 4]]]}]}]}
    assert parse(payload)[0].points == ((2.0, 1.0), (4.0, 3.0))
