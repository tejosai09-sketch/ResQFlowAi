"""Integration tests for ResQFlow AI backend models, RBAC, CRUD, and operations."""

from fastapi.testclient import TestClient
from main import app


def _get_token(client: TestClient, email: str, password: str) -> str:
    resp = client.post("/api/auth/token", json={"email": email, "password": password})
    assert resp.status_code == 200, resp.text
    return resp.json()["access_token"]


def test_health_and_frontend_compatibility():
    with TestClient(app) as client:
        operator_token = _get_token(client, "operator@resqflow.ai", "ResQOps!2026")
        headers = {"Authorization": f"Bearer {operator_token}"}
        health = client.get("/health")
        assert health.status_code == 200
        body = health.json()
        assert body["status"] == "ok"
        assert body["database"]["connected"] is True
        assert body["database"]["table_count"] >= 15

        for ep in (
            "/api/dashboard/overview",
            "/api/emergencies",
            "/api/suppliers",
            "/api/inventory",
            "/api/vehicles",
            "/api/requests",
            "/api/deliveries",
            "/api/agents/status",
            "/api/agents/logs",
        ):
            r = client.get(ep, headers=headers)
            assert r.status_code == 200, f"{ep} failed: {r.text}"

        overview = client.get("/api/dashboard/overview", headers=headers).json()
        assert overview["kpis"]["active_emergencies"] >= 1
        assert len(overview["relief_centres"]) >= 1


def test_auth_rbac_and_crud_workflows():
    with TestClient(app) as client:
        # Unauthenticated protected write -> 401
        r_unauth = client.post(
            "/api/incidents",
            json={
                "name": "Test Flood",
                "incident_type": "Flash Flood",
                "severity": "HIGH",
                "lat": 17.4,
                "lng": 78.5,
            },
        )
        assert r_unauth.status_code == 401

        op_token = _get_token(client, "operator@resqflow.ai", "ResQOps!2026")
        cmd_token = _get_token(client, "commander@resqflow.ai", "ResQCmd!2026")
        admin_token = _get_token(client, "admin@resqflow.ai", "ResQAdmin!2026")

        op_headers = {"Authorization": f"Bearer {op_token}"}
        cmd_headers = {"Authorization": f"Bearer {cmd_token}"}
        admin_headers = {"Authorization": f"Bearer {admin_token}"}

        # Operator cannot access ADMIN-only /api/users -> 403
        assert client.get("/api/users", headers=op_headers).status_code == 403
        assert client.get("/api/users", headers=admin_headers).status_code == 200

        # Operator creates an incident and updates its status
        inc_resp = client.post(
            "/api/incidents",
            headers=op_headers,
            json={
                "name": "Kukatpally Nala Overflow Test",
                "incident_type": "Stormwater Surge",
                "severity": "HIGH",
                "lat": 17.49,
                "lng": 78.40,
                "radius_meters": 800,
                "affected_population": 1200,
                "water_level_m": 1.1,
            },
        )
        assert inc_resp.status_code == 201, inc_resp.text
        inc_id = inc_resp.json()["id"]

        upd_resp = client.patch(
            f"/api/incidents/{inc_id}/status",
            headers=op_headers,
            json={"status": "MONITORING", "note": "Water receding", "reported_by": "Ops"},
        )
        assert upd_resp.status_code == 200
        assert upd_resp.json()["status"] == "MONITORING"

        updates = client.get(f"/api/incidents/{inc_id}/updates", headers=op_headers)
        assert updates.status_code == 200
        assert len(updates.json()) >= 2

        # Pagination check
        paged = client.get("/api/incidents?limit=2&offset=0", headers=op_headers).json()
        assert len(paged["items"]) == 2
        assert paged["total"] >= 6

        # Operator cannot approve human approval requests -> 403
        assert (
            client.post(
                "/api/approvals/APR-001/approve",
                headers=op_headers,
                json={"note": "Trying"},
            ).status_code
            == 403
        )

        # Commander approves APR-001 -> creates delivery & updates vehicle
        apr_list = client.get("/api/approvals?status=PENDING", headers=cmd_headers).json()
        if any(a["id"] == "APR-001" for a in apr_list["items"]):
            apr_resp = client.post(
                "/api/approvals/APR-001/approve",
                headers=cmd_headers,
                json={"note": "Approved for immediate dispatch"},
            )
            assert apr_resp.status_code == 200
            assert apr_resp.json()["status"] == "APPROVED"

        # Audit logs accessible to Commander/Admin
        audits = client.get("/api/audit-logs", headers=cmd_headers)
        assert audits.status_code == 200
        assert audits.json()["total"] >= 1

        # Clean up test incident (ADMIN only)
        assert client.delete(f"/api/incidents/{inc_id}", headers=op_headers).status_code == 403
        assert client.delete(f"/api/incidents/{inc_id}", headers=admin_headers).status_code == 204
