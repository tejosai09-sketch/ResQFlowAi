"""Enterprise CRUD, RBAC-protected, and paginated management routes."""

from datetime import datetime
import json
from uuid import uuid4
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from core.database import get_db
from core.errors import ConflictError, NotFoundError
from core.security import get_current_user, require_roles
from models.entities import (
    EmergencyIncident,
    InventoryItem,
    ReliefRequest,
    RescueTeam,
    ResourceAllocation,
    Route,
    RouteAssignment,
    Shelter,
    User,
    Vehicle,
    Warehouse,
)
from repositories import operations_repo as repo
from schemas.operations import (
    AllocationCreate,
    ApprovalDecisionRequest,
    IncidentCreate,
    IncidentStatusUpdate,
    InventoryCreate,
    InventoryUpdate,
    ReliefRequestCreate,
    RescueTeamCreate,
    RouteAssignmentCreate,
    RouteCreate,
    ShelterCreate,
    ShelterUpdate,
    VehicleCreate,
    VehicleUpdate,
    WarehouseCreate,
)
from services.operations_service import operations_service

router = APIRouter(
    prefix="/api", tags=["Management & CRUD"], dependencies=[Depends(get_current_user)]
)


def _gen_id(prefix: str) -> str:
    return f"{prefix}-{uuid4().hex[:6].upper()}"


# --- Incidents ---


@router.get("/incidents")
def list_incidents_paginated(
    status: str | None = None,
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
) -> dict:
    items, total = repo.list_incidents(db, status=status, limit=limit, offset=offset)
    return {
        "items": [
            {
                "id": i.id,
                "name": i.name,
                "incident_type": i.incident_type,
                "severity": i.severity,
                "status": i.status,
                "lat": i.lat,
                "lng": i.lng,
                "radius_meters": i.radius_meters,
                "affected_population": i.affected_population,
                "water_level_m": i.water_level_m,
            }
            for i in items
        ],
        "total": total,
        "limit": limit,
        "offset": offset,
    }


@router.post("/incidents", status_code=201)
def create_incident(
    payload: IncidentCreate,
    user: User = Depends(require_roles("ADMIN", "COMMANDER", "OPERATOR")),
    db: Session = Depends(get_db),
) -> dict:
    inc = operations_service.create_incident(db, payload.model_dump(), actor=user.email)
    return {"id": inc.id, "name": inc.name, "status": inc.status, "severity": inc.severity}


@router.patch("/incidents/{incident_id}/status")
def update_incident_status(
    incident_id: str,
    payload: IncidentStatusUpdate,
    user: User = Depends(require_roles("ADMIN", "COMMANDER", "OPERATOR")),
    db: Session = Depends(get_db),
) -> dict:
    inc = operations_service.update_incident_status(
        db,
        incident_id,
        payload.status,
        payload.severity,
        payload.note,
        payload.reported_by or user.email,
    )
    return {"id": inc.id, "status": inc.status, "severity": inc.severity}


@router.get("/incidents/{incident_id}/updates")
def get_incident_updates(incident_id: str, db: Session = Depends(get_db)) -> list[dict]:
    if not db.get(EmergencyIncident, incident_id):
        raise NotFoundError("Incident", incident_id)
    return [
        {
            "id": u.id,
            "incident_id": u.incident_id,
            "status": u.status,
            "severity": u.severity,
            "note": u.note,
            "reported_by": u.reported_by,
            "created_at": u.created_at.isoformat(),
        }
        for u in repo.list_incident_updates(db, incident_id)
    ]


@router.delete("/incidents/{incident_id}", status_code=204)
def delete_incident(
    incident_id: str,
    user: User = Depends(require_roles("ADMIN")),
    db: Session = Depends(get_db),
) -> None:
    inc = db.get(EmergencyIncident, incident_id)
    if not inc:
        raise NotFoundError("Incident", incident_id)
    db.delete(inc)
    repo.add_audit_log(db, "INCIDENT_DELETED", "incident", incident_id, "", user.email, user.id)


# --- Warehouses & Inventory ---


