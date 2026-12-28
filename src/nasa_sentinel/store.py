"""SQLite repository. One connection per operation keeps it thread safe."""
import sqlite3
from contextlib import contextmanager

from .domain import Asset

SCHEMA = """
CREATE TABLE IF NOT EXISTS assets(id TEXT PRIMARY KEY, name TEXT, lat REAL, lon REAL);
CREATE TABLE IF NOT EXISTS alerts(
  id INTEGER PRIMARY KEY, asset_id TEXT, event_id TEXT, title TEXT, category TEXT,
  severity TEXT, distance_km REAL, observed_at TEXT, acknowledged INTEGER DEFAULT 0,
  UNIQUE(asset_id, event_id));
"""


class Store:
    def __init__(self, path: str):
        self.path = path
        with self._db() as db:
            db.executescript(SCHEMA)

    @contextmanager
    def _db(self):
        db = sqlite3.connect(self.path, timeout=10)
        db.row_factory = sqlite3.Row
        try:
            with db:
                yield db
        finally:
            db.close()

    def save_asset(self, asset: Asset) -> None:
        with self._db() as db:
            db.execute("INSERT OR REPLACE INTO assets VALUES(?,?,?,?)",
                       (asset.id, asset.name, asset.lat, asset.lon))

    def assets(self) -> list[Asset]:
        with self._db() as db:
            return [Asset(**dict(r)) for r in db.execute("SELECT * FROM assets")]

    def upsert_alert(self, row: dict) -> None:
        """Idempotent. A warning that escalates to critical needs acknowledging again."""
        with self._db() as db:
            db.execute("""
              INSERT INTO alerts(asset_id,event_id,title,category,severity,distance_km,observed_at)
              VALUES(:asset_id,:event_id,:title,:category,:severity,:distance_km,:observed_at)
              ON CONFLICT(asset_id,event_id) DO UPDATE SET
                acknowledged = CASE WHEN excluded.severity='critical' AND severity='warning'
                               THEN 0 ELSE acknowledged END,
                severity=excluded.severity, distance_km=excluded.distance_km,
                observed_at=excluded.observed_at""", row)

    def alerts(self) -> list[dict]:
        with self._db() as db:
            query = "SELECT * FROM alerts ORDER BY acknowledged, severity, distance_km"
            return [dict(r) for r in db.execute(query)]

    def acknowledge(self, alert_id: int) -> bool:
        with self._db() as db:
            query = "UPDATE alerts SET acknowledged=1 WHERE id=?"
            return db.execute(query, (alert_id,)).rowcount == 1
