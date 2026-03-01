# Integration Guide: stockUpdates Skill

## From Cron Job to Skill

The `stockUpdates` skill consolidates the stock market briefing logic from:
- **Original Script**: `scripts/run_stock_cron.sh`
- **Market Data**: `scripts/market_data.py`
- **Cron Job Config**: `.openclaw/cron/jobs.json` (stock job)

## Setup

The skill is ready to use immediately. No additional setup required beyond Python 3.6+.

## Updating the Cron Job

### Option 1: Use stockUpdates in Existing Cron Job (Recommended)

Update `.openclaw/cron/jobs.json`, replace the "stock" job's payload:

```json
{
  "id": "bfb26dd1-10e1-45f7-b9e8-127fdc1bfda8",
  "name": "stock",
  "enabled": true,
  "schedule": {
    "kind": "cron",
    "expr": "0 8 * * 1-5",
    "tz": "Europe/Vienna"
  },
  "sessionTarget": "isolated",
  "wakeMode": "now",
  "payload": {
    "kind": "agentTurn",
    "message": "Run the stockUpdates skill to generate the morning market briefing.",
    "timeoutSeconds": 120
  },
  "delivery": {
    "mode": "announce",
    "channel": "telegram",
    "to": "7254368981"
  }
}
```

### Option 2: Keep Original Cron, Add New One

Create a new "stock-updates" cron job using the skill while keeping the original system intact.

## Output Equivalence

The skill produces **identical output format** to the original cron:

```
📰 Morning Market Briefing — [Weekday, Date]

🏦 Markets & Finance
• [Headlines from NYT, CNBC, Yahoo Finance, NASDAQ, DowJones]

💰 Crypto
• [Headlines from CoinDesk]

📊 Biggest Movers (mid/large cap only)
▲ Gainers: [Top 5 with reasons from Google News]
▼ Losers: [Bottom 5 with reasons from Google News]

🌟 Magnificent 7 (sorted by biggest move)
• [AAPL, MSFT, GOOGL, AMZN, NVDA, META, TSLA prices and %]
```

## Files Preserved

The original implementation files remain functional:
- `scripts/run_stock_cron.sh` - Still works, can be deleted after migration
- `scripts/market_data.py` - Still works, can be deleted after migration

## Benefits of Using the Skill

1. **Integrated**: Works with OpenClaw's built-in scheduler
2. **On-Demand**: Can run anytime, not just on schedule
3. **Composable**: Can be used in workflows and agent chains
4. **Maintainable**: Single source of truth for market briefing logic
5. **Scalable**: Leverages OpenClaw's session and resource management

## Testing

Run the skill manually:

```bash
# Via OpenClaw
openclaw skill stockUpdates

# Via CLI
python3 ~/.openclaw/workspace/skills/stockUpdates/briefing.py
```

## Rollback

If you need to revert to the original cron setup:
1. Restore the "stock" job payload in `.openclaw/cron/jobs.json` to use the shell command
2. The original scripts remain in the `scripts/` directory