@router.get("/warehouses")
def get_warehouses(
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
) -> dict:
    items, total = repo.list_warehouses(db, limit=limit, offset=offset)
    return {
        "items": [
            {
                "id": w.id,
                "name": w.name,
                "category": w.category,
                "lat": w.lat,
                "lng": w.lng,
                "status": w.status,
                "reliability_score": w.reliability_score,
            }
            for w in items
        ],
        "total": total,
        "limit": limit,
        "offset": offset,
    }


@router.post("/warehouses", status_code=201)
def create_warehouse(
    payload: WarehouseCreate,
    user: User = Depends(require_roles("ADMIN", "COMMANDER", "OPERATOR")),
    db: Session = Depends(get_db),
) -> dict:
    wh_id = payload.id or _gen_id("SUP")
    if db.get(Warehouse, wh_id):
        raise ConflictError(f"Warehouse '{wh_id}' already exists")
    wh = Warehouse(
        id=wh_id,
        name=payload.name,
        category=payload.category,
        lat=payload.lat,
        lng=payload.lng,
        status=payload.status,
        reliability_score=payload.reliability_score,
        contact=payload.contact,
    )
    db.add(wh)
    repo.add_audit_log(db, "WAREHOUSE_CREATED", "warehouse", wh_id, wh.name, user.email, user.id)
    return {"id": wh.id, "name": wh.name, "status": wh.status}


@router.post("/inventory/items", status_code=201)
def create_inventory_item(
    payload: InventoryCreate,
    user: User = Depends(require_roles("ADMIN", "COMMANDER", "OPERATOR")),
    db: Session = Depends(get_db),
) -> dict:
    if not db.get(Warehouse, payload.warehouse_id):
        raise NotFoundError("Warehouse", payload.warehouse_id)
    inv_id = payload.id or _gen_id("INV")
    if db.get(InventoryItem, inv_id):
        raise ConflictError(f"InventoryItem '{inv_id}' already exists")
    inv = InventoryItem(
        id=inv_id,
        warehouse_id=payload.warehouse_id,
        item_name=payload.item_name,
        category=payload.category,
        unit=payload.unit,
        available_qty=payload.available_qty,
        allocated_qty=payload.allocated_qty,
        target_qty=payload.target_qty,
    )
    db.add(inv)
    repo.add_audit_log(db, "INVENTORY_CREATED", "inventory", inv_id, inv.item_name, user.email, user.id)
    return {"id": inv.id, "item_name": inv.item_name, "available_qty": inv.available_qty}


@router.patch("/inventory/items/{item_id}")
def update_inventory_item(
    item_id: str,
    payload: InventoryUpdate,
    user: User = Depends(require_roles("ADMIN", "COMMANDER", "OPERATOR")),
    db: Session = Depends(get_db),
) -> dict:
    inv = db.get(InventoryItem, item_id)
    if not inv:
        raise NotFoundError("InventoryItem", item_id)
    for field, val in payload.model_dump(exclude_none=True).items():
        setattr(inv, field, val)
    repo.add_audit_log(db, "INVENTORY_UPDATED", "inventory", item_id, "", user.email, user.id)
    return {"id": inv.id, "available_qty": inv.available_qty, "status": inv.status}


# --- Vehicles ---


@router.post("/fleet", status_code=201)
def create_vehicle(
    payload: VehicleCreate,
    user: User = Depends(require_roles("ADMIN", "COMMANDER", "OPERATOR")),
    db: Session = Depends(get_db),
) -> dict:
    veh_id = payload.id or _gen_id("VEH")
    if db.get(Vehicle, veh_id):
        raise ConflictError(f"Vehicle '{veh_id}' already exists")
    veh = Vehicle(
        id=veh_id,
        name=payload.name,
        vehicle_type=payload.vehicle_type,
        warehouse_id=payload.warehouse_id,
        capacity_kg=payload.capacity_kg,
        load_kg=payload.load_kg,
        lat=payload.lat,
        lng=payload.lng,
        speed_kmh=payload.speed_kmh,
        status=payload.status,
        driver_name=payload.driver_name,
    )
    db.add(veh)
    repo.add_audit_log(db, "VEHICLE_CREATED", "vehicle", veh_id, veh.name, user.email, user.id)
    return {"id": veh.id, "name": veh.name, "status": veh.status}


