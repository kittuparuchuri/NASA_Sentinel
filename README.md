# NASA_Sentinel

Independent project, not affiliated with or endorsed by NASA.

Alerts a business when natural events from [NASA EONET](https://eonet.gsfc.nasa.gov/) come near its sites.

## Run
```bash
export NASA_SENTINEL_API_KEY=$(openssl rand -hex 16)
docker compose up --build        # API, dashboard on :8000, and sync worker
curl -X PUT localhost:8000/assets -H "X-API-Key: $NASA_SENTINEL_API_KEY" \
  -H 'Content-Type: application/json' -d '{"id":"dal","name":"Dallas DC","lat":32.78,"lon":-96.8}'
```
API docs are at `/docs`. Optional triage agent (billed Anthropic API):
`pip install -e ".[agent]"`, set `ANTHROPIC_API_KEY`, then `python -m nasa_sentinel.agent`.

## Limitations
- Not a life-safety system. EONET is not an emergency warning service and can lag.
- Distance uses event points or polygon vertices, so a site inside a large polygon can be missed.
- Single API key and SQLite: suitable for one team, not multi-tenant production.
- Closed events remain listed until acknowledged.
