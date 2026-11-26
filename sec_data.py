import re
import requests
from bs4 import BeautifulSoup
from config import SEC_USER_AGENT

H = {"User-Agent": SEC_USER_AGENT}


def get_cik(ticker):
    data = requests.get("https://www.sec.gov/files/company_tickers.json",
                        headers=H, timeout=30).json()
    for row in data.values():
        if row["ticker"].upper() == ticker.upper():
            return str(row["cik_str"]).zfill(10), row["title"]
    raise ValueError(f"Ticker {ticker} not found on SEC (US-listed companies only)")


def latest_10k(cik):
    sub = requests.get(f"https://data.sec.gov/submissions/CIK{cik}.json",
                       headers=H, timeout=30).json()
    r = sub["filings"]["recent"]
    for i, form in enumerate(r["form"]):
        if form == "10-K":
            acc = r["accessionNumber"][i].replace("-", "")
            doc = r["primaryDocument"][i]
            url = f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{acc}/{doc}"
            return url, r["filingDate"][i]
    raise ValueError("No 10-K found (foreign companies file 20-F instead)")


def _section(text, start_pat, end_pat, limit=15000):
    starts = [m.start() for m in re.finditer(start_pat, text, re.I)]
    if not starts:
        return ""
    s = starts[1] if len(starts) > 1 else starts[0]   # first match is usually the table of contents
    m = re.search(end_pat, text[s + 100:], re.I)
    e = s + 100 + m.start() if m else s + limit
    return text[s:min(e, s + limit)]


def get_filing_excerpts(ticker):
    cik, name = get_cik(ticker)
    url, date = latest_10k(cik)
    html = requests.get(url, headers=H, timeout=60).text
    text = BeautifulSoup(html, "html.parser").get_text(" ")
    text = re.sub(r"\s+", " ", text)

    risks = _section(text, r"item\s*1a\.?\s*risk factors", r"item\s*1b")
    mdna = _section(text, r"item\s*7\.?\s*management", r"item\s*7a")
    return {"name": name, "url": url, "date": date,
            "risks": risks or "Not found", "mdna": mdna or "Not found"}