@router.patch("/fleet/{vehicle_id}")
def update_vehicle(
    vehicle_id: str,
    payload: VehicleUpdate,
    user: User = Depends(require_roles("ADMIN", "COMMANDER", "OPERATOR")),
    db: Session = Depends(get_db),
) -> dict:
    veh = db.get(Vehicle, vehicle_id)
    if not veh:
        raise NotFoundError("Vehicle", vehicle_id)
    for field, val in payload.model_dump(exclude_none=True).items():
        setattr(veh, field, val)
    repo.add_audit_log(db, "VEHICLE_UPDATED", "vehicle", vehicle_id, veh.status, user.email, user.id)
    return {"id": veh.id, "status": veh.status, "load_kg": veh.load_kg}


# --- Shelters ---


@router.get("/shelters")
def get_shelters(
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
) -> dict:
    items, total = repo.list_shelters(db, limit=limit, offset=offset)
    return {
        "items": [
            {
                "id": s.id,
                "name": s.name,
                "lat": s.lat,
                "lng": s.lng,
                "capacity": s.capacity,
                "occupancy": s.occupancy,
                "status": s.status,
            }
            for s in items
        ],
        "total": total,
        "limit": limit,
        "offset": offset,
    }


@router.post("/shelters", status_code=201)
def create_shelter(
    payload: ShelterCreate,
    user: User = Depends(require_roles("ADMIN", "COMMANDER", "OPERATOR")),
    db: Session = Depends(get_db),
) -> dict:
    sh_id = payload.id or _gen_id("RC")
    if db.get(Shelter, sh_id):
        raise ConflictError(f"Shelter '{sh_id}' already exists")
    sh = Shelter(
        id=sh_id,
        name=payload.name,
        lat=payload.lat,
        lng=payload.lng,
        capacity=payload.capacity,
        occupancy=payload.occupancy,
        status=payload.status,
    )
    db.add(sh)
    repo.add_audit_log(db, "SHELTER_CREATED", "shelter", sh_id, sh.name, user.email, user.id)
    return {"id": sh.id, "name": sh.name, "capacity": sh.capacity}


@router.patch("/shelters/{shelter_id}")
def update_shelter(
    shelter_id: str,
    payload: ShelterUpdate,
    user: User = Depends(require_roles("ADMIN", "COMMANDER", "OPERATOR")),
    db: Session = Depends(get_db),
) -> dict:
    sh = db.get(Shelter, shelter_id)
    if not sh:
        raise NotFoundError("Shelter", shelter_id)
    for field, val in payload.model_dump(exclude_none=True).items():
        setattr(sh, field, val)
    repo.add_audit_log(db, "SHELTER_UPDATED", "shelter", shelter_id, "", user.email, user.id)
    return {"id": sh.id, "occupancy": sh.occupancy, "status": sh.status}


# --- Rescue Teams ---


@router.get("/rescue-teams")
def get_rescue_teams(
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
) -> dict:
    items, total = repo.list_rescue_teams(db, limit=limit, offset=offset)
    return {
        "items": [
            {
                "id": t.id,
                "name": t.name,
                "specialization": t.specialization,
                "member_count": t.member_count,
                "status": t.status,
                "assigned_incident_id": t.assigned_incident_id,
                "assigned_vehicle_id": t.assigned_vehicle_id,
            }
            for t in items
        ],
        "total": total,
        "limit": limit,
        "offset": offset,
    }


