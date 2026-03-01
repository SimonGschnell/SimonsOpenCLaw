#!/usr/bin/env python3
"""
Market Briefing Generator
Fetches news, market data, and generates morning financial briefing.
"""

import urllib.request
import urllib.error
import json
import csv
import io
import xml.etree.ElementTree as ET
import re
import time
import sys
from datetime import datetime, timedelta
from html.parser import HTMLParser

# ─── HTML Parsing for RSS Descriptions ──────────────────────────────────────

class HTMLStripper(HTMLParser):
    def __init__(self):
        super().__init__()
        self.reset()
        self.strict = False
        self.convert_charrefs = True
        self.text = []

    def handle_data(self, data):
        self.text.append(data)

    def get_data(self):
        return "".join(self.text).strip()

def strip_html(html):
    """Remove HTML tags from text."""
    stripper = HTMLStripper()
    try:
        stripper.feed(html)
        return stripper.get_data()
    except:
        return html

# ─── Utility Functions ───────────────────────────────────────────────────────

def parse_price(p):
    try:
        return float(str(p).replace("$", "").replace(",", ""))
    except:
        return 0

def parse_pct(p):
    try:
        return float(str(p).replace("%", "").replace(",", ""))
    except:
        return None

def parse_vol(v):
    try:
        return int(str(v).replace(",", ""))
    except:
        return 0

def parse_mcap(m):
    try:
        return float(str(m).replace(",", "").replace("$", ""))
    except:
        return 0

def fetch_with_retry(url, headers=None, timeout=10, retries=2, delay=2):
    """Fetch URL with retry logic. Returns response bytes or raises on final failure."""
    if headers is None:
        headers = {"User-Agent": "Mozilla/5.0"}
    req = urllib.request.Request(url, headers=headers)
    last_err = None
    for attempt in range(1 + retries):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.read()
        except Exception as e:
            last_err = e
            if attempt < retries:
                time.sleep(delay)
    raise last_err

# ─── News Functions ─────────────────────────────────────────────────────────

def fetch_rss_headlines(url, max_items=3):
    """Fetch headlines from RSS feed."""
    headlines = []
    try:
        data = fetch_with_retry(url, timeout=8)
        root = ET.fromstring(data)
        items = root.findall(".//item")[:max_items]
        for item in items:
            title_elem = item.find("title")
            desc_elem = item.find("description")
            title = title_elem.text if title_elem is not None else ""
            desc = desc_elem.text if desc_elem is not None else ""
            if title:
                desc_clean = strip_html(desc)[:100] if desc else ""
                headlines.append({"title": title, "description": desc_clean})
    except Exception as e:
        pass
    return headlines

def fetch_all_news():
    """Fetch news from all sources."""
    news_sources = [
        ("NYSE Business", "https://rss.nytimes.com/services/xml/rss/nyt/Business.xml"),
        ("CNBC", "https://www.cnbc.com/id/10001147/device/rss/rss.html"),
        ("Yahoo Finance", "https://finance.yahoo.com/rss/topstories"),
        ("NASDAQ", "https://www.nasdaq.com/feed/rssoutbound?category=Markets"),
        ("Dow Jones", "https://feeds.content.dowjones.io/public/rss/mw_topstories"),
        ("CoinDesk", "https://www.coindesk.com/arc/outboundfeeds/rss"),
    ]

    all_news = {"finance": [], "crypto": []}

    for name, url in news_sources:
        headlines = fetch_rss_headlines(url, max_items=2)
        if "coin" in name.lower():
            all_news["crypto"].extend(headlines)
        else:
            all_news["finance"].extend(headlines)

    return all_news

# ─── Catalyst & Clickbait Detection ──────────────────────────────────────────

CATALYST_WORDS = re.compile(
    r"earnings|revenue|beats?|misses|acquisition|acquire|merger|FDA|guidance|"
    r"forecast|profit|loss|upgrade|downgrade|dividend|buyback|offering|IPO|"
    r"lawsuit|recall|layoffs|restructuring|sales|results|outlook|settlement|"
    r"contract|approval|partnership|bankruptcy|debt|split|repurchase",
    re.IGNORECASE,
)

