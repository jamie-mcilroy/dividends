import pandas as pd
import yfinance as yf
import requests
import datetime as dt

SYMBOLS_FILE = "symbols.csv"
OUTPUT_FILE = "dividends_all.csv"
YEARS = 10


def get_dividends_yf(symbol: str, start_date: dt.date) -> pd.DataFrame:
    """Try to fetch dividend history via yfinance."""
    try:
        ticker = yf.Ticker(symbol)
        divs = ticker.dividends
        if divs.empty:
            return pd.DataFrame()
        df = divs.reset_index()
        df.columns = ["Date", "Dividend"]
        df = df[df["Date"].dt.date >= start_date]
        df["Symbol"] = symbol
        return df[["Symbol", "Date", "Dividend"]]
    except Exception as e:
        print(f"⚠️ yfinance failed for {symbol}: {e}")
        return pd.DataFrame()


def get_dividends_fallback(symbol: str, start_date: dt.date) -> pd.DataFrame:
    """Fallback using Yahoo Finance's JSON API if yfinance fails."""
    try:
        url = f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}?interval=1mo&events=div"
        headers = {"User-Agent": "Mozilla/5.0"}
        res = requests.get(url, headers=headers, timeout=10)
        res.raise_for_status()
        data = res.json()

        events = data.get("chart", {}).get("result", [{}])[0].get("events", {})
        dividends = events.get("dividends", {})
        if not dividends:
            return pd.DataFrame()

        rows = []
        for _, entry in dividends.items():
            ts = pd.to_datetime(entry["date"], unit="s")
            if ts.date() >= start_date:
                rows.append({"Symbol": symbol, "Date": ts, "Dividend": entry["amount"]})
        return pd.DataFrame(rows)
    except Exception as e:
        print(f"⚠️ Fallback failed for {symbol}: {e}")
        return pd.DataFrame()


def main():
    start_date = dt.date.today() - dt.timedelta(days=365 * YEARS)
    symbols = (
        pd.read_csv(SYMBOLS_FILE, header=None)[0]
        .astype(str)
        .str.strip()
        .tolist()
    )

    all_divs = []
    for sym in symbols:
        print(f"Fetching {YEARS} years of dividends for {sym}...")
        df = get_dividends_yf(sym, start_date)
        if df.empty:
            print(f"   yfinance empty — trying fallback JSON for {sym}")
            df = get_dividends_fallback(sym, start_date)
        if not df.empty:
            all_divs.append(df)
        else:
            print(f"   ❌ No data found for {sym}")

    if not all_divs:
        print("No dividend data collected.")
        return

    combined = pd.concat(all_divs, ignore_index=True)
    combined = combined.sort_values(["Symbol", "Date"], ascending=[True, True])
    combined["Dividend"] = combined["Dividend"].round(2)

    combined.to_csv(OUTPUT_FILE, index=False)
    print(f"\n✅ Saved {len(combined)} dividend records to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()