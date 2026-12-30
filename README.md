# NIFTY 50 Paper Trading Assistant — Phase 1

## What this prototype does
- Loads OHLCV data from a CSV file.
- Calculates EMA 20, EMA 50, RSI 14 and average volume.
- Produces a basic BUY / WAIT / AVOID screening result.
- Calculates illustrative entry, stop-loss, target and affordable quantity.
- Records simulated buys in a local session ledger.
- Supports a daily "Skip today" control.

## What it does NOT do
- It does not fetch live market data.
- It does not run continuously in the background.
- It does not connect to Groww or place real orders.
- It does not send Telegram notifications.
- It does not guarantee safety, accuracy or profit.

## Run on Windows
1. Install Python 3.10 or later from https://www.python.org/downloads/
2. Extract the ZIP.
3. Open Command Prompt in the extracted folder.
4. Run:
   `py -m venv .venv`
   `.venv\\Scripts\\activate`
   `pip install -r requirements.txt`
   `streamlit run app.py`
5. Open the local URL shown by Streamlit in your browser.

## CSV format
Required columns:
`date,symbol,open,high,low,close,volume`

Dates should be in YYYY-MM-DD format. Use verified daily OHLCV data and keep the symbol values consistent.

## Sample data
`sample_prices.csv` is synthetic and included only to demonstrate the interface. It is not real market data and should never be treated as a live signal.

## Next engineering steps
1. Integrate a licensed/reliable market-data source.
2. Add all current NIFTY 50 constituents with symbol mapping and corporate-action handling.
3. Add robust backtesting, slippage, fees and out-of-sample validation.
4. Persist paper trades in SQLite.
5. Add scheduled runs and Telegram alerts.
6. Only after extensive testing, evaluate Groww API integration and applicable compliance requirements.
