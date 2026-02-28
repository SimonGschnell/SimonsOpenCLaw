---
name: stockUpdates
description: Fetch morning stock market briefing with news, Magnificent 7 data, and top movers (gainers/losers).
homepage: https://openclaw.ai
metadata: {"clawdbot":{"emoji":"📊","requires":{"bins":["python3","curl"]}}}
---

# stockUpdates

Generates a morning market briefing with financial news, top stock movers, and Magnificent 7 data.

## Features

- **Financial News**: Aggregates top headlines from NYSE Business, CNBC, Yahoo Finance, NASDAQ, Dow Jones, and CoinDesk
- **Market Movers**: Identifies top gainers and losers (mid/large cap: market cap ≥ $2B, price ≥ $15)
- **Magnificent 7**: Tracks AAPL, MSFT, GOOGL, AMZN, NVDA, META, TSLA with live prices and % change
- **AI-Powered Summaries**: Extracts relevant news reasons for each mover from Google News

## Usage

### Invoking the Skill

```bash
stockUpdates
```

### Execution Details

When invoked, the skill executes the following:

1. **`run.sh`** (entry point)
   - Verifies Python 3 is available
   - Executes `briefing.py`

2. **`briefing.py`** (main script)
   - Takes no command-line arguments
   - Fetches news from RSS feeds (NYSE Business, CNBC, Yahoo Finance, NASDAQ, Dow Jones, CoinDesk)
   - Fetches Magnificent 7 stock data (AAPL, MSFT, GOOGL, AMZN, NVDA, META, TSLA)
   - Fetches top gainers and losers from Yahoo Finance and NASDAQ
   - Generates formatted briefing output on stdout

**No arguments required** — just invoke `stockUpdates` and the script handles all data fetching and formatting.

## Output Format

Formatted morning briefing:

```
📰 Morning Market Briefing — [Weekday, Date]

🏦 Markets & Finance
• [Headline]: [summary]
• ...

💰 Crypto
• [Headline]: [summary]
• ...

📊 Biggest Movers (mid/large cap only)
▲ Gainers:
• [TICKER] +X.X% ($XB) — [reason]
• ...
▼ Losers:
• [TICKER] -X.X% ($XB) — [reason]
• ...

🌟 Magnificent 7 (sorted by biggest move)
• [TICKER] $XXX.XX (+X.X%)
• ...
```

## Requirements

- Python 3.6+
- `curl` command-line tool
- Internet connectivity for news and market data feeds
