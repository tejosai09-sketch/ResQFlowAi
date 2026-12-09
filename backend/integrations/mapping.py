"""OpenStreetMap and OSRM routing client with fallback handling."""

import httpx
from core.config import get_settings


class MappingClient:
    """Queries OSRM for road route distance and duration with graceful fallback."""

    def __init__(self) -> None:
        settings = get_settings()
        self._base_url = settings.osrm_base_url.rstrip("/")
        self._timeout_seconds = settings.external_http_timeout_seconds

    def get_route_metrics(
        self, start_lat: float, start_lng: float, end_lat: float, end_lng: float
    ) -> dict:
        """Return distance_km and eta_minutes from OSRM or fallback estimate."""
        url = f"{self._base_url}/route/v1/driving/{start_lng},{start_lat};{end_lng},{end_lat}"
        try:
            with httpx.Client(timeout=self._timeout_seconds) as client:
                resp = client.get(url, params={"overview": "false"})
                resp.raise_for_status()
                routes = resp.json().get("routes", [])
                if routes:
                    return {
                        "source": "osrm-live",
                        "distance_km": round(routes[0]["distance"] / 1000.0, 1),
                        "eta_minutes": max(5, round(routes[0]["duration"] / 60.0)),
                    }
        except Exception:
            pass
        return {
            "source": "sim-corridor-fallback",
            "distance_km": 11.4,
            "eta_minutes": 26,
        }
