import logging
import os
import time

from .eonet import fetch_open_events
from .service import sync
from .store import Store

log = logging.getLogger("nasa_sentinel.worker")


def main() -> None:
    logging.basicConfig(level=logging.INFO)
    store = Store(os.getenv("NASA_SENTINEL_DB", "nasa_sentinel.db"))
    while True:
        try:
            log.info("sync complete, matches=%s", sync(store, fetch_open_events()))
        except Exception:
            log.exception("sync failed, retrying next cycle")
        time.sleep(int(os.getenv("NASA_SENTINEL_INTERVAL_SECONDS", "900")))


if __name__ == "__main__":
    main()
