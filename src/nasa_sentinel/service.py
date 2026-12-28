from .domain import assess
from .store import Store


def sync(store: Store, events) -> int:
    matches = 0
    assets = store.assets()
    for event in events:
        for asset in assets:
            if result := assess(asset, event):
                severity, distance = result
                store.upsert_alert({
                    "asset_id": asset.id, "event_id": event.id, "title": event.title,
                    "category": event.category, "severity": severity,
                    "distance_km": distance, "observed_at": event.observed_at})
                matches += 1
    return matches
