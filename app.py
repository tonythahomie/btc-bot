import time
import requests
import pandas as pd
import streamlit as st

st.set_page_config(page_title="BTC15 PRO Signals",page_icon="₿",layout="wide")
st.title("₿ BTC15 PRO — Bitcoin 15-minute signals")
st.caption("Coinbase BTC-USD reference • Kalshi / Polymarket US research • signals only • no order execution")

@st.cache_data(ttl=15)
def market_data():
    ticker=requests.get("https://api.exchange.coinbase.com/products/BTC-USD/ticker",timeout=10).json()
    candles=requests.get("https://api.exchange.coinbase.com/products/BTC-USD/candles",params={"granularity":60},timeout=15).json()
    df=pd.DataFrame(candles,columns=["time","low","high","open","close","volume"]).sort_values("time")
    for n in (9,21,50): df[f"ema{n}"]=df.close.ewm(span=n,adjust=False).mean()
    delta=df.close.diff()
    gain=delta.clip(lower=0).ewm(alpha=1/14,adjust=False).mean()
    loss=(-delta.clip(upper=0)).ewm(alpha=1/14,adjust=False).mean()
    df["rsi"]=100-(100/(1+gain/loss.replace(0,1e-12)))
    fast=df.close.ewm(span=12,adjust=False).mean()
    slow=df.close.ewm(span=26,adjust=False).mean()
    df["macd"]=fast-slow
    df["signal"]=df.macd.ewm(span=9,adjust=False).mean()
    tp=(df.high+df.low+df.close)/3
    df["vwap"]=(tp*df.volume).cumsum()/df.volume.cumsum()
    return float(ticker["price"]),df

try:
    price,df=market_data()
    last=df.iloc[-1]
    a,b,c,d=st.columns(4)
    a.metric("Coinbase BTC-USD",f"${price:,.2f}")
    b.metric("RSI (14)",f"{last.rsi:.1f}")
    c.metric("MACD",f"{last.macd:,.2f}")
    bias="UP" if last.ema9>last.ema21 and last.macd>last.signal else "DOWN" if last.ema9<last.ema21 and last.macd<last.signal else "MIXED"
    d.metric("Technical bias",bias)
    st.subheader("15-minute setup monitor")
    st.write("This is a technical bias snapshot, **not a calibrated probability or guaranteed prediction**. The app refreshes data when reloaded.")
    st.metric("EMA structure", "Bullish" if last.ema9>last.ema21 else "Bearish")
    st.metric("Price vs VWAP", "Above" if price>last.vwap else "Below")
    st.line_chart(df.set_index(pd.to_datetime(df.time,unit="s"))[["close","ema9","ema21","ema50","vwap"]].tail(180))
    st.subheader("Contract price calculator")
    with st.sidebar:
        st.header("Risk controls")
        bankroll=st.number_input("Reference bankroll ($)",min_value=0,value=1000,step=50)
        low,high=st.slider("Preferred entry price (¢)",1,99,(20,45))
        min_edge=st.slider("Minimum estimated edge (¢)",0,30,8)
        st.caption("Bankroll is a reference only. No trades are placed.")
    venue=st.selectbox("Venue",["Kalshi","Polymarket US"])
    side=st.radio("Contract side",["UP","DOWN"],horizontal=True)
    ask=st.number_input("Contract ask (¢)",1,99,35)
    fees=st.number_input("Estimated fees + slippage (¢)",0,25,2)
    st.info("Enter the live executable ask you see on the venue. This tool does not yet fetch or verify a specific contract's quote or settlement index.")
    st.write(f"Entry band: {low}–{high}¢ • All-in cost: {ask+fees}¢")
    st.write("Price-band check:", "PASS" if low<=ask<=high else "OUTSIDE BAND")
    st.write("No model probability is available in this deployment yet, so the app will not invent a fair value or call this a trade.")
    st.subheader("Recent Coinbase candles")
    st.dataframe(df.tail(15),use_container_width=True)
except Exception as e:
    st.error(f"Coinbase data unavailable: {e}")
st.caption("Research tool only. Verify venue rules, liquidity, fees and settlement source. Prediction markets involve risk.")
