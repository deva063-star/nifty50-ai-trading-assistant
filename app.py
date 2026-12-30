import streamlit as st
import pandas as pd
from engine import add_indicators, generate_signal, simulate_trade, load_prices

st.set_page_config(page_title="NIFTY 50 Paper Trading Assistant", page_icon="📈", layout="wide")
st.title("📈 NIFTY 50 Paper Trading Assistant")
st.caption("Phase 1 prototype · Paper trading only · No Groww connection · No live orders")

if "cash" not in st.session_state:
    st.session_state.cash = 1000.0
if "trades" not in st.session_state:
    st.session_state.trades = []

with st.sidebar:
    st.header("Daily controls")
    mode = st.radio("Today's mode", ["Analyse market", "Paper trading", "Skip today"], index=1)
    st.divider()
    st.subheader("Simulation settings")
    risk_per_trade = st.number_input("Risk budget per trade (₹)", min_value=1.0, max_value=100.0, value=10.0, step=1.0)
    daily_loss_limit = st.number_input("Daily loss limit (₹)", min_value=1.0, max_value=200.0, value=20.0, step=1.0)
    st.caption("These are simulation controls, not guaranteed loss caps.")

c1, c2, c3 = st.columns(3)
c1.metric("Virtual starting capital", "₹1,000")
c2.metric("Virtual cash balance", f"₹{st.session_state.cash:,.2f}")
c3.metric("Closed paper trades", len(st.session_state.trades))

if mode == "Skip today":
    st.info("Today is marked as skipped. No analysis or simulated trades will be created.")
    st.stop()

st.subheader("Market data")
st.write("Upload a CSV with columns: `date`, `symbol`, `open`, `high`, `low`, `close`, `volume`.")
uploaded = st.file_uploader("Upload OHLCV CSV", type=["csv"])
use_sample = st.checkbox("Use included sample data (illustrative only)", value=uploaded is None)

try:
    if uploaded is not None:
        prices = pd.read_csv(uploaded)
    elif use_sample:
        prices = load_prices("sample_prices.csv")
    else:
        st.warning("Upload a CSV or select sample data.")
        st.stop()
    prices["date"] = pd.to_datetime(prices["date"])
    required = {"date","symbol","open","high","low","close","volume"}
    if not required.issubset(prices.columns):
        st.error("CSV is missing required columns: " + ", ".join(sorted(required - set(prices.columns))))
        st.stop()
except Exception as e:
    st.error(f"Could not load data: {e}")
    st.stop()

st.warning("Sample data is fictional and must not be interpreted as current market prices or trade signals.")
symbols = sorted(prices["symbol"].astype(str).unique())
selected = st.selectbox("Select NIFTY 50 constituent", symbols)
data = add_indicators(prices[prices.symbol.astype(str) == selected].copy()).sort_values("date")
if data.empty:
    st.warning("No rows found for this symbol.")
    st.stop()

latest = data.iloc[-1]
signal, reason = generate_signal(data)
a,b,c,d = st.columns(4)
a.metric("Latest close", f"₹{latest.close:,.2f}")
b.metric("RSI (14)", f"{latest.rsi:.1f}" if pd.notna(latest.rsi) else "—")
c.metric("EMA 20", f"₹{latest.ema20:,.2f}" if pd.notna(latest.ema20) else "—")
d.metric("Signal", signal)

st.write(f"**Signal explanation:** {reason}")
st.line_chart(data.set_index("date")[["close","ema20","ema50"]].dropna())

st.subheader("Paper trade proposal")
entry = float(latest.close)
stop_pct = st.slider("Stop-loss distance (%)", 0.5, 5.0, 1.0, 0.5)
reward_multiple = st.slider("Target risk/reward multiple", 1.0, 4.0, 2.0, 0.5)
stop = entry * (1 - stop_pct/100)
target = entry + (entry-stop)*reward_multiple
qty_by_risk = int(risk_per_trade // max(entry-stop, 0.01))
qty_by_cash = int(st.session_state.cash // entry)
qty = max(0, min(qty_by_risk, qty_by_cash))
p,q,r = st.columns(3)
p.metric("Hypothetical entry", f"₹{entry:,.2f}")
q.metric("Stop-loss", f"₹{stop:,.2f}")
r.metric("Target", f"₹{target:,.2f}")
st.caption(f"Suggested quantity: {qty} share(s), constrained by ₹{risk_per_trade:.0f} risk budget and available virtual cash. Fractional shares are not assumed.")

if mode == "Paper trading":
    disabled = qty < 1 or signal != "BUY"
    if st.button("Record simulated BUY", disabled=disabled, type="primary"):
        cost = qty * entry
        st.session_state.cash -= cost
        st.session_state.trades.append({
            "date": str(latest.date.date()), "symbol": selected, "side": "BUY",
            "quantity": qty, "entry": entry, "stop": stop, "target": target,
            "status": "OPEN", "pnl": 0.0
        })
        st.success(f"Recorded simulated purchase of {qty} share(s) of {selected}.")
    if signal != "BUY":
        st.info("A simulated BUY is disabled unless the rules produce a BUY signal. This avoids forcing trades.")

st.subheader("Paper trade ledger")
if st.session_state.trades:
    st.dataframe(pd.DataFrame(st.session_state.trades), use_container_width=True)
    if st.button("Export trade ledger CSV"):
        ledger = pd.DataFrame(st.session_state.trades).to_csv(index=False).encode()
        st.download_button("Download ledger", ledger, "paper_trade_ledger.csv", "text/csv")
else:
    st.info("No simulated trades recorded yet.")

st.subheader("Important limitations")
st.markdown("""
- This is a local prototype, not a continuously running market scanner.
- It does not connect to Groww, place orders, or send Telegram messages.
- CSV data must come from a lawful, reliable market-data source; verify timestamps and corporate actions.
- The sample data is fictional. Do not use it to make investment decisions.
- The indicator rule is intentionally basic and is not a validated strategy.
""")