@router.post("/rescue-teams", status_code=201)
def create_rescue_team(
    payload: RescueTeamCreate,
    user: User = Depends(require_roles("ADMIN", "COMMANDER", "OPERATOR")),
    db: Session = Depends(get_db),
) -> dict:
    team_id = payload.id or _gen_id("TEAM")
    if db.get(RescueTeam, team_id):
        raise ConflictError(f"RescueTeam '{team_id}' already exists")
    team = RescueTeam(id=team_id, **payload.model_dump(exclude={"id"}))
    db.add(team)
    repo.add_audit_log(db, "TEAM_CREATED", "rescue_team", team_id, team.name, user.email, user.id)
    return {"id": team.id, "name": team.name, "status": team.status}


# --- Allocations, Requests & Routes ---


@router.post("/requests", status_code=201)
def create_relief_request(
    payload: ReliefRequestCreate,
    user: User = Depends(require_roles("ADMIN", "COMMANDER", "OPERATOR")),
    db: Session = Depends(get_db),
) -> dict:
    req_id = payload.id or _gen_id("REQ")
    if db.get(ReliefRequest, req_id):
        raise ConflictError(f"ReliefRequest '{req_id}' already exists")
    req = ReliefRequest(
        id=req_id,
        location=payload.location,
        destination_id=payload.destination_id,
        priority=payload.priority,
        items_summary=payload.items_summary,
        people_affected=payload.people_affected,
        status="PENDING",
        requested_at=datetime.now().strftime("%H:%M IST"),
    )
    db.add(req)
    repo.add_audit_log(db, "REQUEST_CREATED", "relief_request", req_id, req.location, user.email, user.id)
    return {"id": req.id, "location": req.location, "status": req.status}


@router.post("/allocations", status_code=201)
def create_allocation(
    payload: AllocationCreate,
    user: User = Depends(require_roles("ADMIN", "COMMANDER", "OPERATOR")),
    db: Session = Depends(get_db),
) -> dict:
    alloc_id = payload.id or _gen_id("DLV")
    if db.get(ResourceAllocation, alloc_id):
        raise ConflictError(f"Allocation '{alloc_id}' already exists")
    alloc = ResourceAllocation(id=alloc_id, **payload.model_dump(exclude={"id"}))
    db.add(alloc)
    repo.add_audit_log(db, "ALLOCATION_CREATED", "allocation", alloc_id, alloc.destination_name, user.email, user.id)
    return {"id": alloc.id, "destination_name": alloc.destination_name, "status": alloc.status}


@router.get("/routes")
def get_routes(
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
) -> dict:
    items, total = repo.list_routes(db, limit=limit, offset=offset)
    return {
        "items": [
            {
                "id": r.id,
                "name": r.name,
                "status": r.status,
                "distance_km": r.distance_km,
                "eta_minutes": r.eta_minutes,
                "is_closure": r.is_closure,
                "coordinates": json.loads(r.coordinates_json or "[]"),
            }
            for r in items
        ],
        "total": total,
        "limit": limit,
        "offset": offset,
    }


@router.post("/routes", status_code=201)
def create_route(
    payload: RouteCreate,
    user: User = Depends(require_roles("ADMIN", "COMMANDER", "OPERATOR")),
    db: Session = Depends(get_db),
) -> dict:
    rte_id = payload.id or _gen_id("RTE")
    if db.get(Route, rte_id):
        raise ConflictError(f"Route '{rte_id}' already exists")
    rte = Route(
        id=rte_id,
        name=payload.name,
        status=payload.status,
        distance_km=payload.distance_km,
        eta_minutes=payload.eta_minutes,
        coordinates_json=json.dumps(payload.coordinates),
        is_closure=payload.is_closure,
        closure_reason=payload.closure_reason,
        severity=payload.severity,
    )
    db.add(rte)
    repo.add_audit_log(db, "ROUTE_CREATED", "route", rte_id, rte.name, user.email, user.id)
    return {"id": rte.id, "name": rte.name, "status": rte.status}