CLICKBAIT_PATTERNS = re.compile(
    r"here'?s what|should know|is trending|moving higher|moving lower|"
    r"a bull case|stock alert|investors need|you need to|what happened|"
    r"why is .* (up|down)|things to know|watch this",
    re.IGNORECASE,
)

def _score_headline(title):
    """Score a headline for informativeness. Higher = better."""
    score = 0
    score += len(CATALYST_WORDS.findall(title)) * 2
    if CLICKBAIT_PATTERNS.search(title):
        score -= 5
    return score

def _clean_headline(title, ticker, name):
    """Remove ticker, company name, filler prefixes, and truncate."""
    # Strip source suffix (e.g. " - Reuters")
    title = re.sub(r"\s+-\s+\S.*$", "", title).strip()
    # Remove ticker in parens like "(GDDY)" or with exchange like ":NYSE)" or standalone
    title = re.sub(r"\(?\s*:?\w*\s*" + re.escape(ticker) + r"\s*\)?", "", title, flags=re.IGNORECASE)
    title = re.sub(r"\(?\s*" + re.escape(ticker) + r"\s*:?\w*\s*\)?", "", title, flags=re.IGNORECASE)
    # Try removing full company name (as given), then without legal suffixes
    _SUFFIXES = r",?\s*(Inc\.?|Ltd\.?|Corp(oration)?\.?|Co\.?|Group,?\s*Inc\.?|Holdings|plc|N\.?V\.?|S\.?A\.?|Class\s+\w)\.?\s*$"
    for candidate in [name, re.sub(_SUFFIXES, "", name, flags=re.IGNORECASE).strip()]:
        if candidate and len(candidate) > 2:
            title = re.sub(re.escape(candidate), "", title, count=1, flags=re.IGNORECASE)
    # Remove leftover legal suffix words at start of line
    title = re.sub(r"^(Inc\.?|Ltd\.?|Corp(oration)?\.?|Co\.?|Group|Holdings|plc)\s*,?\s*", "", title, flags=re.IGNORECASE)
    # Remove filler prefixes like "Why ... Stock Is/Slides/Surges ..."
    title = re.sub(
        r"^(why\s+)?.*?\bstock\s+(is|was|has|slides?|soars?|surges?|drops?|jumps?|falls?)\s+",
        "", title, flags=re.IGNORECASE,
    )
    # Clean up empty parens, exchange tags, double spaces, leading/trailing junk
    title = re.sub(r"\(\s*\)", "", title)
    title = re.sub(r":NYSE\b|:NASDAQ\b|:NYSE\)", "", title, flags=re.IGNORECASE)
    title = re.sub(r"\s{2,}", " ", title)
    title = re.sub(r"^[\s:,\-–—|']+|[\s:,\-–—|']+$", "", title).strip()
    # Lowercase first char for consistency in output
    if title and title[0].isupper() and not title[:2].isupper():
        title = title[0].lower() + title[1:]
    # Truncate to 80 chars
    if len(title) > 80:
        title = title[:77] + "..."
    return title

def fetch_news_reason(ticker, name):
    """Fetch top Google News headlines for a ticker, pick the most informative one."""
    try:
        query = urllib.request.quote(f"{ticker} stock {name}")
        url = f"https://news.google.com/rss/search?q={query}&hl=en-US&gl=US&ceid=US:en"
        data = fetch_with_retry(url, timeout=8)
        root = ET.fromstring(data)
        items = root.findall(".//item")[:3]
        if not items:
            return "no news available"
        # Score and pick best headline
        candidates = []
        for item in items:
            raw = item.find("title").text or ""
            raw = re.sub(r"\s+-\s+\S.*$", "", raw).strip()
            score = _score_headline(raw)
            candidates.append((score, raw))
        candidates.sort(key=lambda x: x[0], reverse=True)
        best_score, best_raw = candidates[0]
        cleaned = _clean_headline(best_raw, ticker, name)
        if not cleaned or best_score < -3:
            # Try to build a generic label from catalyst keywords found
            for _, raw in candidates:
                kws = CATALYST_WORDS.findall(raw)
                if kws:
                    return " ".join(kws[:3]).lower() + " reported"
            return "no clear catalyst from available headlines"
        return cleaned
    except:
        pass
    return "reason unavailable"

