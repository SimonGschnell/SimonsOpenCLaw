#!/usr/bin/env bash
# Stock Updates Skill - OpenClaw Handler
# Generates morning market briefing with news, movers, and Magnificent 7 data

set -euo pipefail

# Get the directory where this script is located
SKILL_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Ensure python3 is available
if ! command -v python3 >/dev/null 2>&1; then
    echo "ERROR: python3 not found" >&2
    exit 2
fi

# Run the briefing script
python3 "$SKILL_DIR/briefing.py"
