"""Allocation Agent: matches emergency requests with supplies and available vehicles."""

import re

PRIORITY_RANK = {"CRITICAL": 0, "HIGH": 1, "MEDIUM": 2, "LOW": 3}


class AllocationAgent:
    agent_id = "allocation-agent"
    name = "Allocation Agent"

    def run(self, state: dict) -> dict:
        requests = state.get("requests", [])
        pending = sorted(
            [r for r in requests if r.get("status") == "PENDING"],
            key=lambda r: PRIORITY_RANK.get(r.get("priority", "MEDIUM"), 9),
        )
        available_vehicles = sorted(
            [v for v in state.get("vehicles", []) if v.get("status") == "AVAILABLE"],
            key=lambda vehicle: vehicle.get("capacity_kg", 0) - vehicle.get("load_kg", 0),
            reverse=True,
        )
        top_req = pending[0]["id"] if pending else "None"
        recommendations = []
        inventory = state.get("inventory", [])
        routes = [r for r in state.get("routes", []) if r.get("status") not in {"CLOSED", "BLOCKED"}]
        if pending and available_vehicles:
            request = pending[0]
            requested_items = []
            total_estimated_kg = 0
            summary = request.get("items", "")
            for item in inventory:
                match = re.search(
                    rf"{re.escape(item['item'])}\s*\(([\d,]+)", summary, re.IGNORECASE
                )
                if not match:
                    continue
                quantity = int(match.group(1).replace(",", ""))
                if quantity <= 0 or item.get("available", 0) < quantity:
                    requested_items = []
                    break
                requested_items.append(
                    {
                        "inventory_item_id": item["id"],
                        "quantity": quantity,
                        "label": f"{quantity:,} {item['item']}",
                    }
                )
                unit = str(item.get("unit", "")).lower()
                total_estimated_kg += quantity if unit in {"liters", "kg"} else quantity * 1
            if requested_items:
                vehicle = next(
                    (
                        candidate
                        for candidate in available_vehicles
                        if candidate.get("capacity_kg", 0) - candidate.get("load_kg", 0)
                        >= total_estimated_kg
                    ),
                    None,
                )
                if vehicle:
                    recommendations.append(
                        {
                            "request_id": request["id"],
                            "destination": request.get("location", "Field Sector"),
                            "incident_id": request.get("destination_id"),
                            "vehicle_id": vehicle["id"],
                            "route_id": routes[0]["id"] if routes else None,
                            "items": requested_items,
                            "supplies": ", ".join(line["label"] for line in requested_items),
                            "estimated_load_kg": total_estimated_kg,
                        }
                    )
        return {
            "agent_id": self.agent_id,
            "status": "ACTIVE",
            "health": "SUCCESS",
            "current_activity": f"Scoring {len(pending)} pending request(s) against {len(available_vehicles)} standby unit(s)",
            "latest_output": f"Top priority queued: {top_req} ({len(pending)} pending, {len(available_vehicles)} vehicles ready).",
            "recommendations": recommendations,
            "level": "INFO",
            "log_message": f"Allocation queue: {len(pending)} pending requests; highest priority {top_req}.",
        }
