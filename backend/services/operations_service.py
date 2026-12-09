"""Domain service layer backed by SQLAlchemy repositories."""

from datetime import datetime, timezone
import json
from uuid import uuid4
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from agents.coordinator import CoordinatorAgent
from core.errors import ConflictError, NotFoundError
from models.entities import (
    EmergencyAlert,
    EmergencyIncident,
    HumanApprovalRequest,
    IncidentUpdate,
    InventoryItem,
    InventoryItem,
    ReliefRequest,
    RescueTeam,
    ResourceAllocation,
    Route,
    RouteAssignment,
    Scenario,
    Shelter,
    Vehicle,
    Warehouse,
)
from repositories import operations_repo as repo


def _gen_id(prefix: str) -> str:
    return f"{prefix}-{uuid4().hex[:6].upper()}"


class OperationsService:
    """Orchestrates domain operations over SQLAlchemy sessions."""

    def __init__(self) -> None:
        self._coordinator = CoordinatorAgent()

    def get_dashboard_overview(self, db: Session) -> dict:
        scenarios = repo.list_scenarios(db)
        active_scenario = repo.get_active_scenario(db) or (scenarios[0] if scenarios else None)

        active_emergencies = int(
            db.scalar(
                select(func.count())
                .select_from(EmergencyIncident)
                .where(EmergencyIncident.status == "ACTIVE")
            )
            or 0
        )
        available_supplies = int(
            db.scalar(select(func.coalesce(func.sum(InventoryItem.available_qty), 0))) or 0
        )
        active_vehicles = int(
            db.scalar(
                select(func.count())
                .select_from(Vehicle)
                .where(Vehicle.status.in_(["EN_ROUTE", "LOADING", "AVAILABLE"]))
            )
            or 0
        )
        pending_requests = int(
            db.scalar(
                select(func.count())
                .select_from(ReliefRequest)
                .where(ReliefRequest.status == "PENDING")
            )
            or 0
        )
        deliveries_in_progress = int(
            db.scalar(
                select(func.count())
                .select_from(ResourceAllocation)
                .where(ResourceAllocation.status.in_(["IN_TRANSIT", "LOADING"]))
            )
            or 0
        )
        completed_deliveries = int(
            db.scalar(
                select(func.count())
                .select_from(ResourceAllocation)
                .where(ResourceAllocation.status == "DELIVERED")
            )
            or 0
        )

        alerts = repo.list_alerts(db)
        shelters, _ = repo.list_shelters(db, limit=100, offset=0)
        closures, _ = repo.list_routes(db, is_closure=True, limit=100, offset=0)
        routes, _ = repo.list_routes(db, is_closure=False, limit=100, offset=0)
        assignments = repo.list_route_assignments(db)
        route_vehicle_map = {a.route_id: a.vehicle_id for a in assignments}

        return {
            "scenario": (
                {
                    "id": active_scenario.id,
                    "name": active_scenario.name,
                    "region": active_scenario.region,
                    "severity": active_scenario.severity,
                    "status": active_scenario.status,
                    "description": active_scenario.description,
                    "is_simulation": active_scenario.is_simulation,
                }
                if active_scenario
                else None
            ),
            "simulation_tick": active_scenario.simulation_tick if active_scenario else 1,
            "last_updated": datetime.now(timezone.utc).isoformat(),
            "kpis": {
                "active_emergencies": active_emergencies,
                "available_relief_supplies": available_supplies,
                "active_vehicles": active_vehicles,
                "pending_relief_requests": pending_requests,
                "deliveries_in_progress": deliveries_in_progress,
                "completed_deliveries": completed_deliveries,
            },
            "alerts": [
                {
                    "id": a.id,
                    "severity": a.severity,
                    "location": a.location,
                    "description": a.description,
                    "timestamp": a.timestamp_label,
                    "acknowledged": a.acknowledged,
                }
                for a in alerts
            ],
            "relief_centres": [
                {
                    "id": s.id,
                    "name": s.name,
                    "lat": s.lat,
                    "lng": s.lng,
                    "capacity": s.capacity,
                    "occupancy": s.occupancy,
                    "status": s.status,
                    "is_simulation": s.is_simulation,
                }
                for s in shelters
            ],
            "road_closures": [
                {
                    "id": c.id,
                    "name": c.name,
                    "reason": c.closure_reason,
                    "severity": c.severity,
                    "coordinates": json.loads(c.coordinates_json or "[]"),
                }
                for c in closures
            ],
            "routes": [
                {
                    "id": r.id,
                    "vehicle_id": route_vehicle_map.get(r.id, "UNASSIGNED"),
                    "name": r.name,
                    "status": r.status,
                    "distance_km": r.distance_km,
                    "eta_minutes": r.eta_minutes,
                    "coordinates": json.loads(r.coordinates_json or "[]"),
                }
                for r in routes
            ],
            "scenarios": [
                {
                    "id": sc.id,
                    "name": sc.name,
                    "region": sc.region,
                    "severity": sc.severity,
                    "status": sc.status,
                    "description": sc.description,
                    "is_simulation": sc.is_simulation,
                }
                for sc in scenarios
            ],
        }

    def acknowledge_alert(
        self, db: Session, alert_id: str, actor: str = "operator", user_id: int | None = None
    ) -> dict:
        alert = db.get(EmergencyAlert, alert_id)
        if not alert:
            raise NotFoundError("Alert", alert_id)
        alert.acknowledged = True
        repo.add_audit_log(
            db,
            action="ALERT_ACKNOWLEDGED",
            resource_type="alert",
            resource_id=alert_id,
            details=f"Acknowledged alert at {alert.location}",
            actor=actor,
            user_id=user_id,
        )
        return {
            "id": alert.id,
            "severity": alert.severity,
            "location": alert.location,
            "description": alert.description,
            "timestamp": alert.timestamp_label,
            "acknowledged": alert.acknowledged,
        }

    def select_scenario(
        self, db: Session, scenario_id: str, actor: str = "operator", user_id: int | None = None
    ) -> dict:
        target = db.get(Scenario, scenario_id)
        if not target:
            raise NotFoundError("Scenario", scenario_id)
        for sc in repo.list_scenarios(db):
            sc.is_active_scenario = sc.id == scenario_id
            sc.status = "ACTIVE" if sc.id == scenario_id else "STANDBY"
        repo.add_audit_log(
            db,
            action="SCENARIO_SELECTED",
            resource_type="scenario",
            resource_id=scenario_id,
            details=f"Switched active scenario to {target.name}",
            actor=actor,
            user_id=user_id,
        )
        return {
            "id": target.id,
            "name": target.name,
            "region": target.region,
            "severity": target.severity,
            "status": target.status,
            "description": target.description,
            "is_simulation": target.is_simulation,
        }

    def run_simulation_step(
        self, db: Session, actor: str = "operator", user_id: int | None = None
    ) -> dict:
        active = repo.get_active_scenario(db)
        tick = (active.simulation_tick + 1) if active else 2
        if active:
            active.simulation_tick = tick
        self._coordinator.run_cycle_db(db, tick)
        repo.add_audit_log(
            db,
            action="SIMULATION_STEP",
            resource_type="coordinator",
            resource_id=f"TICK-{tick}",
            details=f"Executed 6-agent coordination cycle #{tick}",
            actor=actor,
            user_id=user_id,
        )
        db.flush()
        return self.get_dashboard_overview(db)

    # --- CRUD & Operational Services ---

    def create_incident(self, db: Session, payload: dict, actor: str = "operator") -> EmergencyIncident:
        inc_id = payload.get("id") or _gen_id("EMG")
        if db.get(EmergencyIncident, inc_id):
            raise ConflictError(f"Incident '{inc_id}' already exists")
        inc = EmergencyIncident(
            id=inc_id,
            name=payload["name"],
            incident_type=payload["incident_type"],
            severity=payload["severity"],
            status=payload["status"],
            lat=payload["lat"],
            lng=payload["lng"],
            radius_meters=payload["radius_meters"],
            affected_population=payload["affected_population"],
            water_level_m=payload["water_level_m"],
            description=payload["description"],
        )
        db.add(inc)
        db.add(
            IncidentUpdate(
                incident_id=inc_id,
                status=inc.status,
                severity=inc.severity,
                note="Incident registered in command system.",
                reported_by=actor,
            )
        )
        repo.add_audit_log(db, "INCIDENT_CREATED", "incident", inc_id, inc.name, actor)
        db.flush()
        return inc

    def update_incident_status(
        self, db: Session, incident_id: str, status: str, severity: str | None, note: str, reported_by: str
    ) -> EmergencyIncident:
        inc = db.get(EmergencyIncident, incident_id)
        if not inc:
            raise NotFoundError("Incident", incident_id)
        inc.status = status
        if severity:
            inc.severity = severity
        db.add(
            IncidentUpdate(
                incident_id=incident_id,
                status=inc.status,
                severity=inc.severity,
                note=note,
                reported_by=reported_by,
            )
        )
        repo.add_audit_log(
            db,
            "INCIDENT_UPDATED",
            "incident",
            incident_id,
            f"Status -> {status}: {note}",
            reported_by,
        )
        db.flush()
        return inc

    def approve_or_reject_request(
        self, db: Session, approval_id: str, approve: bool, user_id: int, actor: str, note: str
    ) -> HumanApprovalRequest:
        req = db.get(HumanApprovalRequest, approval_id)
        if not req:
            raise NotFoundError("ApprovalRequest", approval_id)
        if req.status != "PENDING":
            raise ConflictError(f"Approval '{approval_id}' is already {req.status}")

        if approve and req.action_type == "DISPATCH_ALLOCATION":
            data = json.loads(req.payload_json or "{}")
            vehicle_id = data.get("vehicle_id")
            vehicle = db.get(Vehicle, vehicle_id) if vehicle_id else None
            if vehicle_id and not vehicle:
                raise NotFoundError("Vehicle", vehicle_id)
            if vehicle and (vehicle.status != "AVAILABLE" or vehicle.assigned_delivery):
                raise ConflictError(f"Vehicle '{vehicle_id}' is no longer available")
            if vehicle and data.get("estimated_load_kg", 0) > vehicle.capacity_kg - vehicle.load_kg:
                raise ConflictError(f"Vehicle '{vehicle_id}' no longer has enough payload capacity")
            incident_id = data.get("incident_id")
            if incident_id and not db.get(EmergencyIncident, incident_id):
                raise NotFoundError("Incident", incident_id)
            route_id = data.get("route_id")
            route = db.get(Route, route_id) if route_id else None
            if route_id and not route:
                raise NotFoundError("Route", route_id)
            if route and (route.is_closure or route.status in {"CLOSED", "BLOCKED"}):
                raise ConflictError(f"Route '{route_id}' is no longer available")
            if data.get("request_id"):
                relief_request = db.get(ReliefRequest, data["request_id"])
                if not relief_request:
                    raise NotFoundError("ReliefRequest", data["request_id"])
                if relief_request.status != "PENDING":
                    raise ConflictError(
                        f"Relief request '{relief_request.id}' is no longer pending"
                    )

            item_lines = data.get("items", [])
            inventory_reservations: list[tuple[InventoryItem, int, str]] = []
            for line in item_lines:
                item_id = line.get("inventory_item_id")
                quantity = line.get("quantity")
                if not isinstance(quantity, int) or quantity <= 0:
                    raise ConflictError("Dispatch quantities must be positive whole numbers")
                item = db.get(InventoryItem, item_id)
                if not item:
                    raise NotFoundError("InventoryItem", item_id)
                if item.available_qty < quantity:
                    raise ConflictError(
                        f"Insufficient stock for '{item.item_name}': {item.available_qty} available"
                    )
                inventory_reservations.append(
                    (item, quantity, line.get("label") or f"{quantity} {item.item_name}")
                )

            allocations = []
            if inventory_reservations:
                for item, quantity, label in inventory_reservations:
                    allocations.append(
                        ResourceAllocation(
                            id=_gen_id("DLV"),
                            incident_id=incident_id,
                            inventory_item_id=item.id,
                            vehicle_id=vehicle_id,
                            destination_name=data.get("destination", "Field Sector"),
                            supplies_summary=label,
                            quantity_allocated=quantity,
                            status="IN_TRANSIT",
                            eta="28 mins",
                        )
                    )
                    item.available_qty -= quantity
                    item.allocated_qty += quantity
            else:
                allocations.append(
                    ResourceAllocation(
                        id=_gen_id("DLV"),
                        incident_id=incident_id,
                        vehicle_id=vehicle_id,
                        destination_name=data.get("destination", "Field Sector"),
                        supplies_summary=data.get("supplies", "Emergency Relief Kit"),
                        quantity_allocated=100,
                        status="IN_TRANSIT",
                        eta="28 mins",
                    )
                )
            db.add_all(allocations)
            db.flush()
            if route and vehicle:
                db.add(
                    RouteAssignment(
                        route_id=route.id,
                        vehicle_id=vehicle.id,
                        allocation_id=allocations[0].id,
                        status="ACTIVE",
                    )
                )
            if vehicle:
                vehicle.status = "EN_ROUTE"
                vehicle.assigned_delivery = allocations[0].id
            if data.get("request_id"):
                relief_request.status = "IN_PROGRESS"

        req.status = "APPROVED" if approve else "REJECTED"
        req.reviewed_by_user_id = user_id
        req.review_note = note
        req.reviewed_at = datetime.now(timezone.utc)

        repo.add_audit_log(
            db,
            f"APPROVAL_{req.status}",
            "human_approval",
            approval_id,
            note or f"{req.status} by {actor}",
            actor,
            user_id,
        )
        db.flush()
        return req


operations_service = OperationsService()
