# ResQFlow AI — API Documentation

Base URL: `http://localhost:8000`

## Health

### `GET /health`
Returns service health status.

**Response (`200 OK`)**
```json
{
  "status": "ok",
  "service": "resqflow-ai-backend"
}
```

## Planned Endpoint Groups

- `/api/weather` — Regional weather and hazard intelligence
- `/api/inventory` — Regional suppliers and essential stock levels
- `/api/fleet` — Relief vehicle locations, capacities, and status
- `/api/routes` — Route evaluation and dynamic re-routing
- `/api/requests` — Emergency supply requests and prioritization
- `/api/coordination` — Multi-agent orchestration runs, event logs, and dispatch approval
- `/api/scenarios` — Simulated disaster scenario controls
