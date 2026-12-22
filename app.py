"""Streamlit entry point. Run from the repository root."""
import os
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from dotenv import load_dotenv
from streamlit.errors import StreamlitSecretNotFoundError

import analysis
import predictor
import stock_data

st.set_page_config(page_title="FinSight AI – AI-Powered Stock Market Forecasting and Analysis System", layout="wide")
# Root-level Streamlit secrets are also exported as environment variables.
try:
    secret_key = st.secrets.get("GEMINI_API_KEY")
except StreamlitSecretNotFoundError:
    secret_key = None
load_dotenv(Path(__file__).resolve().with_name(".env"), encoding="utf-8-sig")
os.environ.setdefault("MODEL_DEVICE", "cpu")
MINT, BLUE, GOLD = "#51DEB0", "#87ADFF", "#F3BB74"


@st.cache_resource(show_spinner=False)
def load_model():
    import torch
    torch.set_num_threads(min(2, os.cpu_count() or 1))
    return predictor.pipeline()


@st.cache_data(ttl=900, max_entries=24, show_spinner=False)
def market(company):
    return stock_data.fetch(company)


def line(fig, x, y, name, color, **options):
    fig.add_scatter(x=x, y=y, name=name, mode="lines", line=dict(color=color),
                    hovertemplate="₹%{y:,.2f}", **options)


def chart(fig, height=340):
    fig.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)",
                      plot_bgcolor="rgba(0,0,0,0)", height=height, margin=dict(l=0, r=10, t=12, b=0),
                      hovermode="x unified", legend=dict(orientation="h", y=-.2),
                      yaxis=dict(tickprefix="₹", gridcolor="rgba(145,173,200,.14)"))
    st.plotly_chart(fig, width="stretch", theme=None, config={"displaylogo": False})


def download(frame, ticker, label):
    st.download_button(f"Download {label} CSV", frame.to_csv(index=False).encode("utf-8"),
                       f"FinSightAI-{ticker}-{label}.csv", "text/csv", on_click="ignore")


def dashboard(data):
    ticker = data["ticker"]
    history = pd.DataFrame(data["history"])
    forecast, scores = data["forecast"], data["evaluation"]
    future = pd.DataFrame(forecast["rows"])
    latest = data["indicators"][-1]
    st.subheader(f"{data['company']} · {ticker}")
    st.caption(f"Yahoo Finance  /  Adjusted prices through {data['as_of']}  /  INR")
    a, b, c = st.columns(3)
    a.metric("Latest close", f"₹{data['latest']:,.2f}", border=True)
    b.metric(f"Session {len(future)} median", f"₹{forecast['final']:,.2f}", border=True)
    c.metric("Expected change", f"{forecast['change']:+.2f}%", border=True)

    left, right = st.columns([3, 2])
    with left:
        with st.container(border=True):
            st.markdown("**Price history**")
            period = st.radio("History range", ["3M", "1Y", "5Y"], index=1, horizontal=True,
                              label_visibility="collapsed")
            dates = pd.to_datetime(history.date)
            recent = dates > dates.iloc[-1] - pd.DateOffset(months={"3M":3, "1Y":12, "5Y":60}[period])
            fig = go.Figure()
            line(fig, dates[recent], history.close[recent], "Adjusted close", BLUE)
            line(fig, dates[recent], pd.DataFrame(data["indicators"]).sma50[recent], "SMA 50", GOLD)
            chart(fig)
            download(history, ticker, "history")
    with right:
        with st.container(border=True):
            st.markdown("**Chronos-Bolt forecast**")
            st.caption(forecast["interval"])
            fig = go.Figure()
            for key, name in [("q10", "Q10"), ("q90", "Q90"), ("q50", "Median")]:
                fill = dict(fill="tonexty", fillcolor="rgba(81,222,176,.18)") if key == "q90" else {}
                line(fig, future.session, future[key], name, MINT if key == "q50" else "#398C80", **fill)
            fig.update_xaxes(title="Future trading session", dtick=1 if len(future) <= 7 else 3)
            chart(fig)
            download(future, ticker, "forecast")

    with st.expander("Forecast table · numbered trading sessions"):
        st.dataframe(future.rename(columns=str.upper).round(2), hide_index=True)
    st.subheader("Technical indicators")
    for group in [[("RSI 14","rsi"), ("MACD","macd"), ("Signal","signal"), ("Histogram","histogram")],
                  [("SMA 20","sma20"), ("SMA 50","sma50"), ("EMA 20","ema20"), ("Daily return","daily_return")]]:
        for col, (name, key) in zip(st.columns(4), group):
            value = latest[key]
            text = "—" if value is None else f"{value:,.2f}" + ("%" if key == "daily_return" else "")
            col.metric(name, text, border=True)
    st.subheader("Historical performance")
    st.caption("Three consecutive holdout windows. Lower errors are better.")
    st.dataframe(pd.DataFrame([scores["chronos"], scores["naive"]],
                 index=["Chronos-Bolt", "Last price"]).rename(
                 columns={"mae":"MAE (₹)", "rmse":"RMSE (₹)", "mape":"MAPE (%)"}).round(3))
    past = pd.DataFrame(scores["rows"])
    fig = go.Figure()
    for key, label, color in [("actual","Actual",BLUE), ("chronos","Chronos-Bolt",MINT),
                              ("naive","Last price",GOLD)]:
        line(fig, past.date, past[key], label, color)
    chart(fig, 300)
    with st.container(border=True):
        st.subheader("Gemini insights")
        if data["analysis"].startswith("AI insights unavailable"):
            st.warning(data["analysis"])
        else:
            st.text(data["analysis"])


st.title("FinSight AI")
st.caption("AI-Powered Stock Market Forecasting and Analysis System  /  NSE equities")
with st.form("research"):
    first, second, third = st.columns([3, 2, 1.4], vertical_alignment="bottom")
    company = first.text_input("Company or NSE ticker", placeholder="TCS, Infosys, HDFC Bank", max_chars=80)
    horizon = second.selectbox("Forecast horizon", [7, 15, 30], format_func=lambda n: f"{n} trading sessions")
    submit = third.form_submit_button("Analyze Stock", type="primary", width="stretch")

if submit:
    st.session_state.pop("result", None)
    with st.status("Preparing analysis…") as status:
        try:
            st.session_state.result = analysis.analyze(
                company.strip().upper(), horizon, fetch=market, prepare=load_model,
                progress=lambda msg: status.update(label=msg), api_key=secret_key)
        except (ValueError, analysis.ForecastUnavailable) as exc:
            status.update(label=str(exc), state="error")
        except stock_data.MarketUnavailable:
            status.update(label="Yahoo Finance unavailable. Please retry later.", state="error")
        else:
            status.update(label="Analysis complete", state="complete")
if "result" in st.session_state:
    dashboard(st.session_state.result)
elif not submit:
    st.info("Enter a company to explore price history, forecast ranges and historical model errors.")
    st.caption("First analysis downloads the model. This may take several minutes.")
with st.expander("About FinSight AI"):
    st.write("FinSight AI uses yfinance, Pandas and NumPy for adjusted NSE prices and indicators. "
             "PyTorch runs Chronos-Bolt on closing prices. Scikit-learn measures historical errors. "
             "Streamlit and Plotly present results. Optional Gemini commentary uses LangChain.")
    st.caption("Market data is cached for 15 minutes. Sessions are numbered because exchange dates are unverified.")
st.caption("FinSight AI is an educational forecasting application. Predictions are uncertain and do not constitute financial or investment advice.")
