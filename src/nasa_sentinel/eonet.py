"""Anti-corruption layer for NASA EONET v3."""
import requests

from .domain import Event

URL = "https://eonet.gsfc.nasa.gov/api/v3/events"


def _points(coords) -> list[tuple[float, float]]:
    if coords and isinstance(coords[0], (int, float)):
        return [(float(coords[1]), float(coords[0]))]  # GeoJSON is lon, lat
    return [point for child in coords for point in _points(child)]


def parse(payload: dict) -> list[Event]:
    events = []
    for raw in payload["events"]:
        if not raw.get("geometry") or not raw.get("categories"):
            continue
        latest = max(raw["geometry"], key=lambda g: g["date"])
        events.append(Event(raw["id"], raw["title"], raw["categories"][0]["id"],
                            tuple(_points(latest["coordinates"])), latest["date"]))
    return events


def fetch_open_events() -> list[Event]:
    response = requests.get(URL, params={"status": "open"}, timeout=30)
    response.raise_for_status()
    return parse(response.json())