# ─── Magnificent 7 Data Fetching ────────────────────────────────────────────

def fetch_mag7_stooq(ticker):
    """Fetch ticker data from stooq. Returns (price, pct) or raises."""
    url = f"https://stooq.com/q/l/?s={ticker.lower()}.us&f=sd2t2ohlcv&h&e=csv"
    data = fetch_with_retry(url, timeout=10)
    reader = csv.DictReader(io.StringIO(data.decode()))
    for row in reader:
        o, c = float(row["Open"]), float(row["Close"])
        pct = (c - o) / o * 100
        return c, pct
    raise ValueError("No data rows")

def fetch_mag7_yahoo(ticker):
    """Fetch ticker data from Yahoo Finance chart API. Returns (price, pct) or raises."""
    url = f"https://query2.finance.yahoo.com/v8/finance/chart/{ticker}?interval=1d&range=2d"
    data = fetch_with_retry(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=10)
    j = json.loads(data)
    result = j["chart"]["result"][0]
    price = result["meta"]["regularMarketPrice"]
    prev_close = result["meta"]["chartPreviousClose"]
    pct = (price - prev_close) / prev_close * 100
    return price, pct

def fetch_magnificent_7():
    """Fetch Magnificent 7 data, sorted by biggest mover."""
    mag7 = ["AAPL", "MSFT", "GOOGL", "AMZN", "NVDA", "META", "TSLA"]
    mag7_data = []
    for ticker in mag7:
        try:
            price, pct = fetch_mag7_stooq(ticker)
            mag7_data.append((ticker, price, pct))
        except:
            try:
                price, pct = fetch_mag7_yahoo(ticker)
                mag7_data.append((ticker, price, pct))
            except:
                mag7_data.append((ticker, None, None))

    mag7_data.sort(key=lambda x: abs(x[2]) if x[2] is not None else -1, reverse=True)
    return mag7_data

# ─── Top Movers Data Fetching ───────────────────────────────────────────────

MID_CAP_MIN = 2_000_000_000

def fetch_movers_yahoo(direction):
    """Fetch gainers or losers from Yahoo Finance screener."""
    url = f"https://query2.finance.yahoo.com/v1/finance/screener/predefined/saved?formatted=false&scrIds={direction}&count=25"
    data = fetch_with_retry(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=15)
    j = json.loads(data)
    quotes = j["finance"]["result"][0]["quotes"]
    results = []
    for q in quotes:
        price = q.get("regularMarketPrice", 0)
        vol = q.get("regularMarketVolume", 0)
        mcap = q.get("marketCap", 0)
        pct = q.get("regularMarketChangePercent", 0)
        if price >= 15 and vol >= 500_000 and mcap >= MID_CAP_MIN:
            results.append({
                "symbol": q.get("symbol", "???"),
                "name": q.get("shortName", q.get("longName", "")),
                "pct": pct,
                "price": price,
                "mcap": mcap,
            })
    return results

def fetch_movers_nasdaq():
    """Fetch all stocks from Nasdaq screener. Returns (gainers, losers) lists."""
    url = "https://api.nasdaq.com/api/screener/stocks?tableonly=true&limit=5000&offset=0&download=true"
    data = fetch_with_retry(url, headers={"User-Agent": "Mozilla/5.0", "Accept": "application/json"}, timeout=20)
    rows = json.loads(data)["data"]["rows"]
    filtered = []
    for r in rows:
        pct = parse_pct(r.get("pctchange"))
        price = parse_price(r.get("lastsale"))
        vol = parse_vol(r.get("volume"))
        mcap = parse_mcap(r.get("marketCap"))
        if pct is not None and price >= 15 and vol >= 500_000 and mcap >= MID_CAP_MIN:
            filtered.append({
                "symbol": r["symbol"],
                "name": r.get("name", ""),
                "pct": pct,
                "price": price,
                "mcap": mcap,
            })
    filtered.sort(key=lambda x: x["pct"], reverse=True)
    return filtered[:5], list(reversed(filtered[-5:]))

