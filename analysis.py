"""Shared orchestration for the HTTP and Streamlit entry points."""
import agent
import predictor
import stock_data
from evaluation import backtest
from indicators import indicators


class ForecastUnavailable(Exception):
    pass


def snapshot(company, fetch=stock_data.fetch):
    ticker, name, frame = fetch(company)
    history = frame.rename(columns=str.lower)
    history["date"] = frame.index.strftime("%Y-%m-%d")
    return dict(company=name, ticker=ticker, currency="INR", latest=float(frame.Close.iloc[-1]),
                as_of=history.date.iloc[-1], history=history.to_dict("records"),
                indicators=indicators(frame.Close)), frame.Close


def analyze(company, horizon, *, fetch=stock_data.fetch, prepare=None,
            progress=lambda message: None, api_key=None):
    progress("Fetching adjusted prices and computing indicators")
    data, close = snapshot(company, fetch)
    if horizon not in (7, 15, 30) or len(close) < 50 + 3*horizon:
        raise ValueError(f"Need {50 + 3*horizon} trading sessions for this horizon.")
    try:
        progress("Loading Chronos-Bolt Small and forecasting")
        if prepare:
            prepare()
        data["forecast"] = predictor.forecast(close, horizon)
        progress("Backtesting three historical windows")
        data["evaluation"] = backtest(close, horizon)
    except Exception as exc:
        raise ForecastUnavailable("Chronos unavailable. Check model download, memory and device, then retry.") from exc
    progress("Preparing Gemini insights")
    data["analysis"] = agent.explain(data, api_key=api_key)
    return data
