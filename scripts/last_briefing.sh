#!/bin/bash
# Shows the last morning briefing from the main OpenClaw session.
# Usage: bash ~/.openclaw/workspace/scripts/last_briefing.sh

python3 << 'PYEOF'
import json, os, sys

sessions_path = os.path.expanduser("~/.openclaw/agents/main/sessions/sessions.json")
with open(sessions_path) as f:
    d = json.load(f)

entry = d.get("agent:main:main", {})
session_id = entry.get("sessionId")

if not session_id:
    print("Could not find main session ID.")
    sys.exit(1)

session_file = os.path.expanduser(f"~/.openclaw/agents/main/sessions/{session_id}.jsonl")
with open(session_file) as f:
    lines = f.readlines()

for line in reversed(lines):
    msg = json.loads(line)
    m = msg.get("message", {})
    if m.get("role") == "assistant":
        content = m.get("content", "")
        if isinstance(content, list):
            for c in content:
                if isinstance(c, dict) and c.get("type") == "text":
                    text = c.get("text", "").strip()
                    if text:
                        print(text)
                        sys.exit(0)
        elif isinstance(content, str) and content.strip():
            print(content.strip())
            sys.exit(0)

print("No message found in session history.")
PYEOF
