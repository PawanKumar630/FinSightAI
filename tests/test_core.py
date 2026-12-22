import json
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest
import torch
from fastapi.testclient import TestClient

import agent
import evaluation
import main
import predictor
import stock_data as market
from indicators import indicators


@pytest.fixture
def frame():
    return pd.DataFrame({k: np.arange(1., 161.) for k in market.FIELDS},
                        index=pd.bdate_range("2022-01-01", periods=160))


@pytest.fixture
def client(monkeypatch, frame):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.setattr(market.yf, "Ticker", lambda ticker: SimpleNamespace(
        history=lambda **kwargs: frame, history_metadata={}))
    def quantiles(values, prediction_length, quantile_levels):
        assert quantile_levels == [.1, .5, .9]
        return (values[-1] + torch.tensor([[[-1., 0., 1.]]])).repeat(1, prediction_length, 1), None
    monkeypatch.setattr(predictor, "pipeline", lambda: SimpleNamespace(predict_quantiles=quantiles))
    return TestClient(main.app)


@pytest.mark.parametrize("company,code", [("Reliance","RELIANCE"), ("Infosys","INFY"),
    ("TCS.NS","TCS"), ("HDFC Bank","HDFCBANK"), ("SBI","SBIN"), ("abc.ns","ABC")])
def test_names(company, code):
    assert market.resolve(company)[0] == code + ".NS"


def test_clean(frame):
    raw = pd.concat([frame.iloc[::-1], frame.tail(1)])
    raw.columns = pd.MultiIndex.from_product([raw.columns, ["TCS.NS"]])
    raw.iloc[5, 2] = np.nan
    result = market.clean(raw)
    assert len(result) == 159 and result.index.is_monotonic_increasing
    with pytest.raises(ValueError):
        market.clean(frame.head())


def test_indicators(frame):
    rows = indicators(frame.Close)
    json.dumps(rows, allow_nan=False)
    assert rows[0]["rsi"] is None and rows[-1]["rsi"] == 100
    assert rows[-1]["sma50"] == 135.5
    assert rows[-1]["macd"] == pytest.approx(7, abs=.01)
    assert rows[-1]["daily_return"] == pytest.approx(100/159)


def test_origins(frame, monkeypatch):
    seen = []
    def predict(past, h):
        seen.append(len(past))
        return np.repeat(past.iloc[-1], h*3).reshape(h, 3)
    monkeypatch.setattr(evaluation, "predict", predict)
    result = evaluation.backtest(frame.Close, 7)
    assert seen == [139,146,153]
    assert result["naive"] == result["chronos"]
    assert result["naive"]["mae"] == 4
    assert result["naive"]["rmse"] == pytest.approx(20**.5)
    assert evaluation.metrics([100], [90])["mape"] == 10


@pytest.mark.parametrize("h", [7,15,30])
def test_analyze(client, h):
    response = client.post("/api/analyze", json={"company":"TCS","horizon":h})
    assert response.status_code == 200
    data = response.json()
    assert len(data["evaluation"]["rows"]) == 3*h
    assert len(data["forecast"]["rows"]) == h
    assert all(r["q10"] <= r["q50"] <= r["q90"] for r in data["forecast"]["rows"])
    assert "unavailable" in data["analysis"] == agent.explain({})


def test_api(client, monkeypatch):
    assert client.get("/health").json()["status"] == "ok"
    assert "/static/script.js" in client.get("/").text
    assert "/api/analyze" in client.get("/static/script.js").text
    assert client.get("/static/style.css").is_success
    assert client.get("/api/stock?company=SBI").json()["latest"] == 160
    assert client.get("/api/stock?company=!!!").status_code == 422
    assert client.post("/api/analyze", json={"company":"TCS","horizon":8}).status_code == 422
    monkeypatch.setattr(market.yf, "Search", lambda *a, **kw: SimpleNamespace(quotes=[]))
    assert client.get("/api/stock?company=Missing+Company").status_code == 422
    monkeypatch.setattr(market.yf, "Ticker", lambda t: None)
    assert client.get("/api/stock?company=TCS").status_code == 502


@pytest.mark.parametrize("bad", [torch.zeros(1,6,3),torch.tensor([[[3.,2.,1.]]]*7).transpose(0,1)])
def test_bad_quantiles(client, monkeypatch, bad):
    monkeypatch.setattr(predictor, "pipeline", lambda: SimpleNamespace(
        predict_quantiles=lambda *a, **kw: (bad,None)))
    assert client.post("/api/analyze", json={"company":"TCS","horizon":7}).status_code == 503


@pytest.mark.parametrize("code,category", [(400,"rejected"), (401,"authentication"),
    (403,"denied"), (404,"model unavailable"), (429,"quota"), (503,"temporarily")])
def test_gemini_errors(client, monkeypatch, caplog, code, category):
    monkeypatch.setenv("GEMINI_API_KEY", "private-test-value")

    def reject(prompt, key):
        error = RuntimeError(key)
        error.code = code
        raise RuntimeError("wrapped " + key) from error

    monkeypatch.setattr(agent, "generate", reject)
    response = client.post("/api/analyze", json={"company":"TCS","horizon":7})
    assert response.status_code == 200
    assert category in response.json()["analysis"]
    assert len(response.json()["forecast"]["rows"]) == 7
    assert str(code) in caplog.text
    assert "private-test-value" not in caplog.text + response.text


def test_gemini_connectivity(caplog):
    assert "timed out" in agent.failure(TimeoutError("secret"))
    assert "Cannot connect" in agent.failure(ConnectionError("secret"))
    assert "secret" not in caplog.text


def test_project_identity(client):
    title = "FinSight AI \u2013 AI-Powered Stock Market Forecasting and Analysis System"
    assert client.get("/openapi.json").json()["info"]["title"] == title
    assert title in client.get("/docs").text
    assert f"<title>{title}</title>" in client.get("/").text
