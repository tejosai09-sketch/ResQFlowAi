"""Idempotent database seeder migrating Hyderabad demo data into normalized tables."""

import json
from sqlalchemy import select
from sqlalchemy.orm import Session

from core.security import hash_password
from data.hyderabad_seed import get_initial_state
from models.entities import (
    AgentExecutionLog,
    AgentStatus,
    CoordinatorDecision,
    EmergencyAlert,
    EmergencyIncident,
    HumanApprovalRequest,
    IncidentUpdate,
    InventoryItem,
    ReliefRequest,
    RescueTeam,
    ResourceAllocation,
    Role,
    Route,
    RouteAssignment,
    Scenario,
    Shelter,
    SystemAuditLog,
    User,
    Vehicle,
    Warehouse,
    WeatherObservation,
)


def seed_database(db: Session) -> None:
    """Populate normalized tables if roles/scenarios are not yet seeded."""
    # Roles alone are not a reliable completion marker: an earlier interrupted
    # seed may have committed only part of the dataset.  Seed only into an
    # empty operational database and leave populated installations untouched.
    if db.scalar(select(Scenario.id).limit(1)) is not None:
        return

    # 1. Roles & Default Users
    roles = {
        "ADMIN": Role(name="ADMIN", description="Full system & user administration"),
        "COMMANDER": Role(
            name="COMMANDER", description="Approve/reject AI plans and manage operations"
        ),
        "OPERATOR": Role(
            name="OPERATOR", description="Manage incidents, inventory, fleet, and routes"
        ),
        "VIEWER": Role(name="VIEWER", description="Read-only situational awareness"),
    }
    db.add_all(roles.values())
    db.flush()

    db.add_all(
        [
            User(
                email="admin@resqflow.ai",
                full_name="System Administrator",
                password_hash=hash_password("ResQAdmin!2026"),
                role_id=roles["ADMIN"].id,
            ),
            User(
                email="commander@resqflow.ai",
                full_name="Cmdr. A. Rao",
                password_hash=hash_password("ResQCmd!2026"),
                role_id=roles["COMMANDER"].id,
            ),
            User(
                email="operator@resqflow.ai",
                full_name="Ops Duty Officer",
                password_hash=hash_password("ResQOps!2026"),
                role_id=roles["OPERATOR"].id,
            ),
        ]
    )
    db.flush()

    seed = get_initial_state()

    # 2. Scenarios
    for sc in seed["scenarios"]:
        db.add(
            Scenario(
                id=sc["id"],
                name=sc["name"],
                region=sc["region"],
                severity=sc["severity"],
                status=sc["status"],
                description=sc["description"],
                is_active_scenario=(sc["id"] == seed["active_scenario_id"]),
                simulation_tick=seed["simulation_tick"],
                is_simulation=sc["is_simulation"],
            )
        )
    db.flush()

    # 3. Incidents & Initial Updates
    for em in seed["emergencies"]:
        db.add(
            EmergencyIncident(
                id=em["id"],
                name=em["name"],
                incident_type=em["type"],
                severity=em["severity"],
                status=em["status"],
                lat=em["lat"],
                lng=em["lng"],
                radius_meters=em["radius_meters"],
                affected_population=em["affected_population"],
                water_level_m=em["water_level_m"],
                description=f"{em['type']} reported at {em['name']} (Sim)",
                is_simulation=em["is_simulation"],
            )
        )
    db.flush()
    for em in seed["emergencies"]:
        db.add(
            IncidentUpdate(
                incident_id=em["id"],
                status=em["status"],
                severity=em["severity"],
                note=f"Initial telemetry: water level +{em['water_level_m']}m.",
                reported_by="Weather Agent",
            )
        )

    # 4. Warehouses & Inventory
    for sup in seed["suppliers"]:
        db.add(
            Warehouse(
                id=sup["id"],
                name=sup["name"],
                category=sup["category"],
                lat=sup["lat"],
                lng=sup["lng"],
                status=sup["status"],
                reliability_score=sup["reliability_score"],
                contact=sup["contact"],
                is_simulation=sup["is_simulation"],
            )
        )
    db.flush()

    for inv in seed["inventory"]:
        db.add(
            InventoryItem(
                id=inv["id"],
                warehouse_id=inv["supplier_id"],
                item_name=inv["item"],
                category=inv["category"],
                unit=inv["unit"],
                available_qty=inv["available"],
                allocated_qty=inv["allocated"],
                target_qty=inv["target"],
                status=inv["status"],
            )
        )
    db.flush()

    # 5. Shelters & Vehicles
    for rc in seed["relief_centres"]:
        db.add(
            Shelter(
                id=rc["id"],
                name=rc["name"],
                lat=rc["lat"],
                lng=rc["lng"],
                capacity=rc["capacity"],
                occupancy=rc["occupancy"],
                status=rc["status"],
                is_simulation=rc["is_simulation"],
            )
        )

    for veh in seed["vehicles"]:
        db.add(
            Vehicle(
                id=veh["id"],
                name=veh["name"],
                vehicle_type=veh["type"],
                capacity_kg=veh["capacity_kg"],
                load_kg=veh["load_kg"],
                lat=veh["lat"],
                lng=veh["lng"],
                speed_kmh=veh["speed_kmh"],
                status=veh["status"],
                assigned_delivery=veh["assigned_delivery"],
                driver_name=veh["driver"],
            )
        )
    db.flush()

    # 6. Rescue Teams
    db.add_all(
        [
            RescueTeam(
                id="TEAM-01",
                name="NDRF Swift-Water Unit Alpha",
                specialization="Swift Water Rescue",
                member_count=12,
                status="DEPLOYED",
                assigned_incident_id="EMG-01",
                assigned_vehicle_id="VEH-102",
            ),
            RescueTeam(
                id="TEAM-02",
                name="Hyderabad Medical Trauma Squad",
                specialization="Emergency Medical",
                member_count=8,
                status="DEPLOYED",
                assigned_incident_id="EMG-03",
                assigned_vehicle_id="VEH-105",
            ),
            RescueTeam(
                id="TEAM-03",
                name="SDRF Logistics Escort Bravo",
                specialization="Heavy Relief Convoy",
                member_count=6,
                status="STANDBY",
                assigned_vehicle_id="VEH-104",
            ),
        ]
    )
    db.flush()

    # 7. Relief Requests & Resource Allocations (Deliveries)
    for req in seed["requests"]:
        db.add(
            ReliefRequest(
                id=req["id"],
                location=req["location"],
                destination_id=req["destination_id"],
                priority=req["priority"],
                items_summary=req["items"],
                people_affected=req["people_affected"],
                status=req["status"],
                requested_at=req["requested_at"],
            )
        )

    for dlv in seed["deliveries"]:
        db.add(
            ResourceAllocation(
                id=dlv["order_id"],
                vehicle_id=dlv["vehicle_id"],
                destination_name=dlv["destination"],
                supplies_summary=dlv["supplies"],
                quantity_allocated=1000,
                status=dlv["status"],
                eta=dlv["eta"],
            )
        )
    db.flush()

    # 8. Routes, Road Closures & Route Assignments
    for rc in seed["road_closures"]:
        db.add(
            Route(
                id=rc["id"],
                name=rc["name"],
                status="CLOSED",
                coordinates_json=json.dumps(rc["coordinates"]),
                is_closure=True,
                closure_reason=rc["reason"],
                severity=rc["severity"],
            )
        )

    for rte in seed["routes"]:
        db.add(
            Route(
                id=rte["id"],
                name=rte["name"],
                status=rte["status"],
                distance_km=rte["distance_km"],
                eta_minutes=rte["eta_minutes"],
                coordinates_json=json.dumps(rte["coordinates"]),
                is_closure=False,
            )
        )
        db.add(
            RouteAssignment(
                route_id=rte["id"],
                vehicle_id=rte["vehicle_id"],
                status=rte["status"],
            )
        )
    db.flush()

    # 9. Alerts, Agent Statuses, Agent Logs, Weather Observation, Coordinator Decision & Approval
    for alt in seed["alerts"]:
        db.add(
            EmergencyAlert(
                id=alt["id"],
                severity=alt["severity"],
                location=alt["location"],
                description=alt["description"],
                timestamp_label=alt["timestamp"],
                acknowledged=alt["acknowledged"],
            )
        )

    for ag in seed["agents"]:
        db.add(
            AgentStatus(
                id=ag["id"],
                name=ag["name"],
                role=ag["role"],
                status=ag["status"],
                current_activity=ag["current_activity"],
                last_execution=ag["last_execution"],
                latest_output=ag["latest_output"],
                health=ag["health"],
            )
        )

    for log in seed["agent_logs"]:
        db.add(
            AgentExecutionLog(
                log_code=log["id"],
                agent_id="coordinator-agent",
                agent_name=log["agent"],
                level=log["level"],
                message=log["message"],
                tick=1,
                timestamp_label=log["timestamp"],
            )
        )

    db.add(
        WeatherObservation(
            incident_id="EMG-01",
            location_name="Chaderghat Musi Basin",
            lat=17.3753,
            lng=78.4882,
            precipitation_mm=14.8,
            wind_speed_kmh=32.0,
            temperature_c=26.4,
            source="hyderabad-seed",
        )
    )

    decision = CoordinatorDecision(
        id="DEC-001",
        tick=1,
        summary="Unified plan #HYD-042 ready for Begum Bazaar Clinic (REQ-505).",
        recommended_action="Dispatch VEH-104 with 120 Medical Kits & 2,000L Water to Begum Bazaar Ward 14 Clinic.",
        confidence_score=0.94,
        used_llm=False,
        status="PROPOSED",
    )
    db.add(decision)
    db.flush()

    db.add(
        HumanApprovalRequest(
            id="APR-001",
            decision_id=decision.id,
            title="Approve Critical Dispatch for REQ-505 (Begum Bazaar)",
            action_type="DISPATCH_ALLOCATION",
            payload_json=json.dumps(
                {
                    "request_id": "REQ-505",
                    "vehicle_id": "VEH-104",
                    "destination": "Begum Bazaar Ward 14 Clinic",
                    "supplies": "120 Medical Kits, 2,000L Water",
                    "items": [
                        {"inventory_item_id": "INV-03", "quantity": 120, "label": "120 Medical Kits"},
                        {"inventory_item_id": "INV-01", "quantity": 2000, "label": "2,000L Drinking Water"},
                    ],
                }
            ),
            status="PENDING",
        )
    )

    db.add(
        SystemAuditLog(
            actor="system",
            action="DATABASE_SEEDED",
            resource_type="system",
            resource_id="hyderabad-init",
            details="Initialized normalized SQLite schema with Hyderabad flood simulation dataset.",
        )
    )
    db.commit()
