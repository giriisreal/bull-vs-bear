import yfinance as yf


def get_market_data(ticker):
    t = yf.Ticker(ticker)
    info = t.info
    keys = ["longName", "sector", "marketCap", "currentPrice", "trailingPE",
            "forwardPE", "priceToBook", "profitMargins", "revenueGrowth",
            "earningsGrowth", "debtToEquity", "returnOnEquity",
            "fiftyTwoWeekHigh", "fiftyTwoWeekLow"]
    snap = {k: info.get(k) for k in keys}
    hist = t.history(period="1y")["Close"]
    if len(hist) > 1:
        snap["1y_return_pct"] = round((hist.iloc[-1] / hist.iloc[0] - 1) * 100, 1)
    return snap, hist