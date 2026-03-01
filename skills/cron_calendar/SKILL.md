---
name: cron_calendar
description: Fetch upcoming events from Google Calendar for the current week with formatted output.
homepage: https://gogcli.sh
metadata: {"clawdbot":{"emoji":"📅","requires":{"bins":["gog"],"envs":["GOG_ACCOUNT"]}}}
---

# Calendar

Fetches upcoming events from Google Calendar for the current week (next 7 days) with formatted output.

## How to Use

### Invoking the Skill

```bash
calendar
```

### Execution Details

When invoked, the skill executes the following:

1. **`run.sh`** (entry point)
   - Changes to the skill directory
   - Executes `events.sh`

2. **`events.sh`** (main script)
   - Takes no command-line arguments
   - Fetches upcoming events from Google Calendar using `gog calendar events --days 7`
   - Formats output with emoji header and date-organized event list
   - Outputs formatted calendar to stdout

**No arguments required** — just invoke `calendar` and the script handles all event fetching and formatting.

## Output Format

```
📅 Calendar update for simongschnell@gmail.com
Feb 23 - Mar 2

- Monday Feb 23 - 10:00 - Team meeting
- Monday Feb 23 - 14:30 - Project review
- Tuesday Feb 24 - 09:00 - One-on-one

No additional events.
```

If there are no events: `No events this week.`

## Requirements

- `gog` command-line tool (Google Workspace CLI)
- `GOG_ACCOUNT` environment variable (Google account email)
- Google Calendar configured in gog
