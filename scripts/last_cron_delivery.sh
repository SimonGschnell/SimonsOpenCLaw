#!/bin/bash
# Shows the last successful cron job delivery to Telegram.
# Usage: bash ~/.openclaw/workspace/scripts/last_cron_delivery.sh [job-id]
#
# If no job-id provided, defaults to RainCheck (8dc8c3dc-0115-4dfb-bd2f-1a276ea0529a)

JOB_ID="${1:-8dc8c3dc-0115-4dfb-bd2f-1a276ea0529a}"

python3 << PYEOF
import json
import subprocess
import sys

job_id = "$JOB_ID"

# Get cron runs
result = subprocess.run(
    ["openclaw", "cron", "runs", "--id", job_id, "--limit", "10"],
    capture_output=True,
    text=True
)

if result.returncode != 0:
    print(f"Error fetching cron runs: {result.stderr}", file=sys.stderr)
    sys.exit(1)

data = json.loads(result.stdout)
entries = data.get("entries", [])

# Find the last delivered run
for entry in entries:
    if entry.get("deliveryStatus") == "delivered":
        summary = entry.get("summary", "").strip()
        if summary:
            print(summary)
            sys.exit(0)

print("No delivered cron job found in recent runs.", file=sys.stderr)
sys.exit(1)
PYEOF
