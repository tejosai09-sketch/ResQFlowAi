"""Open-Meteo weather API client with fallback handling."""

import httpx
from core.config import get_settings


class WeatherClient:
    """Fetches current meteorological telemetry for Hyderabad from Open-Meteo."""

    def __init__(self) -> None:
        settings = get_settings()
        self._base_url = settings.open_meteo_base_url.rstrip("/")
        self._timeout_seconds = settings.external_http_timeout_seconds

    def get_current_weather(self, lat: float = 17.385, lng: float = 78.4867) -> dict:
        """Query Open-Meteo for current precipitation and wind speed; fall back if unreachable."""
        url = f"{self._base_url}/forecast"
        params = {
            "latitude": lat,
            "longitude": lng,
            "current": "precipitation,rain,wind_speed_10m,temperature_2m",
            "timezone": "Asia/Kolkata",
        }
        try:
            with httpx.Client(timeout=self._timeout_seconds) as client:
                resp = client.get(url, params=params)
                resp.raise_for_status()
                current = resp.json().get("current", {})
                return {
                    "source": "open-meteo-live",
                    "precipitation_mm": float(current.get("precipitation", 0.0)),
                    "rain_mm": float(current.get("rain", 0.0)),
                    "wind_speed_kmh": float(current.get("wind_speed_10m", 0.0)),
                    "temperature_c": float(current.get("temperature_2m", 28.0)),
                }
        except Exception:
            return {
                "source": "hyderabad-sim-fallback",
                "precipitation_mm": 14.8,
                "rain_mm": 14.8,
                "wind_speed_kmh": 32.0,
                "temperature_c": 26.4,
            }
