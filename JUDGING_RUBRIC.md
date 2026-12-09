# Hackathon Judging Evidence

| Parameter | Evidence in this repository | Current verification |
| --- | --- | --- |
| Code Quality | Layered FastAPI routes, schemas, repositories, services, SQLAlchemy models, and focused integrations. | Existing API tests and new isolated seed integrity test; results recorded in `IMPLEMENTATION_STATUS.md`. |
| Security | Backend-only Gemini configuration, ignored local `.env`, hashed passwords, signed expiring tokens, role dependencies on state-changing operations, parameterized ORM queries, and commander/admin approval checks. The frontend uses session-scoped bearer tokens. | Seed and approval service tests passed; the HTTP integration suite could not execute because the installed FastAPI `TestClient` stalls even against a minimal app. Production still needs deployment secrets. |
| Efficiency | Database aggregate queries for KPIs, deterministic allocation calculations, and configurable short external API timeouts/cache settings. | Offline tests do not require external services. |
| Testing | FastAPI integration checks cover health, API compatibility, login, RBAC, CRUD, approval, and audit visibility. Seed test checks repeatability and foreign-key consistency in a temporary SQLite database. | See executed results in `IMPLEMENTATION_STATUS.md`. |
| Accessibility | React semantic controls, labels, focus styles, and accessible status feedback are present in shared components and pages. | No automated browser accessibility audit is currently configured. |
| Alignment | Hyderabad-focused flood scenario, operational entities, six-agent coordination, route/inventory/fleet state, and human approval. | Local demonstration uses explicitly labeled simulation records and can run without external API availability. |
| Google Services | Gemini integration is available from the backend for concise coordinator synthesis, with deterministic fallback. | Requires `GEMINI_API_KEY`; service outages or missing key do not block offline operation. |

This evidence describes repository implementation. It does not represent certification, live-service availability, or a completed end-to-end browser test.
