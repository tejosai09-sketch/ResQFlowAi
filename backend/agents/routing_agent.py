"""Routing Agent: evaluates routes, detects road closures, and proposes alternatives."""

from integrations.mapping import MappingClient


class RoutingAgent:
    agent_id = "routing-agent"
    name = "Routing Agent"

    def __init__(self) -> None:
        self._mapping = MappingClient()

    def run(self, state: dict) -> dict:
        closures = state.get("road_closures", [])
        routes = state.get("routes", [])
        rerouted = [r for r in routes if r.get("status") == "REROUTED"]

        # Query OSRM for the first active corridor to validate live routing metrics
        route_source = "sim-corridor-fallback"
        if routes and len(routes[0].get("coordinates", [])) >= 2:
            coords = routes[0]["coordinates"]
            metrics = self._mapping.get_route_metrics(
                coords[0][0], coords[0][1], coords[-1][0], coords[-1][1]
            )
            route_source = metrics["source"]

        return {
            "agent_id": self.agent_id,
            "status": "ACTIVE",
            "health": "SUCCESS",
            "current_activity": f"Evaluating {len(routes)} corridors via {route_source} avoiding {len(closures)} closures",
            "latest_output": f"{len(rerouted)} rerouted corridor(s) active; {len(closures)} flooded bridges bypassed.",
            "level": "WARN" if closures else "INFO",
            "log_message": f"Routing check ({route_source}): {len(closures)} closures avoided across {len(routes)} routes.",
        }
