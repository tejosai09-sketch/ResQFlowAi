"""Weather Agent: monitors weather conditions and identifies disaster impacts."""

from integrations.weather import WeatherClient


class WeatherAgent:
    agent_id = "weather-agent"
    name = "Weather Agent"

    def __init__(self) -> None:
        self._client = WeatherClient()

    def run(self, state: dict) -> dict:
        weather = self._client.get_current_weather()
        critical_zones = [
            e for e in state.get("emergencies", []) if e.get("severity") == "CRITICAL"
        ]
        max_water = max(
            (e.get("water_level_m", 0.0) for e in state.get("emergencies", [])),
            default=0.0,
        )
        return {
            "agent_id": self.agent_id,
            "status": "ACTIVE",
            "health": "SUCCESS",
            "current_activity": (
                f"Polling {weather['source']} ({weather['precipitation_mm']}mm/h, "
                f"wind {weather['wind_speed_kmh']} km/h)"
            ),
            "latest_output": (
                f"{len(critical_zones)} critical flood zones active; peak Musi gauge +{max_water:.1f}m."
            ),
            "observation": {
                "precipitation_mm": weather["precipitation_mm"],
                "wind_speed_kmh": weather["wind_speed_kmh"],
                "temperature_c": weather["temperature_c"],
                "source": weather["source"],
            },
            "level": "ALERT" if critical_zones else "INFO",
            "log_message": (
                f"Weather telemetry ({weather['source']}): {weather['precipitation_mm']}mm precip, "
                f"{len(critical_zones)} critical zones monitored."
            ),
        }
