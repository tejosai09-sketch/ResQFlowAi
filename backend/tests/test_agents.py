"""Deterministic unit coverage for specialist agent behavior and output contracts."""

from types import SimpleNamespace

import pytest
from pydantic import ValidationError

from agents.allocation_agent import AllocationAgent
from agents.fleet_agent import FleetAgent
from agents.inventory_agent import InventoryAgent
from agents.routing_agent import RoutingAgent
from agents.weather_agent import WeatherAgent
from integrations.gemini import GeminiClient
from schemas.agents import AgentOutput


def test_weather_agent_uses_supplied_telemetry(monkeypatch):
    agent = WeatherAgent()
    monkeypatch.setattr(
        agent._client,
        "get_current_weather",
        lambda: {
            "source": "offline-test",
            "precipitation_mm": 3.0,
            "rain_mm": 3.0,
            "wind_speed_kmh": 10.0,
            "temperature_c": 27.0,
        },
    )
    result = agent.run({"emergencies": [{"severity": "CRITICAL", "water_level_m": 1.4}]})
    assert result["observation"]["source"] == "offline-test"
    assert "1 critical" in result["latest_output"]


def test_inventory_agent_marks_low_stock():
    state = {"inventory": [{"id": "INV-1", "item": "Kits", "available": 20, "target": 100}], "suppliers": []}
    result = InventoryAgent().run(state)
    assert state["inventory"][0]["status"] == "LOW"
    assert result["level"] == "WARN"


def test_fleet_agent_updates_only_en_route_positions():
    state = {"vehicles": [
        {"id": "V1", "status": "EN_ROUTE", "lat": 17.0, "lng": 78.0},
        {"id": "V2", "status": "AVAILABLE", "lat": 17.2, "lng": 78.2},
    ]}
    result = FleetAgent().run(state, tick=2)
    assert state["vehicles"][0]["lat"] != 17.0
    assert state["vehicles"][1]["lat"] == 17.2
    assert "1 standby" in result["latest_output"]


def test_routing_agent_reports_fallback_when_no_live_corridor():
    agent = RoutingAgent()
    monkeypatch = pytest.MonkeyPatch()
    monkeypatch.setattr(agent._mapping, "get_route_metrics", lambda *_: {"source": "offline-test"})
    result = agent.run({"routes": [{"status": "REROUTED", "coordinates": [[17.0, 78.0], [17.1, 78.1]]}], "road_closures": [{"id": "C1"}]})
    monkeypatch.undo()
    assert "offline-test" in result["current_activity"]
    assert "1 flooded bridges" in result["latest_output"]


def test_allocation_agent_returns_stock_and_capacity_checked_plan():
    state = {
        "requests": [{"id": "R1", "location": "Ward 1", "destination_id": "E1", "priority": "CRITICAL", "status": "PENDING", "items": "Drinking Water (2,000L), Medical Kits (120)"}],
        "inventory": [
            {"id": "W", "item": "Drinking Water", "unit": "Liters", "available": 4000},
            {"id": "M", "item": "Medical Kits", "unit": "Kits", "available": 500},
        ],
        "vehicles": [{"id": "V1", "status": "AVAILABLE", "capacity_kg": 3000, "load_kg": 0}],
        "routes": [{"id": "RT1", "status": "ACTIVE"}],
    }
    result = AllocationAgent().run(state)
    recommendation = result["recommendations"][0]
    assert recommendation["vehicle_id"] == "V1"
    assert {line["inventory_item_id"] for line in recommendation["items"]} == {"W", "M"}
    validated = AgentOutput.model_validate(result)
    assert validated.recommendations[0].estimated_load_kg == 2120


def test_gemini_invalid_response_falls_back_without_leaking_error():
    client = GeminiClient()
    client._client = SimpleNamespace(models=SimpleNamespace(generate_content=lambda **_: SimpleNamespace(text=None)))
    assert client.generate_brief("prompt", "safe fallback") == ("safe fallback", False)
    with pytest.raises(ValidationError):
        AgentOutput.model_validate({"agent_id": "bad"})
