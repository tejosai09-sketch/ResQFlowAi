"""Fleet Agent: monitors vehicle locations, capacities, and availability."""


class FleetAgent:
    agent_id = "fleet-agent"
    name = "Fleet Agent"

    def run(self, state: dict, tick: int) -> dict:
        vehicles = state.get("vehicles", [])
        en_route = 0
        available = 0
        for v in vehicles:
            if v.get("status") == "EN_ROUTE":
                en_route += 1
                v["lat"] = round(v["lat"] + (0.0012 if tick % 2 == 0 else -0.0008), 4)
                v["lng"] = round(v["lng"] + (0.0010 if tick % 2 == 1 else -0.0007), 4)
            elif v.get("status") == "AVAILABLE":
                available += 1

        return {
            "agent_id": self.agent_id,
            "status": "ACTIVE",
            "health": "SUCCESS",
            "current_activity": f"Tracking {len(vehicles)} vehicles ({en_route} en route, {available} available)",
            "latest_output": f"{available} standby units ready; {en_route} units transmitting live GPS.",
            "level": "INFO",
            "log_message": f"Fleet telemetry updated: {en_route} en route, {available} available for dispatch.",
        }
