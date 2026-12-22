
# FinSight AI – AI-Powered Stock Market Forecasting and Analysis System

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://finsightai-qgha5uungasu5mfowz59tu.streamlit.app/)
![Python](https://img.shields.io/badge/Python-3.11-blue)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-red)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-green)
![PyTorch](https://img.shields.io/badge/PyTorch-AI-orange)

## 🚀 Live Demo

**Access the application:** [FinSight AI Live Dashboard](https://finsightai-qgha5uungasu5mfowz59tu.streamlit.app/)

Explore AI-powered stock market forecasting, interactive charts, technical indicators, historical backtesting and Gemini-powered market insights directly in your browser.

No local installation is required to access the deployed application.

---

## 📌 Project Overview

FinSight AI is an AI-powered stock market forecasting and analysis system designed for Indian NSE-listed equities.

The application uses Amazon Chronos-Bolt Small for time-series forecasting and Google Gemini for optional AI-generated financial commentary.

Research NSE equities with up to five years of adjusted OHLCV history. Enter a company name or ticker such as TCS.NS, choose 7, 15 or 30 trading sessions and select **Analyze Stock**.

Compare forecasts with recent historical errors before interpreting the results.

## 📸 Dashboard Screenshot

![FinSight AI Dashboard](dashboard.png)

This screenshot represents a historical local analysis. Run a new analysis to obtain current data.

## ✨ Key Features

- NSE company name and ticker search.
- Up to five years of historical OHLCV data.
- AI-powered stock price forecasting.
- 7, 15 and 30 trading-session predictions.
- Interactive Plotly charts.
- Q10, Q50 and Q90 forecast quantiles.
- Nominal 80% prediction intervals.
- Technical indicator analysis.
- Historical backtesting.
- Naive baseline comparison.
- Gemini-powered market commentary.
- Historical and forecast CSV downloads.
- Streamlit and FastAPI dashboards.
- CPU-compatible model inference.
- Secure API key management.

## 🛠️ Technology Stack

| Category | Technologies |
| --- | --- |
| Programming Language | Python |
| Streamlit Dashboard | Streamlit, Plotly |
| Web Frontend | HTML, CSS, JavaScript |
| Backend | FastAPI, Uvicorn, Pydantic |
| AI Forecasting | Amazon Chronos-Bolt Small |
| Deep Learning | PyTorch, Transformers |
| LLM Integration | Google Gemini, LangChain |
| Data Processing | Pandas, NumPy |
| Market Data | Yahoo Finance, yfinance |
| Model Evaluation | Scikit-learn |
| Testing | Pytest |
| Deployment | Streamlit Community Cloud |
| Version Control | Git, GitHub |

## 🏗️ System Architecture

```text
                 User
                   |
        +----------+----------+
        |                     |
   Streamlit Dashboard    Web Dashboard
        |                     |
      app.py                main.py
        |                     |
        +----------+----------+
                   |
              analysis.py
                   |
        +----------+----------+
        |          |          |
   Market Data  Indicators  Forecasting
    yfinance    Pandas      Chronos-Bolt
                              |
                         Backtesting
                              |
                         Gemini AI
                              |
                       Final Analysis
```

Both application interfaces share the same underlying analysis workflow.

## 🧠 AI Forecasting Model

FinSight AI uses the pretrained:

**Amazon Chronos-Bolt Small**

Model repository:
https://huggingface.co/amazon/chronos-bolt-small

The model performs zero-shot time-series forecasting using historical closing prices.

### Forecasting capabilities

- 7 trading sessions.
- 15 trading sessions.
- 30 trading sessions.
- Q10 lower forecast quantile.
- Q50 median forecast.
- Q90 upper forecast quantile.
- Expected percentage price change.

The expected change compares the final median forecast with the latest adjusted closing price.

The model does not require custom training for each stock.

## 📊 Technical Indicators

| Indicator | Description |
| --- | --- |
| RSI | Relative Strength Index |
| MACD | Moving Average Convergence Divergence |
| Signal Line | Exponential moving average of MACD |
| MACD Histogram | Difference between MACD and signal line |
| SMA 20 | 20-session Simple Moving Average |
| SMA 50 | 50-session Simple Moving Average |
| EMA 20 | 20-session Exponential Moving Average |
| Returns | Historical percentage price changes |

Technical indicators are calculated separately from the Chronos forecasting model.

## 📈 Model Evaluation

The application performs chronological backtesting using three consecutive, non-overlapping historical windows.

Each forecast uses only observations available before its evaluation window.

Evaluation metrics include:

- Mean Absolute Error (MAE).
- Root Mean Squared Error (RMSE).
- Mean Absolute Percentage Error (MAPE).

Chronos forecasts are compared against a naive last-price baseline.

The baseline can outperform Chronos in certain market conditions. The application reports these results without artificially favoring the AI model.

## 🤖 Gemini AI Integration

Google Gemini is integrated through LangChain to provide optional natural-language commentary.

Gemini receives computed information such as:

- Stock ticker.
- Recent closing prices.
- Technical indicators.
- Forecast results.
- Historical evaluation metrics.

Gemini explains the numerical results rather than generating the stock price forecasts itself.

If authentication, quota, timeout or connection errors occur, numerical forecasting remains available.

## 📂 Project Structure

```text
FinSightAI/
├── .streamlit/
│   ├── config.toml
│   └── secrets.toml.example
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── script.js
├── tests/
│   ├── test_core.py
│   └── test_streamlit.py
├── app.py
├── analysis.py
├── main.py
├── agent.py
├── stock_data.py
├── indicators.py
├── predictor.py
├── evaluation.py
├── dashboard.png
├── requirements.txt
├── README.md
├── .env.example
└── .gitignore
```

## ⚙️ Installation

Use 64-bit Python 3.11.

The pinned Linux CPU PyTorch wheel targets CPython 3.11 and glibc 2.28 or newer.

### 1. Clone the repository

```bash
git clone https://github.com/PawanKumar630/FinSightAI.git
cd FinSightAI
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the environment

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Linux or macOS:

```bash
source .venv/bin/activate
```

### 4. Install dependencies

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip check
```

## 🔑 Environment Configuration

Copy `.env.example` to `.env` if it does not already exist.

Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Configure the following variables privately:

```env
GEMINI_API_KEY=YOUR_GEMINI_API_KEY
GEMINI_MODEL=gemini-3.5-flash-lite
MODEL_ID=amazon/chronos-bolt-small
MODEL_DEVICE=cpu
```

Generate a Gemini API key from:

https://aistudio.google.com/apikey

Gemini integration is optional. Leave the API key empty to use numerical forecasting without AI commentary.

Never upload private API keys or `.env` files to GitHub.

## ▶️ Run Locally

### Streamlit Dashboard

```bash
python -m streamlit run app.py --server.port 8502
```

Open:

http://localhost:8502

### FastAPI Dashboard

```bash
python -m uvicorn main:app --host 127.0.0.1 --port 8002
```

Open:

http://127.0.0.1:8002

Both interfaces can run independently.

## 🔌 API Endpoints

| Method | Endpoint | Description |
| --- | --- | --- |
| GET | `/` | Web dashboard |
| GET | `/health` | API health check |
| GET | `/api/stock?company=TCS` | Historical data and indicators |
| POST | `/api/analyze` | Complete stock analysis |
| GET | `/docs` | Interactive API documentation |

Example analysis request:

```json
{
  "company": "TCS",
  "horizon": 7
}
```

## 🧪 Testing

Run automated tests:

```bash
python -m pytest -q
```

Check dependency compatibility:

```bash
python -m pip check
```

The project reported 27 passing automated tests during local verification.

Real market data retrieval and model downloads require an internet connection.

## ☁️ Streamlit Cloud Deployment

The application is available at:

https://finsightai-qgha5uungasu5mfowz59tu.streamlit.app/

To create your own deployment:

1. Open https://share.streamlit.io/.
2. Sign in with GitHub.
3. Select Create app.
4. Select the GitHub repository.
5. Configure the deployment settings.
6. Add optional Gemini credentials.
7. Click Deploy.

### Deployment Settings

| Setting | Value |
| --- | --- |
| Repository | PawanKumar630/FinSightAI |
| Branch | main |
| Main file | app.py |
| Python version | 3.11 |
| Model device | CPU |

### Streamlit Secrets

Open Advanced settings and add:

```toml
GEMINI_API_KEY = "YOUR_GEMINI_API_KEY"
GEMINI_MODEL = "gemini-3.5-flash-lite"
MODEL_DEVICE = "cpu"
```

Keep actual credentials private.

All visitors share the configured Gemini API quota. Use a free-tier project with billing disabled if you want to avoid paid API usage.

The forecasting model downloads automatically when the first analysis is requested.

### Deployment Verification

- Search for TCS.
- Select seven trading sessions.
- Click Analyze Stock.
- Verify the forecast table contains seven rows.
- Check historical and forecast charts.
- Test both CSV downloads.
- Verify Gemini commentary if configured.

## ⚡ Performance Optimization

- Streamlit resource caching for the forecasting model.
- Market data caching for 15 minutes.
- Maximum of 24 cached market data requests.
- Session state for preserving analysis results.
- CPU-compatible PyTorch inference.
- Maximum of two CPU inference threads.
- Serialized model access.
- Efficient CSV downloads.
- No separate backend server required for Streamlit.
- No database required.
- No dedicated GPU required.

The first forecast downloads approximately 191 MB of model weights.

Local Windows testing recorded approximately 795 MiB of peak Streamlit working-set memory. An initial RAM budget of 1–1.5 GiB is recommended as an estimate.

Actual cloud resource consumption may vary.

## ⚠️ Limitations

- Stock market predictions are inherently uncertain.
- Yahoo Finance may delay or throttle requests.
- Gemini commentary may contain inaccuracies.
- The nominal 80% prediction interval does not guarantee future coverage.
- The naive baseline may outperform Chronos.
- Cloud cold starts may require additional loading time.
- Future trading sessions are numbered because exact exchange dates are unverified.
- Multiple concurrent users may increase response times.
- Local test results do not guarantee cloud runtime compatibility.

## 🔒 Security

- API keys are stored privately.
- Environment files are excluded from Git.
- Streamlit private secrets are excluded.
- Virtual environments are excluded.
- Model weights and caches are excluded.
- Missing Gemini credentials do not prevent numerical forecasting.

If an API key is accidentally published, revoke it immediately and generate a replacement.

## 👥 Contributors

- **[Pawan Kumar (@PawanKumar630)](https://github.com/PawanKumar630)** — Project documentation, Streamlit deployment configuration, Gemini configuration guidance and deployment verification instructions.

- **Satyam Gupta** — Initial implementation, forecasting engine, Streamlit dashboard, FastAPI frontend and automated tests. [Initial contribution](https://github.com/PawanKumar630/FinSightAI/commit/b5b343736779f65fd62b9946926bba9da84e95e4).

## 📚 References

- [Amazon Chronos-Bolt](https://huggingface.co/amazon/chronos-bolt-small)
- [Streamlit Documentation](https://docs.streamlit.io/)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Google AI Studio](https://aistudio.google.com/)
- [PyTorch](https://pytorch.org/)
- [LangChain](https://www.langchain.com/)

## 📢 Disclaimer

FinSight AI is developed for educational and research purposes.

The forecasts and AI-generated commentary do not constitute financial or investment advice. Users should independently evaluate market conditions before making financial decisions.

---

**FinSight AI — Intelligent Forecasting. Data-Driven Insights.**

[🚀 Launch FinSight AI](https://finsightai-qgha5uungasu5mfowz59tu.streamlit.app/)
