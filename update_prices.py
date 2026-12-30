import json
from datetime import datetime, timezone
import yfinance as yf

# Mapping von ISIN / Kennung auf Yahoo Finance Ticker (Xetra / DE)
TICKERS = {
    "DE0005557508": "DTE.DE",      # Deutsche Telekom AG
    "DE000DK0ECU8": "0P0000A5B7.F",# Deka-GlobalChampions CF (Fallback: manuell prüfen)
    # ETFs (Beispiele für Xetra .DE – ggf. an deine exakten ISINs/Ticker anpassen)
    "IE00BKM4GZ66": "IS3N.DE",     # iShares Core MSCI EM IMI
    "DE0006289309": "EXV1.DE",     # iShares EURO STOXX Banks 30-15
    "IE00B8GKDB10": "VGWD.DE",     # Vanguard FTSE All-World High Div. Yield
    "IE00BM67HN09": "XDWS.DE",     # Xtrackers MSCI World Consumer Staples
    "IE00BL25JL35": "XDEQ.DE",     # Xtrackers MSCI World Quality
    "IE0006WW1TQ4": "EXUS.DE",     # Xtrackers MSCI World ex USA
    "DE000A0F5UH1": "EXXT.DE",     # (Falls abweichend: bitte Ticker prüfen)
    "IE00B5BMR087": "SXR8.DE",     # iShares Core S&P 500
    "DE0002635299": "EXX5.DE",     # iShares Dow Jones Global Leaders / Stoxx
}

def main():
    prices = {}
    errors = []

    for isin, ticker in TICKERS.items():
        try:
            t = yf.Ticker(ticker)
            hist = t.history(period="2d")
            if not hist.empty:
                last_price = round(float(hist["Close"].iloc[-1]), 4)
                prices[isin] = last_price
                print(f"OK: {isin} ({ticker}) -> {last_price} EUR")
            else:
                errors.append(f"Keine Daten für {isin} ({ticker})")
        except Exception as e:
            errors.append(f"Fehler bei {isin} ({ticker}): {e}")

    output = {
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "prices": prices,
    }

    with open("prices.json", "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2, ensure_ascii=False)

    print(f"\nGespeichert: {len(prices)} Kurse in prices.json")
    if errors:
        print("Hinweise/Fehler:")
        for err in errors:
            print(" -", err)

if __name__ == "__main__":
    main()
