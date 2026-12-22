import os
from functools import lru_cache
from threading import Lock

import numpy as np

_lock = Lock()


@lru_cache(maxsize=1)
def pipeline():
    import torch
    from chronos import BaseChronosPipeline

    model = os.getenv("MODEL_ID") or "amazon/chronos-bolt-small"
    if model != "amazon/chronos-bolt-small":
        raise ValueError("Unsupported model")
    device = os.getenv("MODEL_DEVICE", "auto")
    if device == "auto":
        device = "cuda" if torch.cuda.is_available() else "cpu"
    if device not in ("cpu", "cuda"):
        raise ValueError("Unsupported device")
    return BaseChronosPipeline.from_pretrained(model, device_map=device)


def predict(close, horizon):
    if horizon not in (7, 15, 30):
        raise ValueError("Unsupported horizon")
    with _lock:
        import torch
        with torch.inference_mode():
            values = torch.tensor(close.to_numpy(), dtype=torch.float32)
            result, _ = pipeline().predict_quantiles(
                values, prediction_length=horizon, quantile_levels=[0.1, 0.5, 0.9])
            q = result.float().cpu().numpy()
    if q.shape != (1, horizon, 3) or not np.isfinite(q).all() or (np.diff(q, axis=2) < 0).any():
        raise RuntimeError("Invalid Chronos quantiles")
    return q[0]


def forecast(close, horizon):
    q = predict(close, horizon)
    final = float(q[-1, 1])
    return dict(final=final, change=100 * (final / float(close.iloc[-1]) - 1),
                interval="Nominal 80% prediction interval (Q10–Q90), coverage is not guaranteed.",
                rows=[dict(session=i, q10=a, q50=b, q90=c)
                      for i, (a, b, c) in enumerate(q.tolist(), 1)])
