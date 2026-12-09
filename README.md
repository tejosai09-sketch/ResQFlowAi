# ResQFlow AI

**AI-Powered Emergency Response & Supply Chain Coordination Platform**

ResQFlow AI is an intelligent emergency logistics platform designed to coordinate essential supply distribution during floods, natural disasters, and major supply disruptions. It monitors weather conditions, tracks regional supplies and relief vehicles, evaluates delivery routes, prioritizes emergency requests, and coordinates operations through six specialized AI agents.

## Core System Modules

1. **Weather Monitoring & Disaster Intelligence** — Real-time weather and flood/hazard risk tracking via Open-Meteo with fallback support.
2. **Regional Supplier & Inventory Management** — Tracks essential relief supplies (water, food, medical kits, fuel, power) across regional depots.
3. **Vehicle Fleet Monitoring & Tracking** — Monitors relief vehicle locations, capacities, and availability.
4. **Intelligent Route Planning & Dynamic Re-routing** — Evaluates road networks via OSRM/OpenStreetMap, flags closures, and proposes detours.
5. **Emergency Demand & Resource Allocation** — Prioritizes incoming emergency requests and matches them deterministically to inventory and vehicles.
6. **Multi-Agent AI Coordination System** — Orchestrates six specialized agents over a shared operational state with an auditable event log.
7. **Emergency Operations Command Dashboard** — Unified React + Leaflet command center for operators.
8. **Analytics, Alerts & Delivery Monitoring** — Real-time KPIs, alerts, and human-in-the-loop dispatch approval.

## Six Specialized AI Agents

- **Weather Agent**: Monitors weather conditions and identifies potential disaster impacts.
- **Inventory Agent**: Identifies suppliers and checks available essential supplies.
- **Fleet Agent**: Monitors vehicle locations, capacities, and availability.
- **Routing Agent**: Evaluates routes, identifies known road closures, and proposes alternatives.
- **Allocation Agent**: Matches emergency requests with supplies and available vehicles.
- **Coordinator Agent**: Orchestrates all agents, resolves conflicts, and generates unified delivery plans requiring human approval before dispatch.

## Technology Stack

- **Frontend**: React, Vite, Tailwind CSS, React Router, Leaflet + OpenStreetMap, Recharts, Lucide React
- **Backend**: Python, FastAPI, Pydantic, SQLite
- **AI & External APIs**: Gemini API, Open-Meteo API, OSRM Routing API, OpenStreetMap

## Getting Started

### 1. Environment Setup

```bash
cp .env.example .env
```
Add your `GEMINI_API_KEY` in `.env` (optional fallback mode will be used when unavailable).

### 2. Backend

```bash
cd backend
python -m venv .venv
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

### 3. Frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend runs at `http://localhost:5173` and proxies `/api` requests to `http://localhost:8000`.

### Vercel deployment

`vercel.json` defines two Vercel Services: `backend` (FastAPI) and `frontend` (Vite). In Vercel, set the project framework to **Services** and the repository root directory to `.`. The `/api/(.*)` rewrite exposes the backend at `/api/*`; the final catch-all sends other paths to the frontend. The browser calls the same-origin `/api` URL, so this architecture does not need an internal service binding. The root `app.py` remains available as a single-service FastAPI entrypoint.

Before production deploy:

1. Provision a persistent PostgreSQL database (for example through a Vercel Marketplace storage integration) and set `DATABASE_URL` to its SQLAlchemy URL. `postgres://` and `postgresql://` values are normalized to the installed psycopg driver.
2. Set `APP_ENV=production` and a unique `AUTH_SECRET_KEY` of at least 32 characters. Set `GEMINI_API_KEY` only if live Gemini summaries are desired; fallback summaries work without it.
3. Deploy. Production startup intentionally rejects SQLite because Vercel function storage is not durable.

No Render service is required for the API. Persistent database hosting is still required. Vercel provides build and runtime logs for deployments.

### 4. Database and demo

The API creates the SQLite schema and seeds the Hyderabad demonstration dataset on startup. The database is stored at `backend/data/resqflow.db` by default. Seed records are simulation data; they are not live incident or weather reports. To exercise operations, sign in through the app, create an incident, run a coordination cycle, then review the proposed decision and use a commander/admin account to approve or reject it. The API also exposes its interactive documentation at `http://localhost:8000/docs`.

The seed process provides local demonstration accounts:

| Role | Email | Password |
| --- | --- | --- |
| Administrator | `admin@resqflow.ai` | `ResQAdmin!2026` |
| Commander | `commander@resqflow.ai` | `ResQCmd!2026` |
| Operator | `operator@resqflow.ai` | `ResQOps!2026` |

These fixed credentials are only for the local demonstration. Replace them and set a strong `AUTH_SECRET_KEY` before deploying outside a controlled demo environment.

### 5. Tests and build

From the repository root:

```bash
cd backend
pytest -q
cd ../frontend
npm run build
```

The backend tests use the local database for API integration coverage and a temporary SQLite database for seed integrity checks. Weather, route, and Gemini services are optional and are not required for the offline seed test.

## Documentation

- [Architecture Overview](docs/architecture.md)
- [API Documentation](docs/api-documentation.md)
- [System Architecture](ARCHITECTURE.md)
- [Judging Evidence](JUDGING_RUBRIC.md)
- [Implementation Status](IMPLEMENTATION_STATUS.md)
