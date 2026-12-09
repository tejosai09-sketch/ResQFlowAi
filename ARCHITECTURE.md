# ResQFlow AI Architecture

## System structure

- `frontend/` is a React single page command centre built with Vite. Its API client talks to FastAPI through the `/api` development proxy.
- `backend/` contains FastAPI routes, Pydantic schemas, SQLAlchemy models and repositories, domain services, six agent modules, and external service adapters.
- SQLite persists local demo records. Production deployments require a persistent PostgreSQL URL. Alembic migrations live in `backend/alembic/`; startup creates missing tables and inserts the Hyderabad demonstration dataset.
- Open-Meteo, OSRM, and Gemini are optional external integrations. Their adapters provide fallback behavior so the demonstration remains usable offline.
- Vercel Services mode routes browser requests under `/api/*` to the FastAPI service and sends the remaining paths to the Vite frontend. Browser API calls are same-origin, so no private service binding is needed.

## Data relationships

Users belong to roles. Incidents own incident updates and have optional weather observations and allocations. Warehouses own inventory items; vehicles can reference a warehouse. Rescue teams can reference an incident and vehicle. Allocations can reference an incident, shelter, inventory item, and vehicle. Route assignments reference routes and vehicles, with an optional allocation. Coordinator decisions own human approval requests; intelligence runs own agent execution steps and one response plan. Audit rows optionally reference the acting user.

## Six-agent cycle

The coordinator assembles current incidents, inventory, warehouses, vehicles, routes, and requests from the database. Weather, inventory, fleet, and routing agents inspect that shared state; the allocation agent derives deterministic recommendations from it. Gemini may summarize specialist findings, with a deterministic summary fallback. Recommendations require a commander or administrator approval before a dispatch record changes vehicle and request status. This approval gate is the authority boundary for consequential action.

## Emergency workflow

1. An authorized operator creates an incident through `POST /api/incidents`; the incident and initial update are persisted in one request transaction.
2. Operators read operational records and run `POST /api/simulation/step` to execute a coordination cycle.
3. Decisions and agent logs are exposed through the management APIs. Approval requests are reviewed by a commander or administrator.
4. Approval validates that the referenced vehicle and request are still available/pending and checks every requested inventory line before writing dispatch allocation rows, reserving stock, updating the vehicle/request, and adding an audit record in the same database transaction.
5. Dashboard, fleet, delivery, map, and audit APIs expose committed state for the frontend.

Dashboard read APIs are available to the signed-in command centre. All dashboard operations that change state and all management writes enforce role checks. Access tokens are held in the browser session and cleared when the API reports an expired session.

## External service use

Weather and routing integrations have short configurable timeouts and fallback data. Gemini is backend-only and is used for concise language synthesis, not inventory arithmetic, capacity checks, or other deterministic calculations. Simulation records are marked as such in the database and API responses.
