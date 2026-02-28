---
name: todoUpdates
description: Fetch open tasks from Google Tasks lists and format with emoji indicators and task completion buttons.
homepage: https://openclaw.ai
metadata: {"clawdbot":{"emoji":"📋","requires":{"bins":["gog"],"envs":["GOG_ACCOUNT","GOG_KEYRING_PASSWORD"]}}}
---

# Todo Updates

Fetches open tasks from Google Tasks lists with emoji formatting and inline completion buttons.

## How to Use

### Invoking the Skill

```bash
todoUpdates
```

### Execution Details

When invoked, the skill executes the following:

1. **`run.sh`** (entry point)
   - Executes `tasks.sh`

2. **`tasks.sh`** (main script)
   - Takes no command-line arguments
   - Fetches tasks from two Google Tasks lists using `gog tasks list`
   - Filters for open tasks (status: needsAction)
   - Formats output with emoji headers and task completion buttons
   - Outputs formatted task list to stdout

**No arguments required** — just invoke `todoUpdates` and the script handles all task fetching and formatting.

## Output Format

The skill outputs a formatted task list with inline completion buttons:

```
📋 Open Tasks

📌 Meine Aufgaben
• Task title 1 ✅
• Task title 2 ✅

💼 WORK
• Task title 1 ✅
• Task title 2 ✅

No open tasks.
```

Each task includes an inline ✅ button with callback_data format: `done:<listId>:<taskId>`

## Data Sources

- **Google Tasks**: Fetched via `gog tasks list` command for configured lists
- **Account**: simongschnell@gmail.com
- **Lists**:
  - MTQ2ODk1NzM4MTIyMzUwMzk1MzU6MDow (Meine Aufgaben)
  - TFNGTEN2aUZ3VHI0dVhUaw (WORK)

## Technical Details

The skill uses the `gog` CLI tool to retrieve tasks and formats them with:
- 📌 emoji for personal tasks list
- 💼 emoji for work tasks list
- ✅ inline buttons for task completion with proper callback_data
