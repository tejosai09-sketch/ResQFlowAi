"""Isolated seed integrity checks for an empty demonstration database."""

import json

from sqlalchemy import create_engine, text
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from core.database import Base
from data.seed_db import seed_database
from core.errors import ConflictError
from models.entities import (
    CoordinatorDecision,
    AgentStatus,
    HumanApprovalRequest,
    InventoryItem,
    ReliefRequest,
    ResourceAllocation,
    RouteAssignment,
    User,
    Vehicle,
)
from agents.coordinator import CoordinatorAgent
from services.operations_service import OperationsService
import models.entities  # noqa: F401 - register all tables on Base.metadata


def test_seed_is_foreign_key_safe_and_idempotent(tmp_path):
    engine = create_engine(f"sqlite:///{tmp_path / 'seed.db'}")
    with engine.connect() as connection:
        connection.execute(text("PRAGMA foreign_keys=ON"))
    Base.metadata.create_all(engine)

    with Session(engine) as db:
        seed_database(db)
        db.commit()
        counts_after_first_seed = {
            table: db.scalar(text(f"SELECT COUNT(*) FROM {table}"))
            for table in ("roles", "users", "scenarios", "emergency_incidents", "inventory_items")
        }
        seed_database(db)
        db.commit()
        counts_after_second_seed = {
            table: db.scalar(text(f"SELECT COUNT(*) FROM {table}"))
            for table in counts_after_first_seed
        }
        violations = db.execute(text("PRAGMA foreign_key_check")).all()

    engine.dispose()
    assert counts_after_first_seed == counts_after_second_seed
    assert all(count > 0 for count in counts_after_first_seed.values())
    assert violations == []


def test_dispatch_approval_updates_state_once(tmp_path):
    engine = create_engine(f"sqlite:///{tmp_path / 'approval.db'}")
    Base.metadata.create_all(engine)
    service = OperationsService()

    with Session(engine) as db:
        seed_database(db)
        db.commit()
        commander = db.scalar(select(User).where(User.email == "commander@resqflow.ai"))
        vehicle = db.get(Vehicle, "VEH-104")
        request = db.get(ReliefRequest, "REQ-505")
        approval = db.get(HumanApprovalRequest, "APR-001")

        reviewed = service.approve_or_reject_request(
            db, approval.id, True, commander.id, commander.email, "Test approval"
        )
        db.commit()
        assert reviewed.status == "APPROVED"
        assert vehicle.status == "EN_ROUTE"
        assert request.status == "IN_PROGRESS"
        allocation_count = db.scalar(
            select(func.count()).select_from(ResourceAllocation).where(
                ResourceAllocation.vehicle_id == vehicle.id,
                ResourceAllocation.status == "IN_TRANSIT",
            )
        )
        assert allocation_count == 2
        water = db.get(InventoryItem, "INV-01")
        medical_kits = db.get(InventoryItem, "INV-03")
        assert water.available_qty == 46_500 and water.allocated_qty == 20_200
        assert medical_kits.available_qty == 1_730 and medical_kits.allocated_qty == 1_040

        try:
            service.approve_or_reject_request(
                db, approval.id, True, commander.id, commander.email, "Duplicate"
            )
        except ConflictError:
            pass
        else:
            raise AssertionError("A reviewed approval must not be applied twice")

    engine.dispose()


def test_agent_cycle_builds_recommendation_for_human_review(tmp_path, monkeypatch):
    engine = create_engine(f"sqlite:///{tmp_path / 'cycle.db'}")
    Base.metadata.create_all(engine)
    coordinator = CoordinatorAgent()
    monkeypatch.setattr(
        coordinator._weather._client,
        "get_current_weather",
        lambda: {
            "precipitation_mm": 4.0,
            "wind_speed_kmh": 12.0,
            "temperature_c": 27.0,
            "source": "offline-test",
        },
    )
    monkeypatch.setattr(
        coordinator._routing._mapping,
        "get_route_metrics",
        lambda *_args: {"source": "offline-test", "distance_km": 4.0, "duration_minutes": 12},
    )
    monkeypatch.setattr(
        coordinator._gemini,
        "generate_brief",
        lambda _prompt, fallback: (fallback, False),
    )

    with Session(engine) as db:
        seed_database(db)
        db.commit()
        result = coordinator.run_cycle_db(db, tick=2)
        db.commit()
        approval = db.get(HumanApprovalRequest, "APR-002")
        assert result["health"] == "SUCCESS"
        assert approval is not None and approval.status == "PENDING"
        payload = json.loads(approval.payload_json)
        assert payload["vehicle_id"] == "VEH-104"
        assert {line["inventory_item_id"] for line in payload["items"]} == {"INV-01", "INV-03"}
        decision = db.get(CoordinatorDecision, "DEC-002")
        assert "requires commander approval" in decision.recommended_action
        assert db.scalar(select(func.count()).select_from(ResourceAllocation)) == 6

        commander = db.scalar(select(User).where(User.email == "commander@resqflow.ai"))
        OperationsService().approve_or_reject_request(
            db, approval.id, True, commander.id, commander.email, "End-to-end demo review"
        )
        db.commit()
        assert approval.status == "APPROVED"
        assert db.get(Vehicle, "VEH-104").status == "EN_ROUTE"
        assert db.get(ReliefRequest, payload["request_id"]).status == "IN_PROGRESS"
        assert db.get(InventoryItem, "INV-01").available_qty == 46_500
        assert db.get(InventoryItem, "INV-03").available_qty == 1_730
        assert db.scalar(select(func.count()).select_from(RouteAssignment)) == 4
        assert db.scalar(select(func.count()).select_from(ResourceAllocation)) == 8

        def fail_weather(_state):
            raise RuntimeError("simulated specialist fault")

        monkeypatch.setattr(coordinator._weather, "run", fail_weather)
        partial_result = coordinator.run_cycle_db(db, tick=3)
        db.commit()
        assert partial_result["health"] == "SUCCESS"
        assert db.get(AgentStatus, "weather-agent").health == "DEGRADED"
        assert db.get(HumanApprovalRequest, "APR-003") is None

    engine.dispose()
