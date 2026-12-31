import json
import math
from datetime import datetime, timezone
import yfinance as yf

TICKERS = {
    "DE0005557508": "DTE.DE",   # Deutsche Telekom
    "IE00BKM4GZ66": "IS3N.DE",  # iShares Core MSCI EM IMI
    "DE0006289309": "EXS1.DE",  # iShares Core DAX
    "IE00B8GKDB10": "VGWD.DE",  # Vanguard FTSE All-World High Dividend
    "IE00BM67HN09": "XDWC.DE",  # Xtrackers MSCI World Consumer Staples
    "IE00BL25JL35": "XDEV.DE",  # Xtrackers MSCI World Value
    "IE0006WW1TQ4": "SPYL.DE",  # SPDR S&P 500
    "DE000A0F5UH1": "EXXT.DE",  # iShares NASDAQ-100 / STOXX
    "IE00B5BMR087": "SXR8.DE",  # iShares Core S&P 500
    "DE0002635299": "EXSA.DE",  # iShares STOXX Europe 600
}

prices = {}
changes = {}

for isin, symbol in TICKERS.items():
    try:
        hist = yf.Ticker(symbol).history(period="10d")
        closes = hist["Close"].dropna()
        if not closes.empty:
            latest = float(closes.iloc[-1])
            if not math.isnan(latest):
                prices[isin] = round(latest, 2)
                if len(closes) >= 2:
                    prev = float(closes.iloc[-2])
                    diff = latest - prev
                    pct = (diff / prev) * 100 if prev else 0.0
                    changes[isin] = {
                        "price": round(latest, 2),
                        "prev_close": round(prev, 2),
                        "diff": round(diff, 2),
                        "pct": round(pct, 2),
                    }
                print(f"{isin} ({symbol}): {prices[isin]} €")
    except Exception as e:
        print(f"Fehler bei {isin} ({symbol}): {e}")

output = {
    "updated_at": datetime.now(timezone.utc).isoformat(),
    "prices": prices,
    "changes": changes,
}

with open("prices.json", "w", encoding="utf-8") as f:
    json.dump(output, f, indent=2, ensure_ascii=False)