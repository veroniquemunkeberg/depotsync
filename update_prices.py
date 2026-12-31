import json
import math
from datetime import datetime, timezone
import yfinance as yf

TICKERS = {
    "DE0005557508": "DTE.DE",      # Deutsche Telekom
    "IE00BKM4GZ66": "IS3N.DE",     # iShares Core MSCI EM IMI
    "DE0006289309": "EXX1.DE",     # iShares EURO STOXX Banks 30-15 (Gino)
    "IE00B8GKDB10": "VGWD.DE",     # Vanguard FTSE All-World High Dividend
    "IE00BM67HN09": "XDWC.DE",     # Xtrackers MSCI World Consumer Staples
    "IE00BL25JL35": "XDEV.DE",     # Xtrackers MSCI World Quality
    "IE0006WW1TQ4": "EXUS.DE",     # Xtrackers MSCI World ex USA (Mariella)
    "DE000A0F5UH1": "EXXT.DE",     # iShares NASDAQ-100
    "IE00B5BMR087": "SXR8.DE",     # iShares Core S&P 500
    "DE0002635299": "EXSA.DE",     # iShares STOXX Europe 600
    "DE000DK0ECU8": "DK0ECU.DE",   # Deka-GlobalChampions CF (Test, ggf. ohne Treffer)
}

prices = {}
changes = {}

for isin, symbol in TICKERS.items():
    try:
        hist = yf.Ticker(symbol).history(period="5d")
        closes = hist["Close"].dropna()
        if not closes.empty:
            latest = float(closes.iloc[-1])
            if not math.isnan(latest) and latest > 0:
                prices[isin] = round(latest, 2)
                if len(closes) >= 2:
                    prev = float(closes.iloc[-2])
                    if prev > 0:
                        diff = latest - prev
                        pct = (diff / prev) * 100
                        changes[isin] = {
                            "price": round(latest, 2),
                            "prev_close": round(prev, 2),
                            "diff": round(diff, 2),
                            "pct": round(pct, 2),
                        }
    except Exception as exc:
        print(f"Warnung bei {isin} ({symbol}): {exc}")

payload = {
    "updated_at": datetime.now(timezone.utc).isoformat(),
    "prices": prices,
    "changes": changes,
}

with open("prices.json", "w", encoding="utf-8") as f:
    json.dump(payload, f, indent=2, ensure_ascii=False)
    
history_file = "history.json"
try:
    with open(history_file, "r", encoding="utf-8") as f:
        history = json.load(f)
except Exception:
    history = []

today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
entry = {"date": today, "prices": prices}
history = [h for h in history if h.get("date") != today]
history.append(entry)
history = history[-180:]  # max. ~6 Monate

with open(history_file, "w", encoding="utf-8") as f:
    json.dump(history, f, indent=2, ensure_ascii=False)