@router.post("/routes/assignments", status_code=201)
def assign_route(
    payload: RouteAssignmentCreate,
    user: User = Depends(require_roles("ADMIN", "COMMANDER", "OPERATOR")),
    db: Session = Depends(get_db),
) -> dict:
    if not db.get(Route, payload.route_id):
        raise NotFoundError("Route", payload.route_id)
    if not db.get(Vehicle, payload.vehicle_id):
        raise NotFoundError("Vehicle", payload.vehicle_id)
    ra = RouteAssignment(
        route_id=payload.route_id,
        vehicle_id=payload.vehicle_id,
        allocation_id=payload.allocation_id,
    )
    db.add(ra)
    db.flush()
    repo.add_audit_log(db, "ROUTE_ASSIGNED", "route_assignment", str(ra.id), f"{payload.route_id}->{payload.vehicle_id}", user.email, user.id)
    return {"id": ra.id, "route_id": ra.route_id, "vehicle_id": ra.vehicle_id}


# --- Weather, Decisions, Approvals, Audit Logs ---


@router.get("/weather/observations")
def get_weather_observations(
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
) -> dict:
    items, total = repo.list_weather_observations(db, limit=limit, offset=offset)
    return {
        "items": [
            {
                "id": w.id,
                "location_name": w.location_name,
                "precipitation_mm": w.precipitation_mm,
                "wind_speed_kmh": w.wind_speed_kmh,
                "temperature_c": w.temperature_c,
                "source": w.source,
                "observed_at": w.observed_at.isoformat(),
            }
            for w in items
        ],
        "total": total,
        "limit": limit,
        "offset": offset,
    }


@router.get("/decisions")
def get_coordinator_decisions(
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
) -> dict:
    items, total = repo.list_decisions(db, limit=limit, offset=offset)
    return {
        "items": [
            {
                "id": d.id,
                "tick": d.tick,
                "summary": d.summary,
                "recommended_action": d.recommended_action,
                "confidence_score": d.confidence_score,
                "used_llm": d.used_llm,
                "status": d.status,
                "created_at": d.created_at.isoformat(),
            }
            for d in items
        ],
        "total": total,
        "limit": limit,
        "offset": offset,
    }


@router.get("/approvals")
def get_human_approvals(
    status: str | None = None,
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
) -> dict:
    items, total = repo.list_approvals(db, status=status, limit=limit, offset=offset)
    return {
        "items": [
            {
                "id": a.id,
                "decision_id": a.decision_id,
                "title": a.title,
                "action_type": a.action_type,
                "status": a.status,
                "review_note": a.review_note,
                "created_at": a.created_at.isoformat(),
            }
            for a in items
        ],
        "total": total,
        "limit": limit,
        "offset": offset,
    }


@router.post("/approvals/{approval_id}/approve")
def approve_action(
    approval_id: str,
    payload: ApprovalDecisionRequest,
    user: User = Depends(require_roles("ADMIN", "COMMANDER")),
    db: Session = Depends(get_db),
) -> dict:
    req = operations_service.approve_or_reject_request(
        db, approval_id, approve=True, user_id=user.id, actor=user.email, note=payload.note
    )
    return {"id": req.id, "status": req.status, "review_note": req.review_note}


@router.post("/approvals/{approval_id}/reject")
def reject_action(
    approval_id: str,
    payload: ApprovalDecisionRequest,
    user: User = Depends(require_roles("ADMIN", "COMMANDER")),
    db: Session = Depends(get_db),
) -> dict:
    req = operations_service.approve_or_reject_request(
        db, approval_id, approve=False, user_id=user.id, actor=user.email, note=payload.note
    )
    return {"id": req.id, "status": req.status, "review_note": req.review_note}


@router.get("/audit-logs")
def get_audit_logs(
    limit: int = Query(default=25, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    _user: User = Depends(require_roles("ADMIN", "COMMANDER")),
    db: Session = Depends(get_db),
) -> dict:
    items, total = repo.list_audit_logs(db, limit=limit, offset=offset)
    return {
        "items": [
            {
                "id": a.id,
                "actor": a.actor,
                "action": a.action,
                "resource_type": a.resource_type,
                "resource_id": a.resource_id,
                "details": a.details,
                "created_at": a.created_at.isoformat(),
            }
            for a in items
        ],
        "total": total,
        "limit": limit,
        "offset": offset,
    }
