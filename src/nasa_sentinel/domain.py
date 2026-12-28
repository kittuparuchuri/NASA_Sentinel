"""Pure business rules. No I/O, so they are trivial to test."""
from dataclasses import dataclass
from math import asin, cos, radians, sin, sqrt

# Alert radius per hazard category, km. Policy, not science: tune per business.
RADIUS_KM = {"wildfires": 50, "severeStorms": 300, "volcanoes": 100, "floods": 75}


@dataclass(frozen=True)
class Asset:
    id: str
    name: str
    lat: float
    lon: float


@dataclass(frozen=True)
class Event:
    id: str
    title: str
    category: str
    points: tuple[tuple[float, float], ...]  # (lat, lon), latest geometry
    observed_at: str


def distance_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    p1, p2 = radians(lat1), radians(lat2)
    h = sin((p2 - p1) / 2) ** 2 + cos(p1) * cos(p2) * sin(radians(lon2 - lon1) / 2) ** 2
    return 2 * 6371 * asin(sqrt(h))


def assess(asset: Asset, event: Event) -> tuple[str, float] | None:
    """Severity and distance, or None when outside the alert radius."""
    radius = RADIUS_KM.get(event.category)
    if radius is None or not event.points:
        return None
    nearest = min(distance_km(asset.lat, asset.lon, *p) for p in event.points)
    if nearest > radius:
        return None
    return ("critical" if nearest <= radius / 3 else "warning"), round(nearest, 1)
