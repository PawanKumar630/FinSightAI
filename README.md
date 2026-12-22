# FinSight AI – AI-Powered Stock Market Forecasting and Analysis System

Research NSE equities with up to five years of adjusted OHLCV history. Enter a company name or ticker such as TCS.NS, choose 7, 15 or 30 trading sessions and select **Analyze Stock**. Compare the forecast with recent historical errors before interpreting the result.

## Screenshots

![FinSight AI Streamlit dashboard showing TCS historical prices and a seven-session prediction interval](dashboard.png)

This is a historical screenshot from a live local analysis. Run a new analysis for current data.

## Architecture and features

- `app.py` runs a standalone Streamlit dashboard with Plotly charts, indicator cards, a forecast table and historical and forecast CSV downloads. No separate API service is required.
- `main.py` runs the independent FastAPI and Pydantic API with Uvicorn. It serves the FinSight AI HTML, CSS and JavaScript dashboard from `frontend/`.
- Both call `analysis.py`. The workflow resolves names through aliases and Yahoo search in `stock_data.py`, retrieves yfinance daily data and calculates RSI, MACD, signal, histogram, moving averages and returns in `indicators.py` with Pandas and NumPy.
- `predictor.py` runs [Amazon Chronos-Bolt Small](https://huggingface.co/amazon/chronos-bolt-small) through chronos-forecasting and PyTorch in inference mode. Zero-shot quantiles use closing prices alone. Expected change compares the final median to the latest adjusted close.
- `evaluation.py` tests three consecutive non-overlapping historical windows. Each uses only prior observations. Scikit-learn computes pooled MAE and RMSE in INR and MAPE in percent for Chronos and a last-price baseline.
- `agent.py` calls Gemini through LangChain for optional commentary. Authentication, quota, timeout or connection errors leave the numerical results available.

## Install

Use 64-bit **CPython 3.11**. The Linux x86-64 CPU wheel in requirements.txt targets CPython 3.11 and glibc 2.28 or newer. Use a recent pip. From the project root run these commands with Python 3.11 on PATH.

```sh
python -m venv .venv
```

Activate in Windows PowerShell with `.\.venv\Scripts\Activate.ps1` or in bash with `source .venv/bin/activate`. Then run

```sh
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip check
python -m pytest -q
```

Tests use isolated fixtures. Real requests require network access. If PowerShell blocks activation, use `.\.venv\Scripts\python.exe` in place of `python` after creating the environment.

## Run locally

Start Streamlit and open [localhost:8502](http://localhost:8502).

```sh
python -m streamlit run app.py --server.port 8502
```

For the FastAPI dashboard, run this independently and open [127.0.0.1:8002](http://127.0.0.1:8002).

```sh
python -m uvicorn main:app --host 127.0.0.1 --port 8002
```

GET /health checks the API. GET /api/stock?company=TCS returns historical prices and indicators. POST /api/analyze accepts `{"company":"TCS","horizon":7}`. Interactive API documentation is at /docs. The HTML dashboard uses Plotly from a CDN.

## Gemini and secrets

Local users can copy .env.example to .env if .env does not exist. Set GEMINI_API_KEY privately or leave it empty to run without commentary. The default is gemini-3.5-flash-lite. Keep MODEL_ID set to amazon/chronos-bolt-small. MODEL_DEVICE supports cpu, auto and cuda with compatible hardware and PyTorch. Restart after changing settings.

For Streamlit use the following top-level TOML in Cloud Secrets or an ignored local .streamlit/secrets.toml. Replace the placeholder only in the private settings. Use an empty string for the key to disable Gemini.

```toml
GEMINI_API_KEY = "YOUR_FREE_TIER_GEMINI_API_KEY"
GEMINI_MODEL = "gemini-3.5-flash-lite"
MODEL_DEVICE = "cpu"
```

Use a free-tier project with billing disabled. Each submitted analysis can send a ticker, recent closing prices, indicators, forecast and evaluation summary to Google. All visitors share the configured quota. Restrict app access if necessary. Never upload .env, secrets.toml or model files. If a real key is ever published, revoke it in Google AI Studio, create a replacement and update private settings before restarting.

## Deploy to Streamlit Community Cloud

1. Sign in to [Streamlit Community Cloud](https://share.streamlit.io/) with access to [PawanKumar630/FinSightAI](https://github.com/PawanKumar630/FinSightAI). Choose **Create app** and select GitHub as the source.
2. Choose **Paste GitHub URL** and enter `https://github.com/PawanKumar630/FinSightAI/blob/main/app.py`. Check the settings below.
3. In **Advanced settings**, select Python **3.11** for the pinned Linux CPU build of PyTorch. For optional Gemini commentary, copy the [secrets template](.streamlit/secrets.toml.example) into **Secrets** and enter the key there. You can leave Secrets empty to run forecasts without Gemini.
4. Select **Save**, then **Deploy**. Check the build logs if installation fails. The dashboard runs independently of FastAPI and downloads the model on the first forecast.

| Setting | Value |
| --- | --- |
| Repository | `PawanKumar630/FinSightAI` |
| Branch | `main` |
| Main file path | `app.py` |
| Python version | `3.11` |

### Verify the deployment

Enter **TCS**, choose **7 trading sessions** and select **Analyze Stock**. Check that the forecast table has seven rows. Change the history range and try both CSV downloads. If you configured Gemini, also check the commentary.

See [deployment settings](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy) and [resource limits](https://docs.streamlit.io/deploy/streamlit-community-cloud/manage-your-app).

## Performance and limitations

The first forecast downloads approximately 191 MB of weights from Hugging Face. Streamlit caches one model per process, serializes inference, limits PyTorch to two CPU threads and caches up to 24 market data requests for 15 minutes. Results stay in session state across range changes. Downloads avoid reruns. Analyze Stock deliberately runs a fresh forecast, backtest and optional explanation.

The Windows Streamlit process peaked near 795 MiB working set in local TCS testing. Budget at least 1 to 1.5 GiB as an initial estimate and measure on Linux. Cold starts, cache eviction, concurrent users and library versions can raise usage. Cloud restarts can require fresh downloads. Local testing does not verify cloud capacity.

Yahoo Finance may delay or throttle data. The latest bar may still be forming. Confirm the resolved ticker. Analysis needs at least 50 observations plus three forecast windows. Future sessions are numbered because exchange dates are unverified. The Q10-Q90 interval is nominally 80% and has no guaranteed coverage. Three windows are a small sample. The naive baseline can outperform Chronos. Gemini commentary can contain errors.

FinSight AI is an educational forecasting application. Predictions are uncertain and do not constitute financial or investment advice.

## Contributors

- [Pawan Kumar (@PawanKumar630)](https://github.com/PawanKumar630) updated the README and documented the Streamlit deployment settings, optional Gemini configuration and steps to verify a deployed forecast.
- Satyam Gupta contributed the [initial implementation](https://github.com/PawanKumar630/FinSightAI/commit/b5b343736779f65fd62b9946926bba9da84e95e4), including the forecasting engine, Streamlit dashboard, FastAPI frontend and tests.
