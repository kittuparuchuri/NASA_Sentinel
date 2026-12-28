import os
import secrets
from pathlib import Path

import requests
from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from .domain import Asset
from .eonet import fetch_open_events
from .service import sync
from .store import Store


class AssetIn(BaseModel):
    id: str = Field(min_length=1, max_length=50)
    name: str = Field(min_length=1, max_length=100)
    lat: float = Field(ge=-90, le=90)
    lon: float = Field(ge=-180, le=180)


def create_app(store: Store, api_key: str, fetch=fetch_open_events) -> FastAPI:
    app = FastAPI(title="NASA_Sentinel")

    def auth(x_api_key: str = Header("")):
        if not secrets.compare_digest(x_api_key.encode(), api_key.encode()):
            raise HTTPException(401, "Invalid API key")

    secured = [Depends(auth)]

    @app.get("/")
    def dashboard():
        return FileResponse(Path(__file__).parent / "static" / "index.html")

    @app.get("/health")
    def health():
        return {"status": "ok"}

    @app.put("/assets", dependencies=secured)
    def put_asset(body: AssetIn):
        store.save_asset(Asset(**body.model_dump()))
        return body

    @app.post("/sync", dependencies=secured)
    def run_sync():
        try:
            return {"matches": sync(store, fetch())}
        except (requests.RequestException, KeyError, ValueError) as exc:
            raise HTTPException(502, "NASA EONET unavailable") from exc

    @app.get("/alerts", dependencies=secured)
    def alerts():
        return store.alerts()

    @app.post("/alerts/{alert_id}/ack", dependencies=secured)
    def ack(alert_id: int):
        if not store.acknowledge(alert_id):
            raise HTTPException(404, "No such alert")
        return {"acknowledged": alert_id}

    return app


def build() -> FastAPI:
    key = os.environ["NASA_SENTINEL_API_KEY"]  # fail fast rather than run unprotected
    return create_app(Store(os.getenv("NASA_SENTINEL_DB", "nasa_sentinel.db")), key)
