"""
Calculate transparent historical indicators for each NIFTY 50 stock.

Daily return:
    return_t = (Close_t / Close_(t-1)) - 1

Annualised volatility:
    standard deviation of daily returns * sqrt(252)

Lookbacks use a trading-day window (about 63/126/252 days). Values are
not invented when there is not enough history.
"""

import numpy as np
import pandas as pd

from config import (
    MASTER_CSV,
    PROCESSED_PRICE_DIR,
    RETURN_WINDOWS,
    STOCK_METRICS_CSV,
    TRADING_DAYS_PER_YEAR,
)
from utils import ensure_directories, price_csv_path


def load_cleaned_prices(nse_symbol):
    path = price_csv_path(PROCESSED_PRICE_DIR, nse_symbol)
    if not path.exists():
        return None
    frame = pd.read_csv(path)
    frame["Date"] = pd.to_datetime(frame["Date"], errors="coerce")
    frame = frame.dropna(subset=["Date", "Close"]).sort_values("Date")
    return frame.reset_index(drop=True)


def period_return(close, trading_days):
    """Holding-period return over approximately `trading_days` observations."""
    if close is None or len(close) <= trading_days:
        return np.nan
    start_price = close.iloc[-(trading_days + 1)]
    end_price = close.iloc[-1]
    if start_price <= 0 or pd.isna(start_price) or pd.isna(end_price):
        return np.nan
    return (end_price / start_price) - 1


def annualised_volatility(daily_returns):
    valid = daily_returns.dropna()
    if len(valid) < 2:
        return np.nan
    return float(valid.std(ddof=1) * np.sqrt(TRADING_DAYS_PER_YEAR))


def metrics_for_symbol(nse_symbol, company_name, industry):
    frame = load_cleaned_prices(nse_symbol)
    row = {
        "Symbol": nse_symbol,
        "Company Name": company_name,
        "Industry": industry,
        "Latest Price": np.nan,
        "Return 3M": np.nan,
        "Return 6M": np.nan,
        "Return 12M": np.nan,
        "Annualised Volatility": np.nan,
        "Observation Count": 0,
        "metric_status": "NO_PRICE_DATA",
    }
    if frame is None or frame.empty:
        return row

    close = pd.to_numeric(frame["Close"], errors="coerce")
    if "DailyReturn" in frame.columns:
        daily_returns = pd.to_numeric(frame["DailyReturn"], errors="coerce")
    else:
        daily_returns = close.pct_change()

    row["Latest Price"] = float(close.iloc[-1])
    row["Return 3M"] = period_return(close, RETURN_WINDOWS["3M"])
    row["Return 6M"] = period_return(close, RETURN_WINDOWS["6M"])
    row["Return 12M"] = period_return(close, RETURN_WINDOWS["12M"])
    row["Annualised Volatility"] = annualised_volatility(daily_returns)
    row["Observation Count"] = int(close.notna().sum())

    if pd.isna(row["Return 12M"]) or pd.isna(row["Annualised Volatility"]):
        row["metric_status"] = "INSUFFICIENT_HISTORY"
    else:
        row["metric_status"] = "OK"
    return row


def build_stock_metrics(master=None):
    if master is None:
        master = pd.read_csv(MASTER_CSV)

    rows = []
    for _, item in master.iterrows():
        rows.append(
            metrics_for_symbol(item["Symbol"], item["Company Name"], item["Industry"])
        )

    metrics = pd.DataFrame(rows)
    ensure_directories()
    metrics.to_csv(STOCK_METRICS_CSV, index=False)
    print("Stock metrics sample")
    print(metrics.head(10).to_string(index=False))
    ok_count = int((metrics["metric_status"] == "OK").sum())
    print(f"\nMetrics complete for {ok_count} of {len(metrics)} constituents.")
    return metrics


if __name__ == "__main__":
    build_stock_metrics()
