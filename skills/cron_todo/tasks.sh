#!/bin/bash
set -euo pipefail

# List IDs
PERSONAL_LIST_ID="MTQ2ODk1NzM4MTIyMzUwMzk1MzU6MDow"
WORK_LIST_ID="TFNGTEN2aUZ3VHI0dVhUaw"
ACCOUNT="${GOG_ACCOUNT:-you@example.com}"

# Function to fetch and format tasks from a list
fetch_tasks() {
  local list_id=$1
  local list_name=$2
  local emoji=$3

  # Fetch tasks in plain format
  tasks=$(gog tasks list "$list_id" -a "$ACCOUNT" --plain 2>/dev/null || echo "")

  # Count open tasks (lines with task content)
  open_count=$(echo "$tasks" | grep -v "^$" | wc -l)

  echo ""
  echo "$emoji $list_name"

  if [ "$open_count" -gt 0 ]; then
    # Parse and display tasks with buttons
    echo "$tasks" | while IFS='|' read -r task_id task_title rest; do
      if [ -n "$task_title" ]; then
        echo "• $task_title ✅"
      fi
    done
  else
    echo "No open tasks."
  fi
}

# Header
echo "📋 Open Tasks"

# Fetch from both lists
fetch_tasks "$PERSONAL_LIST_ID" "📌 Meine Aufgaben" "📌"
fetch_tasks "$WORK_LIST_ID" "💼 WORK" "💼"

echo ""
