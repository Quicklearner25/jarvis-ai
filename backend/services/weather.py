"""
JARVIS AI - Weather Service
Fetches weather data from OpenWeatherMap API.
"""

import os
import requests
from typing import Dict, Any, Optional


class WeatherService:
    """Handles weather data fetching and formatting."""

    def __init__(self):
        self.api_key = os.getenv("WEATHER_API_KEY", "demo_mode")
        self.base_url = "https://api.openweathermap.org/data/2.5"
        self.is_configured = self.api_key and self.api_key != "demo_mode"

    def get_weather(self, location: str = "Delhi") -> Dict[str, Any]:
        """
        Get current weather for a location.
        
        Args:
            location: City name (default: Delhi)
            
        Returns:
            Dict with weather data
        """
        if not self.is_configured:
            return self._demo_weather(location)

        try:
            params = {
                "q": location,
                "appid": self.api_key,
                "units": "metric"
            }
            response = requests.get(f"{self.base_url}/weather", params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                return {
                    "success": True,
                    "location": data.get("name", location),
                    "country": data.get("sys", {}).get("country", ""),
                    "temperature": round(data["main"]["temp"]),
                    "feels_like": round(data["main"]["feels_like"]),
                    "humidity": data["main"]["humidity"],
                    "description": data["weather"][0]["description"].title(),
                    "icon": data["weather"][0]["icon"],
                    "wind_speed": round(data["wind"]["speed"] * 3.6, 1),  # Convert m/s to km/h
                    "pressure": data["main"]["pressure"],
                    "temp_min": round(data["main"]["temp_min"]),
                    "temp_max": round(data["main"]["temp_max"]),
                }
            else:
                return {"success": False, "error": f"Could not fetch weather for {location}"}
                
        except Exception as e:
            return {"success": False, "error": str(e)}

    def format_weather(self, data: Dict[str, Any]) -> str:
        """Format weather data into a readable string."""
        if not data.get("success"):
            return f"⚠️ {data.get('error', 'Weather data unavailable')}"

        return (
            f"🌤️ **Weather in {data['location']}, {data['country']}**\n\n"
            f"🌡️ Temperature: **{data['temperature']}°C** (Feels like {data['feels_like']}°C)\n"
            f"📊 Min/Max: {data['temp_min']}°C / {data['temp_max']}°C\n"
            f"☁️ Condition: {data['description']}\n"
            f"💧 Humidity: {data['humidity']}%\n"
            f"💨 Wind: {data['wind_speed']} km/h\n"
            f"🔽 Pressure: {data['pressure']} hPa"
        )

    def _demo_weather(self, location: str) -> Dict[str, Any]:
        """Demo weather data when API key is not configured."""
        return {
            "success": True,
            "location": location.title(),
            "country": "IN",
            "temperature": 32,
            "feels_like": 35,
            "humidity": 65,
            "description": "Partly Cloudy",
            "icon": "02d",
            "wind_speed": 12.5,
            "pressure": 1013,
            "temp_min": 28,
            "temp_max": 36,
            "demo": True
        }