def fetch_top_movers():
    """Fetch top gainers and losers."""
    gainers = None
    losers = None

    # Try Yahoo first
    try:
        gainers = fetch_movers_yahoo("day_gainers")[:5]
    except Exception:
        pass

    try:
        losers = fetch_movers_yahoo("day_losers")[:5]
    except Exception:
        pass

    # Fallback to Nasdaq if Yahoo failed for either
    if gainers is None or losers is None:
        try:
            nasdaq_gainers, nasdaq_losers = fetch_movers_nasdaq()
            if gainers is None:
                gainers = nasdaq_gainers
            if losers is None:
                losers = nasdaq_losers
        except Exception:
            pass

    return gainers or [], losers or []

# ─── Briefing Formatting ────────────────────────────────────────────────────

def format_briefing(news, mag7_data, gainers, losers):
    """Format complete market briefing."""
    today = datetime.now()
    weekday = today.strftime("%A")
    date_str = today.strftime("%b %d")

    output = []
    output.append(f"📰 Morning Market Briefing — {weekday}, {date_str}")
    output.append("")

    # Finance News
    if news["finance"]:
        output.append("🏦 Markets & Finance")
        for item in news["finance"][:5]:
            title = item["title"]
            if len(title) > 100:
                title = title[:97] + "..."
            output.append(f"• {title}")
        output.append("")

    # Crypto News
    if news["crypto"]:
        output.append("💰 Crypto")
        for item in news["crypto"][:5]:
            title = item["title"]
            if len(title) > 100:
                title = title[:97] + "..."
            output.append(f"• {title}")
        output.append("")

    # Biggest Movers
    output.append("📊 Biggest Movers (mid/large cap only)")

    if gainers:
        output.append("▲ Gainers:")
        for r in gainers:
            mcap_str = f"${r['mcap']/1e9:.1f}B"
            sign = "+"
            reason = fetch_news_reason(r["symbol"], r["name"])
            output.append(f"• {r['symbol']} {sign}{r['pct']:.2f}% ({mcap_str}) — {reason}")
    else:
        output.append("▲ Gainers:")
        output.append("• data unavailable")

    if losers:
        output.append("▼ Losers:")
        for r in losers:
            mcap_str = f"${r['mcap']/1e9:.1f}B"
            sign = ""
            reason = fetch_news_reason(r["symbol"], r["name"])
            output.append(f"• {r['symbol']} {sign}{r['pct']:.2f}% ({mcap_str}) — {reason}")
    else:
        output.append("▼ Losers:")
        output.append("• data unavailable")

    output.append("")

    # Magnificent 7
    output.append("🌟 Magnificent 7 (sorted by biggest move)")
    for ticker, price, pct in mag7_data:
        if price is None:
            output.append(f"• {ticker} -- data unavailable")
        else:
            sign = "+" if pct >= 0 else ""
            output.append(f"• {ticker} ${price:.2f} ({sign}{pct:.2f}%)")

    return "\n".join(output)

# ─── Main Execution ────────────────────────────────────────────────────────

def main():
    """Generate and output market briefing."""
    print("Fetching news...", file=sys.stderr)
    news = fetch_all_news()

    print("Fetching Magnificent 7 data...", file=sys.stderr)
    mag7_data = fetch_magnificent_7()

    print("Fetching top movers...", file=sys.stderr)
    gainers, losers = fetch_top_movers()

    print("Formatting briefing...", file=sys.stderr)
    briefing = format_briefing(news, mag7_data, gainers, losers)

    print(briefing)

if __name__ == "__main__":
    main()
