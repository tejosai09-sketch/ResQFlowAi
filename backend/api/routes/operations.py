"""Frontend-compatible operational API routes backed by SQLAlchemy."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from core.database import get_db
from core.security import get_current_user, require_roles
from models.entities import User
from repositories import operations_repo as repo
from services.operations_service import operations_service

router = APIRouter(
    prefix="/api", tags=["Operations"], dependencies=[Depends(get_current_user)]
)


@router.get("/dashboard/overview")
def get_dashboard_overview(db: Session = Depends(get_db)) -> dict:
    """Return KPI summary, active scenario, alerts, relief centres, closures, and routes."""
    return operations_service.get_dashboard_overview(db)


@router.get("/emergencies")
def list_emergencies(db: Session = Depends(get_db)) -> list[dict]:
    """Return emergency incidents."""
    items, _ = repo.list_incidents(db, limit=100, offset=0)
    return [
        {
            "id": i.id,
            "name": i.name,
            "type": i.incident_type,
            "severity": i.severity,
            "lat": i.lat,
            "lng": i.lng,
            "radius_meters": i.radius_meters,
            "affected_population": i.affected_population,
            "water_level_m": i.water_level_m,
            "status": i.status,
            "is_simulation": i.is_simulation,
        }
        for i in items
    ]


@router.get("/suppliers")
def list_suppliers(db: Session = Depends(get_db)) -> list[dict]:
    """Return regional relief warehouses/suppliers."""
    items, _ = repo.list_warehouses(db, limit=100, offset=0)
    return [
        {
            "id": w.id,
            "name": w.name,
            "category": w.category,
            "lat": w.lat,
            "lng": w.lng,
            "status": w.status,
            "reliability_score": w.reliability_score,
            "contact": w.contact,
            "is_simulation": w.is_simulation,
        }
        for w in items
    ]


@router.get("/inventory")
def list_inventory(db: Session = Depends(get_db)) -> list[dict]:
    """Return available relief supply inventory."""
    items, _ = repo.list_inventory(db, limit=100, offset=0)
    return [
        {
            "id": inv.id,
            "item": inv.item_name,
            "category": inv.category,
            "unit": inv.unit,
            "available": inv.available_qty,
            "allocated": inv.allocated_qty,
            "target": inv.target_qty,
            "supplier_id": inv.warehouse_id,
            "supplier_name": inv.warehouse.name if inv.warehouse else "",
            "status": inv.status,
        }
        for inv in items
    ]


@router.get("/vehicles")
def list_vehicles(db: Session = Depends(get_db)) -> list[dict]:
    """Return active and available fleet vehicles."""
    items, _ = repo.list_vehicles(db, limit=100, offset=0)
    return [
        {
            "id": v.id,
            "name": v.name,
            "type": v.vehicle_type,
            "capacity_kg": v.capacity_kg,
            "load_kg": v.load_kg,
            "lat": v.lat,
            "lng": v.lng,
            "speed_kmh": v.speed_kmh,
            "status": v.status,
            "assigned_delivery": v.assigned_delivery,
            "driver": v.driver_name,
        }
        for v in items
    ]


@router.get("/requests")
def list_requests(db: Session = Depends(get_db)) -> list[dict]:
    """Return relief requests with priorities and statuses."""
    items, _ = repo.list_requests(db, limit=100, offset=0)
    return [
        {
            "id": r.id,
            "location": r.location,
            "destination_id": r.destination_id,
            "priority": r.priority,
            "items": r.items_summary,
            "people_affected": r.people_affected,
            "status": r.status,
            "requested_at": r.requested_at,
        }
        for r in items
    ]


@router.get("/deliveries")
def list_deliveries(db: Session = Depends(get_db)) -> list[dict]:
    """Return active and completed delivery operations."""
    items, _ = repo.list_allocations(db, limit=100, offset=0)
    return [
        {
            "order_id": d.id,
            "destination": d.destination_name,
            "vehicle_id": d.vehicle_id,
            "vehicle_name": d.vehicle.name if d.vehicle else "Unassigned",
            "supplies": d.supplies_summary,
            "status": d.status,
            "eta": d.eta,
        }
        for d in items
    ]


@router.get("/agents/status")
def list_agents_status(db: Session = Depends(get_db)) -> list[dict]:
    """Return status and latest output for all six AI agents."""
    return [
        {
            "id": a.id,
            "name": a.name,
            "role": a.role,
            "status": a.status,
            "current_activity": a.current_activity,
            "last_execution": a.last_execution,
            "latest_output": a.latest_output,
            "health": a.health,
        }
        for a in repo.list_agent_statuses(db)
    ]


@router.get("/agents/logs")
def list_agents_logs(db: Session = Depends(get_db)) -> list[dict]:
    """Return chronological agent execution logs."""
    items, _ = repo.list_agent_logs(db, limit=25, offset=0)
    return [
        {
            "id": log.log_code,
            "timestamp": log.timestamp_label,
            "agent": log.agent_name,
            "level": log.level,
            "message": log.message,
        }
        for log in items
    ]


@router.post("/alerts/{alert_id}/acknowledge")
def acknowledge_alert(
    alert_id: str,
    user: User = Depends(require_roles("ADMIN", "COMMANDER", "OPERATOR")),
    db: Session = Depends(get_db),
) -> dict:
    """Acknowledge an emergency alert by ID."""
    return operations_service.acknowledge_alert(db, alert_id, user.email, user.id)


@router.post("/scenarios/{scenario_id}/select")
def select_scenario(
    scenario_id: str,
    user: User = Depends(require_roles("ADMIN", "COMMANDER", "OPERATOR")),
    db: Session = Depends(get_db),
) -> dict:
    """Switch the active simulated emergency scenario."""
    return operations_service.select_scenario(db, scenario_id, user.email, user.id)


@router.post("/simulation/step")
def run_simulation_step(
    user: User = Depends(require_roles("ADMIN", "COMMANDER", "OPERATOR")),
    db: Session = Depends(get_db),
) -> dict:
    """Advance the emergency simulation by one cycle and return updated overview."""
    return operations_service.run_simulation_step(db, user.email, user.id)
