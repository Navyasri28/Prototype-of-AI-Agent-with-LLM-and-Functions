"""
Weather Tool – fetches current weather from wttr.in (free, no API key).
"""

import requests

TOOL_DEF = {
    "name": "get_weather",
    "description": (
        "Get the current weather for a given city or location. "
        "Returns temperature, conditions, humidity, and wind info."
    ),
    "parameters": {
        "type": "object",
        "properties": {
            "location": {
                "type": "string",
                "description": "City name or location, e.g. 'London' or 'New York'"
            }
        },
        "required": ["location"],
    },
}


def execute(location: str) -> str:
    """Fetch weather data from wttr.in."""
    try:
        url = f"https://wttr.in/{location}?format=j1"
        resp = requests.get(url, timeout=10)
        resp.raise_for_status()
        data = resp.json()

        current = data.get("current_condition", [{}])[0]
        area = data.get("nearest_area", [{}])[0]

        city = area.get("areaName", [{}])[0].get("value", location)
        country = area.get("country", [{}])[0].get("value", "")
        temp_c = current.get("temp_C", "?")
        temp_f = current.get("temp_F", "?")
        desc = current.get("weatherDesc", [{}])[0].get("value", "Unknown")
        humidity = current.get("humidity", "?")
        wind_speed = current.get("windspeedKmph", "?")
        wind_dir = current.get("winddir16Point", "?")
        feels_like = current.get("FeelsLikeC", "?")

        return (
            f"📍 Weather in {city}, {country}\n"
            f"🌡️  Temperature: {temp_c}°C ({temp_f}°F)\n"
            f"🤔 Feels like: {feels_like}°C\n"
            f"☁️  Conditions: {desc}\n"
            f"💧 Humidity: {humidity}%\n"
            f"🌬️  Wind: {wind_speed} km/h {wind_dir}"
        )
    except Exception as exc:
        return f"Weather lookup error: {exc}"
