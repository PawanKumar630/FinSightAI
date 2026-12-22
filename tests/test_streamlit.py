from pathlib import Path
from unittest.mock import Mock

import numpy as np
import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

import agent
import evaluation
import predictor
import stock_data


@pytest.fixture
def dashboard(monkeypatch):
    import streamlit as st
    st.cache_data.clear()
    st.cache_resource.clear()
    monkeypatch.setenv("GEMINI_API_KEY", "")
    monkeypatch.setattr(st, "secrets", {})
    quotes = pd.DataFrame({k: np.arange(1., 161.) for k in stock_data.FIELDS},
                          index=pd.bdate_range("2020-01-01", periods=160))
    fetch = Mock(return_value=("TCS.NS", "TCS", quotes))
    monkeypatch.setattr(stock_data, "fetch", fetch)
    monkeypatch.setattr(predictor, "pipeline", Mock())
    infer = Mock(side_effect=lambda s, h: np.tile([1., 2., 3.], (h, 1)))
    monkeypatch.setattr(predictor, "predict", infer)
    monkeypatch.setattr(evaluation, "predict", infer)
    generate = Mock(return_value="Test response")
    monkeypatch.setattr(agent, "generate", generate)
    app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py"), default_timeout=30).run()
    yield app, infer, generate, fetch
    st.cache_data.clear()
    st.cache_resource.clear()


def submit(app):
    app.text_input[0].set_value("TCS")
    app.button[0].click().run()
    assert not app.exception


def test_rerun_and_cache(dashboard):
    app, infer, generate, fetch = dashboard
    submit(app)
    assert "unavailable" in app.warning[0].value
    assert app.title[0].value == "FinSight AI"
    assert len(app.get("plotly_chart")) == 3
    assert len(app.get("download_button")) == 2
    app.radio[0].set_value("5Y").run()
    assert not app.exception and infer.call_count == 4
    generate.assert_not_called()
    submit(app)
    fetch.assert_called_once()
    predictor.pipeline.assert_called_once()


def test_secrets_and_insights(dashboard, monkeypatch):
    import streamlit as st
    app, infer, generate, _ = dashboard
    monkeypatch.setattr(st, "secrets", {"GEMINI_API_KEY": "test-only"})
    submit(app)
    assert app.text[0].value == "Test response"
    app.run()
    generate.assert_called_once()
    assert generate.call_args.args[1] == "test-only"
    assert infer.call_count == 4


def test_model_failure(dashboard):
    app, _, _, _ = dashboard
    predictor.pipeline.side_effect = RuntimeError("download failed")
    submit(app)
    assert "Chronos unavailable" in app.status[0].label
    assert not app.metric


def test_invalid_company(dashboard):
    app, infer, generate, fetch = dashboard
    fetch.side_effect = ValueError("Enter an NSE company name or ticker.")
    app.text_input[0].set_value("!!!")
    app.button[0].click().run()
    assert not app.exception and "Enter an NSE" in app.status[0].label
    infer.assert_not_called()
    generate.assert_not_called()
