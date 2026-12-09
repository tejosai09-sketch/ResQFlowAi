"""Coordinator Agent: orchestrates all agents, resolves conflicts, and builds delivery plans."""

from datetime import datetime
import json
from typing import Any, Callable
from sqlalchemy import select
from sqlalchemy.orm import Session

from agents.allocation_agent import AllocationAgent
from agents.fleet_agent import FleetAgent
from agents.inventory_agent import InventoryAgent
from agents.routing_agent import RoutingAgent
from agents.weather_agent import WeatherAgent
from core.config import get_settings
from integrations.gemini import GeminiClient
from models.entities import (
    AgentExecutionLog,
    AgentStatus,
    CoordinatorDecision,
    EmergencyIncident,
    HumanApprovalRequest,
    InventoryItem,
    ReliefRequest,
    Route,
    RouteAssignment,
    Vehicle,
    Warehouse,
    WeatherObservation,
)
from schemas.agents import AgentOutput


class CoordinatorAgent:
    agent_id = "coordinator-agent"
    name = "Coordinator Agent"

    def __init__(self) -> None:
        self._weather = WeatherAgent()
        self._inventory = InventoryAgent()
        self._fleet = FleetAgent()
        self._routing = RoutingAgent()
        self._allocation = AllocationAgent()
        self._gemini = GeminiClient()

    @staticmethod
    def _run_specialist(
        agent: Any, state: dict, *args: Any, retryable: bool = False
    ) -> dict:
        """Isolate specialist failures and retry only deterministic calculations."""
        settings = get_settings()
        attempts = min(3, max(1, settings.agent_max_attempts)) if retryable else 1
        for attempt in range(1, attempts + 1):
            try:
                return agent.run(state, *args)
            except Exception as exc:
                if attempt == attempts:
                    message = f"{agent.name} unavailable; other agents continued ({type(exc).__name__})."
                    return {
                        "agent_id": agent.agent_id,
                        "status": "DEGRADED",
                        "health": "DEGRADED",
                        "current_activity": "Specialist execution failed",
                        "latest_output": message,
                        "level": "WARN",
                        "log_message": message,
                    }

    def run_cycle_db(self, db: Session, tick: int) -> dict:
        """Execute all specialist agents against the live SQLAlchemy database."""
        now_label = datetime.now().strftime("%H:%M:%S IST")

        incidents = list(db.scalars(select(EmergencyIncident)).all())
        inventory_items = list(db.scalars(select(InventoryItem)).all())
        warehouses = list(db.scalars(select(Warehouse)).all())
        vehicles = list(db.scalars(select(Vehicle)).all())
        routes = list(db.scalars(select(Route)).all())
        requests = list(db.scalars(select(ReliefRequest)).all())

        # Build lightweight state dict for specialist agents
        state = {
            "emergencies": [
                {
                    "id": i.id,
                    "severity": i.severity,
                    "water_level_m": i.water_level_m,
                }
                for i in incidents
            ],
            "inventory": [
                {
                    "id": inv.id,
                    "item": inv.item_name,
                    "available": inv.available_qty,
                    "unit": inv.unit,
                    "target": inv.target_qty,
                    "status": inv.status,
                }
                for inv in inventory_items
            ],
            "suppliers": [{"id": w.id} for w in warehouses],
            "vehicles": [
                {
                    "id": v.id,
                    "status": v.status,
                    "capacity_kg": v.capacity_kg,
                    "load_kg": v.load_kg,
                    "lat": v.lat,
                    "lng": v.lng,
                }
                for v in vehicles
            ],
            "road_closures": [
                {"id": r.id} for r in routes if r.is_closure
            ],
            "routes": [
                {
                    "id": r.id,
                    "status": r.status,
                    "coordinates": json.loads(r.coordinates_json or "[]"),
                }
                for r in routes
                if not r.is_closure
            ],
            "requests": [
                {
                    "id": rq.id,
                    "location": rq.location,
                    "destination_id": rq.destination_id,
                    "items": rq.items_summary,
                    "priority": rq.priority,
                    "status": rq.status,
                }
                for rq in requests
            ],
        }

        raw_results = [
            self._run_specialist(self._weather, state),
            self._run_specialist(self._inventory, state, retryable=True),
            self._run_specialist(self._fleet, state, tick, retryable=True),
            self._run_specialist(self._routing, state),
            self._run_specialist(self._allocation, state, retryable=True),
        ]
        results = [
            AgentOutput.model_validate(result).model_dump(exclude_none=True)
            for result in raw_results
        ]

        # Persist updated vehicle positions & inventory statuses back to ORM
        veh_map = {v["id"]: v for v in state["vehicles"]}
        for v_row in vehicles:
            if v_row.id in veh_map:
                v_row.lat = veh_map[v_row.id]["lat"]
                v_row.lng = veh_map[v_row.id]["lng"]

        inv_map = {i["id"]: i for i in state["inventory"]}
        for i_row in inventory_items:
            if i_row.id in inv_map:
                i_row.status = inv_map[i_row.id]["status"]

        # Record weather observation
        weather_data = results[0].get("observation", {})
        db.add(
            WeatherObservation(
                incident_id=incidents[0].id if incidents else None,
                location_name="Hyderabad Metro Command",
                lat=17.385,
                lng=78.4867,
                precipitation_mm=weather_data.get("precipitation_mm", 0.0),
                wind_speed_kmh=weather_data.get("wind_speed_kmh", 0.0),
                temperature_c=weather_data.get("temperature_c", 26.0),
                source=weather_data.get("source", "agent-unavailable"),
            )
        )

        # Synthesize coordinator brief via Gemini (with deterministic fallback)
        fallback_brief = (
            f"Cycle #{tick}: {len(results)} specialist agents synchronized; "
            "delivery corridors and standby allocations verified."
        )
        prompt = (
            "You are the Coordinator Agent for ResQFlow AI in Hyderabad. "
            "Summarize the current operational cycle in 1 concise sentence (max 22 words): "
            + " | ".join(r["latest_output"] for r in results)
        )
        brief, used_gemini = self._gemini.generate_brief(prompt, fallback_brief)

        coord_result = {
            "agent_id": self.agent_id,
            "status": "ACTIVE",
            "health": "SUCCESS",
            "current_activity": (
                "Synthesizing multi-agent plan via Gemini"
                if used_gemini
                else "Synthesizing multi-agent plan (deterministic)"
            ),
            "latest_output": brief,
            "level": "INFO",
            "log_message": f"Cycle #{tick} ({'Gemini' if used_gemini else 'local'}): {brief}",
        }
        coord_result = AgentOutput.model_validate(coord_result).model_dump()
        all_results = results + [coord_result]

        # Update AgentStatus rows & append AgentExecutionLog rows
        result_map = {r["agent_id"]: r for r in all_results}
        for ag in db.scalars(select(AgentStatus)).all():
            res = result_map.get(ag.id)
            if res:
                ag.status = res["status"]
                ag.health = res["health"]
                ag.current_activity = res["current_activity"]
                ag.latest_output = res["latest_output"]
                ag.last_execution = now_label
                db.add(
                    AgentExecutionLog(
                        log_code=f"LOG-{110 + tick}-{ag.id[:3].upper()}",
                        agent_id=ag.id,
                        agent_name=ag.name,
                        level=res["level"],
                        message=res["log_message"],
                        tick=tick,
                        timestamp_label=now_label,
                    )
                )

        allocation_recommendations = next(
            (r.get("recommendations", []) for r in results if r["agent_id"] == "allocation-agent"),
            [],
        )
        recommendation = allocation_recommendations[0] if allocation_recommendations else None
        recommended_action = (
            f"Prepare {recommendation['vehicle_id']} to deliver {recommendation['supplies']} "
            f"to {recommendation['destination']} via {recommendation.get('route_id') or 'a verified corridor'}; "
            "requires commander approval."
            if recommendation
            else "No safe, stock-backed dispatch recommendation is available; maintain monitoring and request operator review."
        )
        decision_id = f"DEC-{tick:03d}"
        db.add(
            CoordinatorDecision(
                id=decision_id,
                tick=tick,
                summary=brief,
                recommended_action=recommended_action,
                confidence_score=0.92 if recommendation else 0.65,
                used_llm=used_gemini,
                status="PROPOSED",
            )
        )
        db.flush()
        if recommendation and db.get(HumanApprovalRequest, f"APR-{tick:03d}") is None:
            db.add(
                HumanApprovalRequest(
                    id=f"APR-{tick:03d}",
                    decision_id=decision_id,
                    title=f"Review dispatch for {recommendation['request_id']}",
                    action_type="DISPATCH_ALLOCATION",
                    payload_json=json.dumps(recommendation),
                    status="PENDING",
                )
            )
            db.flush()
        return coord_result
