from sklearn.metrics import mean_absolute_error, mean_absolute_percentage_error, root_mean_squared_error

from predictor import predict


def metrics(actual, predicted):
    return dict(mae=float(mean_absolute_error(actual, predicted)),
                rmse=float(root_mean_squared_error(actual, predicted)),
                mape=100 * float(mean_absolute_percentage_error(actual, predicted)))


def backtest(close, horizon, origins=3):
    start = len(close) - origins * horizon
    if start < 50:
        raise ValueError(f"Need {50 + origins*horizon} sessions for this backtest.")
    rows = []
    for i in range(start, len(close), horizon):
        past = close.iloc[:i]
        median = predict(past, horizon)[:, 1]
        for (date, actual), predicted in zip(close.iloc[i:i+horizon].items(), median, strict=True):
            rows.append(dict(date=str(date.date()), actual=float(actual),
                             chronos=float(predicted), naive=float(past.iloc[-1])))
    actual = [r["actual"] for r in rows]
    scores = {key: metrics(actual, [r[key] for r in rows]) for key in ("chronos", "naive")}
    return dict(rows=rows, origins=origins, **scores,
                mae_improvement=scores["naive"]["mae"] - scores["chronos"]["mae"])
