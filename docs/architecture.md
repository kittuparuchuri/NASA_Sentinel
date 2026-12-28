# Architecture
```mermaid
flowchart LR
  NASA[NASA EONET] --> eonet --> service
  service --> domain
  service --> store[(SQLite)]
  worker --> service
  api --> service
  dashboard --> api
  agent -->|read only| store
```
## Decisions
- `domain` has no I/O; `eonet` isolates the upstream schema.
- Alerts are unique per site and event, so syncs can safely repeat.
- SQLite until concurrency requires Postgres; `store` is the only module to change.
