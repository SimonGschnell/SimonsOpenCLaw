# Stock Updates Skill

Generates a comprehensive morning market briefing with financial news, crypto updates, top stock movers, and Magnificent 7 performance data.

## Features

- **News Aggregation**: Fetches headlines from 6 major financial news sources:
  - NYSE Business (New York Times)
  - CNBC
  - Yahoo Finance
  - NASDAQ
  - Dow Jones
  - CoinDesk

- **Market Movers**: Identifies top 5 gainers and 5 losers
  - Filters for mid/large cap stocks (market cap ≥ $2B)
  - Minimum price: $15
  - Minimum volume: 500,000
  - Includes real-time news reasons from Google News

- **Magnificent 7**: Tracks major tech stocks (AAPL, MSFT, GOOGL, AMZN, NVDA, META, TSLA)
  - Current price and intraday % change
  - Sorted by biggest mover

## Architecture

### Components

1. **briefing.py**: Core market data aggregation and formatting
   - Fetches data from multiple financial APIs
   - Implements retry logic for reliability
   - Cleans and scores headlines for relevance
   - Formats output in consistent briefing structure

2. **run.sh**: OpenClaw handler script
   - Entry point for the skill
   - Ensures Python3 availability
   - Executes the briefing script

3. **SKILL.md**: Metadata and documentation
   - Registered with OpenClaw
   - Specifies dependencies (Python3, curl)

## Output Format

```
📰 Morning Market Briefing — [Weekday, Date]

🏦 Markets & Finance
• [Headline 1]
• [Headline 2]
...

💰 Crypto
• [Headline 1]
• ...

📊 Biggest Movers (mid/large cap only)
▲ Gainers:
• [TICKER] +X.X% ($XB) — [reason from news]
• ...
▼ Losers:
• [TICKER] -X.X% ($XB) — [reason from news]
• ...

🌟 Magnificent 7 (sorted by biggest move)
• [TICKER] $XXX.XX (+X.X%)
• ...
```

## Usage

### Via OpenClaw Skill
```bash
stockUpdates
```

### Via Command Line
```bash
python3 ~/.openclaw/workspace/skills/stockUpdates/briefing.py
```

### Via Cron
Update `.openclaw/cron/jobs.json` to use the skill:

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

## Data Sources

- **Magnificent 7 Data**:
  - Primary: Stooq API
  - Fallback: Yahoo Finance API

- **Market Movers**:
  - Primary: Yahoo Finance Screener
  - Fallback: NASDAQ Screener

- **Movers Reasons**:
  - Google News RSS search by ticker
  - AI-powered headline scoring to find most relevant catalyst

- **News Headlines**:
  - 6 RSS feeds aggregated from major financial publishers

## Requirements

- Python 3.6+
- `curl` command-line tool (for OpenClaw integration)
- Internet connectivity for all external API calls

## Reliability Notes

- All API calls include retry logic (2 retries with 2-second delay)
- Failed data sources fall back to alternatives (e.g., Yahoo → Nasdaq for movers)
- Missing data is reported gracefully (e.g., "data unavailable")
- Timeout per API call: 8-20 seconds (configurable)

## Performance

- Total execution time: ~30-60 seconds (network dependent)
- News fetching: ~5-10 seconds
- Magnificent 7: ~5-15 seconds
- Market movers: ~10-30 seconds
- News reasons (per stock): ~3-5 seconds

## Migration from run_stock_cron.sh

The original cron job infrastructure is preserved at:
- Script: `/Users/simon/.openclaw/workspace/scripts/run_stock_cron.sh`
- Market data: `/Users/simon/.openclaw/workspace/scripts/market_data.py`

The skill (`stockUpdates`) consolidates this functionality into a single, integrated OpenClaw component that can be:
- Invoked on-demand via the skill interface
- Scheduled via OpenClaw's cron system
- Called from workflows and agents
- Integrated with other OpenClaw features

## Troubleshooting

### "data unavailable" for Magnificent 7 or Movers
- API endpoints may be rate-limited or temporarily unavailable
- Try running again after a few minutes
- Check internet connectivity

### Headlines not cleaning properly
- Some news sources may have unexpected HTML structures
- The `_clean_headline()` function has fallback logic
- Cleaned headlines are truncated to 80 characters

### Missing news reasons for a stock
- Google News API may not have indexed the latest news
- Falls back to generic catalyst keywords if available
- Shows "reason unavailable" if no data can be retrieved
