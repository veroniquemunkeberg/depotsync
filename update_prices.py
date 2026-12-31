import json
from datetime import datetime, timezone
from pathlib import Path
import yfinance as yf

TICKERS = {
    "DE0005557508": "DTE.DE",     # Deutsche Telekom
    "IE00BKM4GZ66": "IS3N.DE",    # iShares Core MSCI EM IMI
    "DE0006289309": "EXX1.DE",    # iShares EURO STOXX Banks 30-15 (Gino)
    "IE00B8GKDB10": "VGWD.DE",    # Vanguard FTSE All-World High Dividend (Ausschütter)
    "IE00BK5BR626": "VGWE.DE",    # Vanguard FTSE All-World High Dividend (Thesaurierer)
    "IE00B57X3V84": "IUSL.DE",    # iShares Dow Jones Global Leaders Screened
    "IE00BM67HN09": "XDWC.DE",    # Xtrackers MSCI World Consumer Staples
    "IE00BL25JL35": "XDEV.DE",    # Xtrackers MSCI World Quality
    "IE0006WW1TQ4": "EXUS.DE",    # Xtrackers MSCI World ex USA (Mariella)
    "DE000A0F5UH1": "EXXT.DE",    # iShares NASDAQ-100
    "IE00B5BMR087": "SXR8.DE",    # iShares Core S&P 500
    "DE0002635299": "EXSA.DE",    # iShares STOXX Europe 600
    "DE000DK0ECU8": "DK0ECU.DE",  # Deka-GlobalChampions CF (Test, ggf. ohne Treffer)
}

prices = {}
changes = {}

for isin, symbol in TICKERS.items():
    try:
        hist = yf.Ticker(symbol).history(period="5d")
        closes = hist["Close"].dropna() if (hist is not None and "Close" in hist) else []
        if len(closes) >= 1:
            last_close = round(float(closes.iloc[-1]), 4)
            prices[isin] = last_close
            if len(closes) >= 2:
                prev_close = round(float(closes.iloc[-2]), 4)
                diff = round(last_close - prev_close, 4)
                pct = round((diff / prev_close) * 100, 2) if prev_close else 0.0
                changes[isin] = {
                    "price": last_close,
                    "prev_close": prev_close,
                    "diff": diff,
                    "pct": pct,
                }
        else:
            print(f"Warnung: Keine Kursdaten für {isin} ({symbol})")
    except Exception as exc:
        print(f"Warnung bei {isin} ({symbol}): {exc}")

output = {
    "updated_at": datetime.now(timezone.utc).isoformat(),
    "prices": prices,
    "changes": changes,
}

Path("prices.json").write_text(json.dumps(output, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

# Täglichen Snapshot in history.json pflegen
today_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")
history_path = Path("history.json")
history = []
if history_path.exists():
    try:
        loaded = json.loads(history_path.read_text(encoding="utf-8"))
        if isinstance(loaded, list):
            history = loaded
    except Exception:
        history = []

entry = {"date": today_str, "prices": prices}
if history and history[-1].get("date") == today_str:
    history[-1] = entry
else:
    history.append(entry)

history_path.write_text(json.dumps(history, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")