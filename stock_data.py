import re

import numpy as np
import pandas as pd
import yfinance as yf


class MarketUnavailable(Exception):
    pass


COMPANIES = {
    "RELIANCE": "Reliance Industries", "TCS": "Tata Consultancy Services",
    "INFY": "Infosys", "HDFCBANK": "HDFC Bank", "SBIN": "State Bank of India",
    "ICICIBANK": "ICICI Bank", "WIPRO": "Wipro", "ITC": "ITC",
}
yf.config.debug.hide_exceptions = False
FIELDS = ["Open", "High", "Low", "Close", "Volume"]


def resolve(company):
    key = re.sub(r"\s+(LIMITED|LTD\.?)$", "", company.strip().upper())
    if not re.fullmatch(r"[A-Z0-9][A-Z0-9 &.'()-]{0,79}", key):
        raise ValueError("Enter an NSE company name or ticker.")
    base = key.removesuffix(".NS")
    aliases = {"SBI": "SBIN", "RELIANCE": "RELIANCE"}
    aliases.update({name.upper(): code for code, name in COMPANIES.items()})
    code = aliases.get(base, base)
    if code in COMPANIES:
        return code + ".NS", COMPANIES[code]
    direct = re.fullmatch(r"[A-Z0-9&-]{1,30}", base)
    if direct and key.endswith(".NS"):
        return key, base
    try:
        quotes = yf.Search(key, max_results=20, news_count=0, timeout=10).quotes
    except Exception as exc:
        if direct:
            return base + ".NS", base
        raise MarketUnavailable from exc
    for q in quotes:
        symbol = q.get("symbol", "")
        name = q.get("longname") or q.get("shortname") or symbol
        if symbol.endswith(".NS") and q.get("quoteType") == "EQUITY":
            if symbol == base + ".NS" or name.upper().startswith(key):
                return symbol, name
    if direct:
        return base + ".NS", base
    raise ValueError("No matching NSE equity found. Try its ticker.")


def clean(frame):
    frame = frame.copy()
    if isinstance(frame.columns, pd.MultiIndex):
        level = next(i for i, labels in enumerate(frame.columns.levels) if "Close" in labels)
        frame.columns = frame.columns.get_level_values(level)
    frame.index = pd.to_datetime(frame.index, errors="coerce").tz_localize(None).normalize()
    frame = frame[FIELDS].apply(pd.to_numeric, errors="coerce")
    frame = frame.replace([np.inf, -np.inf], np.nan).dropna()
    frame = frame[frame.index.notna() & (frame.Close > 0) & (frame.Volume >= 0)]
    frame = frame[~frame.index.duplicated(keep="last")].sort_index()
    if len(frame) < 50:
        raise ValueError("At least 50 complete daily observations are required.")
    return frame


def fetch(company):
    ticker, name = resolve(company)
    try:
        stock = yf.Ticker(ticker)
        raw = stock.history(period="5y", interval="1d", auto_adjust=True,
                            actions=False, timeout=15)
        meta = stock.history_metadata
    except (yf.exceptions.YFPricesMissingError, yf.exceptions.YFTzMissingError) as exc:
        raise ValueError("No prices available. Check the NSE ticker or retry later.") from exc
    except Exception as exc:
        raise MarketUnavailable from exc
    if raw.empty or meta.get("instrumentType", "EQUITY") != "EQUITY":
        raise ValueError("No NSE equity history found.")
    return ticker, meta.get("longName") or meta.get("shortName") or name, clean(raw)
