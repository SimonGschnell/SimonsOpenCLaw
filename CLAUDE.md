# Cron Job Skills

## Naming Convention
Skills tied to OpenClaw cron jobs are named `cron_<skill_name>` and always located in `~/.openclaw/workspace/skills/cron_*/`.

## Important: Updating Cron Skills
**When modifying a `cron_*` skill, always check if the corresponding cron job needs updating:**

- If env vars or system requirements (`bins`, `envs`) change → update cron job metadata
- If output format changes → verify cron delivery still works correctly
- If execution timeout is insufficient → run `openclaw cron edit <job-id>` to adjust (standard: 180s)

**Example:** If you update `cron_stock` skill's output format, verify the `stock` cron job's message is still correct and that the skill output displays properly in Telegram.

## Standard Format for Cron Skills
All cron-related skills follow this standardized structure:

### SKILL.md Structure
```markdown
# Skill: cron_<skillname>

[Description]

## Requirements
[List any dependencies]

## Metadata
- env vars: Listed in _meta.json requires.envs
- bins: Listed in _meta.json requires.bins

## Output Format
[Emoji indicators and formatting for output]
Examples:
- 📅 Calendar uses emoji headers
- 🌤️ Weather uses emoji indicators
- 📊 Stock uses emoji for market data
- ✅ Todo uses emoji for task states
- 🎬 Netflix uses emoji for ranking

## Implementation
[Execution details]
```

### _meta.json (Metadata)
Must include `requires` object with:
- `bins`: Array of required binaries (e.g., `["gog"]`, `["python3"]`)
- `envs`: Array of required environment variables (e.g., `["GOG_ACCOUNT"]`)

Example:
```json
{
  "slug": "cron_stock",
  "requires": {
    "bins": ["python3"],
    "envs": ["OPENAI_API_KEY"]
  }
}
```

### .clawhub/origin.json
Consistent naming across id and name fields:
```json
{
  "id": "cron_stock",
  "name": "cron_stock"
}
```

### Execution Script (run.sh or main entry point)
- Takes no arguments
- Outputs formatted text with emojis (no plain text)
- Returns exit code 0 on success, non-zero on failure
- Must complete within timeout (typically 180s for cron jobs)

### Output Format Guidelines
- **Always use emoji indicators** for visual clarity in Telegram
- **Keep consistent formatting** across skill family (cron_calendar, cron_raincheck, etc.)
- **No color codes or ANSI** (Telegram may not render them)
- **Structured plain text** with emoji headers/bullets
- **Example emoji usage:**
  - 📅 Calendars / Dates
  - 🌤️ Weather
  - 📊 Markets / Finance
  - ✅ Tasks / Checklists
  - 🎬 Media
  - 📈 Growth / Increase
  - 📉 Decline / Decrease

### Cron Job Integration
Cron jobs using `cron_*` skills follow this message pattern:
```
Run the [SKILL_NAME] skill. Get its output and send it directly to Telegram chat [CHAT_ID] using the announce channel without any modification, summary, or reformatting.
```

**Key points:**
- Output is sent **as-is** to Telegram
- No reformatting or summarization by the cron job
- Timeout: 180 seconds (standard for all skill-based cron jobs)
- Delivery: Announce mode to Telegram (user's configured chat)

---

# Telegram Callback Handlers

When you receive a message starting with `callback_data: done:`, it means the user clicked a "complete task" button in Telegram. Parse the format `done:<listId>:<taskId>` and run:

```bash
gog tasks done <listId> <taskId> -a simongschnell@gmail.com
```

After running the command, reply with a short confirmation message to the user in the same chat, for example:

"✅ Task completed!"

If the gog command fails, reply with a helpful error message that includes the command output and suggest retrying.
