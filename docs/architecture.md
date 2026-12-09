# ResQFlow AI — System Architecture

## 1. Architectural Principles

- **Separation of Concerns**: API routes (`backend/api/routes/`) handle HTTP transport and validation only; business logic resides in `backend/services/` and `backend/agents/`.
- **Deterministic Critical Math**: Capacity matching, distance/ETA calculations, and priority scoring use deterministic algorithms. LLMs (Gemini) are used for situational reasoning, anomaly summarization, and conflict explanation.
- **Human-in-the-Loop Dispatch**: Generated delivery plans are staged for operator review and require explicit human approval before dispatch.
- **Resilient External Integrations**: Open-Meteo, OSRM, and Gemini integrations live in `backend/integrations/` with timeouts, error handling, and deterministic fallbacks.
- **Dual Mode Support**: Supports live API data as well as clearly labeled simulated emergency scenarios.

## 2. Monorepo Module Responsibilities

### Frontend (`frontend/src/`)
- `pages/` & `layouts/`: Route-level views and command dashboard shell.
- `components/`: Domain-organized UI modules (`dashboard/`, `maps/`, `agents/`, `inventory/`, `fleet/`, `alerts/`, `common/`).
- `services/`: REST API client functions communicating with FastAPI.
- `context/` & `hooks/`: Shared client state and polling/data-fetching hooks.
- `utils/` & `constants/`: Formatting helpers, map markers, and status enums.

### Backend (`backend/`)
- `agents/`: Six specialized agents (`weather_agent.py`, `inventory_agent.py`, `fleet_agent.py`, `routing_agent.py`, `allocation_agent.py`, `coordinator.py`) exposing a consistent execution interface over a shared operational state.
- `integrations/`: External service clients (`weather.py` for Open-Meteo, `mapping.py` for OSRM/OSM, `gemini.py` for Gemini API).
- `api/`: FastAPI routers (`routes/`) and dependency injection (`dependencies.py`).
- `models/` & `schemas/`: SQLite/domain models and Pydantic request/response contracts.
- `services/`: Core deterministic domain services (inventory reservation, fleet state, event logging, scenario simulation).
- `core/`: Application configuration (`config.py`) and SQLite persistence (`database.py`).

## 3. Multi-Agent Coordination Flow

The `Coordinator Agent` executes agents in a logical dependency order and records every step in the operational event log:

1. **Weather Agent** -> Assesses hazard zones, rainfall/wind severity, and impacted regions.
2. **Inventory Agent** -> Queries regional depots for available essential supplies.
3. **Fleet Agent** -> Checks active vehicles, capacities, and readiness.
4. **Routing Agent** -> Evaluates safe corridors between depots and demand zones, avoiding weather-impacted or closed roads via OSRM.
5. **Allocation Agent** -> Deterministically pairs prioritized emergency requests with feasible inventory, vehicles, and safe routes.
6. **Coordinator Agent** -> Resolves resource conflicts, synthesizes a unified delivery plan (with Gemini-assisted briefing), and awaits human approval.

```
[Emergency Requests + Live/Simulated Data]
                  │
                  ▼
          Coordinator Agent
   ┌──────┬───────┼───────┬──────┐
   ▼      ▼       ▼       ▼      ▼
Weather Inventory Fleet Routing Allocation
   └──────┴───────┴───────┴──────┘
                  │
                  ▼
     Unified Plan + Event Log
                  │
                  ▼
     Human Operator Approval -> Dispatch
```
