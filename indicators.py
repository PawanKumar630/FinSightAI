import numpy as np
import pandas as pd


def indicators(close):
    delta = close.diff()
    gain = delta.clip(lower=0).ewm(alpha=1/14, adjust=False, min_periods=14).mean()
    loss = (-delta.clip(upper=0)).ewm(alpha=1/14, adjust=False, min_periods=14).mean()
    rsi = (100 * gain / (gain + loss)).mask(gain + loss == 0, 50)

    def ema(series, n):
        return series.ewm(span=n, adjust=False, min_periods=n).mean()

    macd = ema(close, 12) - ema(close, 26)
    signal = ema(macd, 9)
    result = pd.DataFrame(dict(rsi=rsi, macd=macd, signal=signal, histogram=macd-signal,
                               sma20=close.rolling(20).mean(), sma50=close.rolling(50).mean(),
                               ema20=ema(close, 20), daily_return=close.pct_change(fill_method=None)*100))
    return result.replace([np.inf, -np.inf], np.nan).astype(object).where(np.isfinite(result), None).to_dict("records")
