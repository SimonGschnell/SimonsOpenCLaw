---
name: cron_raincheck
description: Fetch current weather and 3-day forecast for Vienna, Austria with emoji formatting.
homepage: https://openclaw.ai
metadata: {"clawdbot":{"emoji":"🌤️","requires":{"bins":["python3","curl"]}}}
---

# Weather Updates for Vienna

This skill provides current weather conditions and a 3-day forecast for Vienna, Austria with nice emoji formatting.

## How to Use

### Invoking the Skill

```bash
weatherUpdates
```

### Execution Details

When invoked, the skill executes the following:

1. **`run.sh`** (entry point)
   - Changes to the skill directory
   - Executes `weather.py`

2. **`weather.py`** (main script)
   - Takes no command-line arguments
   - Fetches current weather and 3-day forecast from Open-Meteo API for Vienna (48.2082°N, 16.3738°E)
   - Retrieves weather codes and maps them to emoji representations
   - Formats and presents results with appropriate weather emojis to stdout

**No arguments required** — just invoke `weatherUpdates` and the script handles all API calls and formatting.

## Output Format

```
🌤️ Vienna Weather — Saturday, Feb 28

🌡️ Current: 8°C | Feels like: 5°C
💨 Wind: 12 km/h | 💧 Humidity: 72%
🌥️ Partly cloudy

📅 3-Day Forecast
─────────────────────────────────────
☀️ Sun Mar 1  |  High: 12°C  Low: 4°C   |  Clear sky
🌧️ Mon Mar 2  |  High: 8°C   Low: 3°C   |  Rain showers
❄️ Tue Mar 3  |  High: 3°C   Low: -1°C  |  Light snow
```

## Data Sources

- **Current conditions**: Web search results for real-time conditions
- **Forecast data**: Open-Meteo API (free, no API key required)
- **Location**: Vienna, Austria (48.2082°N, 16.3738°E)

## Technical Details

The skill uses the WMO Weather codes (0-99) mapped to emoji representations for a nice visual experience.
