#!/bin/bash
set -euo pipefail

# Default to GOG_ACCOUNT if set, otherwise use simongschnell@gmail.com
ACCOUNT="${GOG_ACCOUNT:-simongschnell@gmail.com}"

# Fetch calendar events for the next 7 days in JSON format
EVENTS=$(gog calendar events --days 7 --json 2>/dev/null || echo "[]")

# Extract events and format them
if [ "$EVENTS" = "[]" ] || [ -z "$EVENTS" ]; then
    echo "📅 Calendar update for $ACCOUNT"
    echo ""
    echo "No events this week."
else
    # Parse events and format output
    echo "📅 Calendar update for $ACCOUNT"
    echo ""

    # Get date range (first and last event dates)
    FIRST_DATE=$(echo "$EVENTS" | jq -r '.[0].start // empty' 2>/dev/null | cut -d'T' -f1 || echo "")
    LAST_DATE=$(echo "$EVENTS" | jq -r '.[-1].start // empty' 2>/dev/null | cut -d'T' -f1 || echo "")

    if [ -n "$FIRST_DATE" ] && [ -n "$LAST_DATE" ]; then
        # Format dates for display (e.g., "Feb 23 - Mar 2")
        FIRST_DISPLAY=$(date -j -f "%Y-%m-%d" "$FIRST_DATE" "+%b %d" 2>/dev/null || echo "$FIRST_DATE")
        LAST_DISPLAY=$(date -j -f "%Y-%m-%d" "$LAST_DATE" "+%b %d" 2>/dev/null || echo "$LAST_DATE")
        echo "$FIRST_DISPLAY - $LAST_DISPLAY"
        echo ""
    fi

    # Output each event
    echo "$EVENTS" | jq -r '.[] | "\(.start | split("T")[0] | split("-") | @json | @csv) \(.start | split("T")[1] | split(":")[0:2] | join(":")) - \(.summary // "Untitled")"' 2>/dev/null | while read -r event_line; do
        # Parse the event line and format it nicely
        DATE=$(echo "$event_line" | cut -d' ' -f1 | tr -d '"' | xargs)
        TIME=$(echo "$event_line" | cut -d' ' -f2)
        TITLE=$(echo "$event_line" | cut -d' ' -f3-)

        # Format date as "Monday Feb 23"
        if [ -n "$DATE" ]; then
            DAY=$(date -j -f "%Y,%m,%d" "$(echo "$DATE" | tr ',' '-')" "+%A %b %d" 2>/dev/null || echo "$DATE")
            echo "- $DAY - $TIME - $TITLE"
        fi
    done

    # Fallback: if jq parsing fails, use gog output directly
    if [ $? -ne 0 ]; then
        gog calendar events --days 7 2>/dev/null | tail -n +2 || echo "No events this week."
    fi
fi
