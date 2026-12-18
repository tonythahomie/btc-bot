# BTC15 PRO Signals

A Streamlit website for BTC 15-minute technical monitoring. Coinbase BTC-USD is the reference feed.

## Run locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Features
- Coinbase BTC-USD ticker and 1-minute candles
- EMA 9/21/50, RSI, MACD and VWAP
- Technical bias snapshot and chart
- Kalshi / Polymarket US contract ask calculator with preferred 20–45¢ band
- No live orders, wallet connection or exchange credentials

## Limitations
This first website version has no calibrated prediction model or verified automatic contract discovery. It does not claim an accuracy rate or generate a fair probability. Coinbase price may differ from a venue's settlement index.

## Hosting
The included Render configuration can host a demo, but Render's free web service may sleep. For always-on operation, provision an eligible free VM (for example Oracle Cloud Always Free, subject to capacity and account limits) and configure the service. A free tier is not guaranteed forever.
