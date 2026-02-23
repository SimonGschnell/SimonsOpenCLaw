#!/usr/bin/env python3
import urllib.request, json, csv, io, xml.etree.ElementTree as ET, re

def parse_price(p):
    try: return float(str(p).replace("$","").replace(",",""))
    except: return 0

def parse_pct(p):
    try: return float(str(p).replace("%","").replace(",",""))
    except: return None

def parse_vol(v):
    try: return int(str(v).replace(",",""))
    except: return 0

def parse_mcap(m):
    try: return float(str(m).replace(",","").replace("$",""))
    except: return 0

def fetch_news_reason(ticker, name):
    """Fetch top Google News headline for a ticker to explain its move."""
    try:
        query = urllib.request.quote(f"{ticker} stock {name}")
        url = f"https://news.google.com/rss/search?q={query}&hl=en-US&gl=US&ceid=US:en"
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=8) as r:
            root = ET.fromstring(r.read())
        items = root.findall(".//item")
        if items:
            title = items[0].find("title").text or ""
            # strip source suffix like " - Yahoo Finance"
            title = re.sub(r"\s+-\s+\S.*$", "", title).strip()
            return title
    except:
        pass
    return "reason unavailable"

# ── Magnificent 7 via stooq — sorted by biggest mover ────────────────────
mag7 = ["AAPL", "MSFT", "GOOGL", "AMZN", "NVDA", "META", "TSLA"]
print("=== MAG7 ===")
mag7_data = []
for ticker in mag7:
    url = f"https://stooq.com/q/l/?s={ticker.lower()}.us&f=sd2t2ohlcv&h&e=csv"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            reader = csv.DictReader(io.TextIOWrapper(resp))
            for row in reader:
                o, c = float(row["Open"]), float(row["Close"])
                pct = (c - o) / o * 100
                mag7_data.append((ticker, c, pct))
                break
    except Exception as e:
        mag7_data.append((ticker, 0, 0))

mag7_data.sort(key=lambda x: abs(x[2]), reverse=True)
for ticker, c, pct in mag7_data:
    sign = "+" if pct >= 0 else ""
    print(f"{ticker} ${c:.2f} ({sign}{pct:.2f}%)")

# ── Top Movers: mid/large cap only (market cap >= $2B) ────────────────────
print("")
print("=== MOVERS ===")
try:
    url = "https://api.nasdaq.com/api/screener/stocks?tableonly=true&limit=5000&offset=0&download=true"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = json.loads(resp.read())
    rows = data["data"]["rows"]

    MID_CAP_MIN = 2_000_000_000

    filtered = []
    for r in rows:
        pct   = parse_pct(r.get("pctchange"))
        price = parse_price(r.get("lastsale"))
        vol   = parse_vol(r.get("volume"))
        mcap  = parse_mcap(r.get("marketCap"))
        if pct is not None and price >= 15 and vol >= 500_000 and mcap >= MID_CAP_MIN:
            r["_pct"]  = pct
            r["_mcap"] = mcap
            filtered.append(r)

    filtered.sort(key=lambda x: x["_pct"], reverse=True)
    gainers = filtered[:5]
    losers  = list(reversed(filtered[-5:]))

    print("Top Gainers:")
    for r in gainers:
        mcap_str = f"${r['_mcap']/1e9:.1f}B"
        reason = fetch_news_reason(r["symbol"], r["name"])
        print(f"  {r['symbol']} {r['pctchange']} -- {r['name']} ({mcap_str}) | {reason}")

    print("Top Losers:")
    for r in losers:
        mcap_str = f"${r['_mcap']/1e9:.1f}B"
        reason = fetch_news_reason(r["symbol"], r["name"])
        print(f"  {r['symbol']} {r['pctchange']} -- {r['name']} ({mcap_str}) | {reason}")

except Exception as e:
    print(f"Movers fetch failed: {e}")
