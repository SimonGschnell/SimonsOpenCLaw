#!/usr/bin/env python3
"""Vienna weather forecast fetcher using Open-Meteo API"""

import json
import urllib.request
from datetime import datetime
from zoneinfo import ZoneInfo

# WMO weather code to emoji + description mapping
WMO_CODES = {
    0: ("☀️", "Clear sky"),
    1: ("🌤️", "Mainly clear"),
    2: ("⛅", "Partly cloudy"),
    3: ("☁️", "Overcast"),
    45: ("🌫️", "Foggy"),
    48: ("🌫️", "Foggy"),
    51: ("🌦️", "Drizzle"),
    53: ("🌦️", "Drizzle"),
    55: ("🌦️", "Drizzle"),
    61: ("🌧️", "Rainy"),
    63: ("🌧️", "Rainy"),
    65: ("🌧️", "Heavy rain"),
    71: ("❄️", "Snowy"),
    73: ("❄️", "Snowy"),
    75: ("❄️", "Heavy snow"),
    80: ("🌦️", "Rain showers"),
    81: ("🌦️", "Rain showers"),
    82: ("🌦️", "Heavy rain showers"),
    95: ("⛈️", "Thunderstorm"),
    96: ("⛈️", "Thunderstorm with hail"),
    99: ("⛈️", "Thunderstorm with hail"),
}

def get_emoji_desc(code):
    """Get emoji and description for WMO code"""
    return WMO_CODES.get(code, ("❓", "Unknown"))

def fetch_weather():
    """Fetch weather data from Open-Meteo API for Vienna"""
    url = (
        "https://api.open-meteo.com/v1/forecast"
        "?latitude=48.2082&longitude=16.3738"
        "&current=temperature_2m,relative_humidity_2m,apparent_temperature,weather_code,wind_speed_10m,precipitation"
        "&daily=temperature_2m_max,temperature_2m_min,weather_code,precipitation_sum"
        "&timezone=Europe/Vienna&forecast_days=4"
    )

    try:
        with urllib.request.urlopen(url, timeout=10) as response:
            data = json.loads(response.read().decode())
        return data
    except Exception as e:
        print(f"Error fetching weather data: {e}")
        return None

def format_output(data):
    """Format weather data into nice output with emojis"""
    if not data:
        print("🌤️ Unable to fetch weather data for Vienna")
        return

    current = data.get("current", {})
    daily = data.get("daily", {})

    # Current weather
    temp = current.get("temperature_2m", "N/A")
    feels_like = current.get("apparent_temperature", "N/A")
    humidity = current.get("relative_humidity_2m", "N/A")
    wind = current.get("wind_speed_10m", "N/A")
    precipitation = current.get("precipitation", 0)
    code = current.get("weather_code", 3)
    emoji, desc = get_emoji_desc(code)

    # Format current conditions
    now = datetime.now(ZoneInfo("Europe/Vienna"))
    day_name = now.strftime("%A")
    date_str = now.strftime("%b %d")

    print(f"\n{emoji} Vienna Weather — {day_name}, {date_str}\n")
    print(f"🌡️  Current: {temp}°C | Feels like: {feels_like}°C")
    print(f"💨 Wind: {wind} km/h | 💧 Humidity: {humidity}%")
    if precipitation > 0:
        print(f"💧 Precipitation: {precipitation} mm")
    print(f"{emoji} {desc}\n")

    # 3-day forecast
    if daily.get("time") and daily.get("temperature_2m_max"):
        print("📅 3-Day Forecast")
        print("─" * 60)

        times = daily["time"][1:4]  # Next 3 days
        highs = daily["temperature_2m_max"][1:4]
        lows = daily["temperature_2m_min"][1:4]
        codes = daily["weather_code"][1:4]
        precip = daily.get("precipitation_sum", [0, 0, 0, 0])[1:4]

        for i, (time_str, high, low, wmo_code, rain) in enumerate(zip(times, highs, lows, codes, precip)):
            date_obj = datetime.fromisoformat(time_str)
            day = date_obj.strftime("%a %b %d")
            emoji, desc = get_emoji_desc(wmo_code)

            precip_str = f" | 💧 {rain}mm" if rain > 0 else ""
            print(f"{emoji} {day:12} | High: {high}°C Low: {low}°C | {desc}{precip_str}")

        print("─" * 60 + "\n")

if __name__ == "__main__":
    data = fetch_weather()
    format_output(data)
