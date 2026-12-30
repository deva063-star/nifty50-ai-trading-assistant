import pandas as pd

def load_prices(path):
    return pd.read_csv(path)

def add_indicators(df):
    df = df.sort_values("date").copy()
    close = pd.to_numeric(df["close"], errors="coerce")
    df["ema20"] = close.ewm(span=20, adjust=False).mean()
    df["ema50"] = close.ewm(span=50, adjust=False).mean()
    delta = close.diff()
    gain = delta.clip(lower=0).rolling(14).mean()
    loss = -delta.clip(upper=0).rolling(14).mean()
    rs = gain / loss.replace(0, pd.NA)
    df["rsi"] = 100 - (100 / (1 + rs))
    df["avg_volume20"] = pd.to_numeric(df["volume"], errors="coerce").rolling(20).mean()
    return df

def generate_signal(df):
    if len(df) < 50:
        return "WAIT", "At least 50 daily observations are required for this basic EMA rule."
    row = df.iloc[-1]
    prev = df.iloc[-2]
    if pd.isna(row.ema20) or pd.isna(row.ema50) or pd.isna(row.rsi):
        return "WAIT", "Indicators are not yet available."
    if row.close > row.ema20 > row.ema50 and 50 <= row.rsi <= 68 and row.volume > row.avg_volume20:
        return "BUY", "Close is above rising EMA trend, RSI is in a moderate momentum band, and volume exceeds its 20-day average."
    if row.close < row.ema20 < row.ema50 and row.rsi < 45:
        return "AVOID", "Price and EMA trend are weak; this prototype avoids a long entry."
    return "WAIT", "Conditions do not align strongly enough. No trade is preferable to forcing a signal."

def simulate_trade(entry, stop, target, quantity, exit_price):
    gross_pnl = (exit_price - entry) * quantity
    return {"gross_pnl": gross_pnl, "outcome": "WIN" if gross_pnl > 0 else "LOSS" if gross_pnl < 0 else "FLAT"}
