"""
Download historical prices and optional P/E information with yfinance.

Downloaded files are stored under data/raw/price_data/. Existing usable
files are skipped unless SKIP_EXISTING_PRICE_FILES is False.
"""

import time
from datetime import datetime, timedelta

import pandas as pd

from config import (
    DOWNLOAD_MAX_ATTEMPTS,
    DOWNLOAD_PAUSE_SECONDS,
    MASTER_CSV,
    PRICE_HISTORY_YEARS,
    RAW_PRICE_DIR,
    SKIP_EXISTING_PRICE_FILES,
    TEST_HISTORY_YEARS,
    TEST_NSE_SYMBOL,
    VALUATION_CSV,
)
from utils import ensure_directories, price_csv_path


def _download_history(yahoo_ticker, start, end):
    """Call yfinance and return a DataFrame or raise a clear error."""
    import yfinance as yf

    ticker = yf.Ticker(yahoo_ticker)
    frame = ticker.history(start=start, end=end, auto_adjust=False)
    if frame is None or frame.empty:
        raise ValueError(f"No historical rows returned for {yahoo_ticker}.")
    frame = frame.reset_index()
    if "Date" not in frame.columns:
        raise ValueError(f"Date column missing for {yahoo_ticker}.")
    frame["Date"] = pd.to_datetime(frame["Date"]).dt.tz_localize(None)
    return frame


def validate_price_frame(frame):
    """Basic checks used after a download."""
    issues = []
    if frame is None or frame.empty:
        issues.append("no rows")
        return issues
    if "Date" not in frame.columns:
        issues.append("missing Date")
    if "Close" not in frame.columns:
        issues.append("missing Close")
    else:
        close = pd.to_numeric(frame["Close"], errors="coerce")
        if (close < 0).any():
            issues.append("negative Close prices")
        if close.dropna().empty:
            issues.append("Close prices all missing")
    return issues


def save_raw_prices(frame, nse_symbol):
    ensure_directories()
    path = price_csv_path(RAW_PRICE_DIR, nse_symbol)
    frame.to_csv(path, index=False)
    return path


def download_one_stock(nse_symbol, yahoo_ticker, years=PRICE_HISTORY_YEARS, force=False):
    """
    Download one ticker. Returns a result dictionary.
    Does not crash the caller if Yahoo Finance fails.
    """
    path = price_csv_path(RAW_PRICE_DIR, nse_symbol)
    result = {
        "Symbol": nse_symbol,
        "YahooTicker": yahoo_ticker,
        "status": "FAILED",
        "row_count": 0,
        "first_date": "",
        "last_date": "",
        "missing_close": 0,
        "error": "",
        "path": str(path),
    }

    if SKIP_EXISTING_PRICE_FILES and path.exists() and not force:
        try:
            existing = pd.read_csv(path)
            issues = validate_price_frame(existing)
            if not issues:
                existing["Date"] = pd.to_datetime(existing["Date"], errors="coerce")
                row_count = int(len(existing))
                # A short file from the one-stock test should not block the two-year download.
                min_rows = 300 if years >= 2 else 50
                if row_count >= min_rows:
                    result.update(
                        {
                            "status": "SKIPPED_EXISTING",
                            "row_count": row_count,
                            "first_date": str(existing["Date"].min().date())
                            if existing["Date"].notna().any()
                            else "",
                            "last_date": str(existing["Date"].max().date())
                            if existing["Date"].notna().any()
                            else "",
                            "missing_close": int(pd.to_numeric(existing["Close"], errors="coerce").isna().sum()),
                        }
                    )
                    return result
        except Exception as error:
            result["error"] = f"Could not reuse existing file: {error}"

    end = datetime.utcnow().date()
    start = end - timedelta(days=int(years * 365))
    last_error = ""

    for attempt in range(1, DOWNLOAD_MAX_ATTEMPTS + 1):
        try:
            frame = _download_history(yahoo_ticker, start.isoformat(), end.isoformat())
            issues = validate_price_frame(frame)
            if issues:
                raise ValueError("; ".join(issues))
            save_raw_prices(frame, nse_symbol)
            close = pd.to_numeric(frame["Close"], errors="coerce")
            result.update(
                {
                    "status": "SUCCESS",
                    "row_count": int(len(frame)),
                    "first_date": str(frame["Date"].min().date()),
                    "last_date": str(frame["Date"].max().date()),
                    "missing_close": int(close.isna().sum()),
                    "error": "",
                }
            )
            return result
        except Exception as error:
            last_error = str(error)
            if attempt < DOWNLOAD_MAX_ATTEMPTS:
                time.sleep(DOWNLOAD_PAUSE_SECONDS * 2)

    result["error"] = last_error
    return result


def download_test_stock(master=None):
    """Level 3: download about one year of RELIANCE.NS if it is in the list."""
    if master is None:
        master = pd.read_csv(MASTER_CSV)
    match = master[master["Symbol"] == TEST_NSE_SYMBOL]
    if match.empty:
        return {
            "status": "FAILED",
            "error": f"{TEST_NSE_SYMBOL} is not in the NIFTY 50 master file.",
        }
    row = match.iloc[0]
    result = download_one_stock(
        row["Symbol"], row["YahooTicker"], years=TEST_HISTORY_YEARS, force=True
    )
    print("One-stock download test")
    print("-" * 40)
    for key in ("YahooTicker", "status", "first_date", "last_date", "row_count", "missing_close", "error"):
        print(f"{key}: {result.get(key, '')}")
    return result


def download_all_stocks(master=None, years=PRICE_HISTORY_YEARS):
    """Level 4: download every constituent. One failure does not stop the rest."""
    if master is None:
        master = pd.read_csv(MASTER_CSV)

    results = []
    total = len(master)
    for index, row in master.iterrows():
        print(f"Downloading {index + 1}/{total}: {row['Symbol']} ({row['YahooTicker']})")
        result = download_one_stock(row["Symbol"], row["YahooTicker"], years=years)
        results.append(result)
        time.sleep(DOWNLOAD_PAUSE_SECONDS)

    report = pd.DataFrame(results)
    successful = int((report["status"].isin(["SUCCESS", "SKIPPED_EXISTING"])).sum())
    failed = int((report["status"] == "FAILED").sum())
    print("\nDownload summary")
    print("-" * 40)
    print(f"Requested: {total}")
    print(f"Successful (including reused files): {successful}")
    print(f"Failed: {failed}")
    if failed:
        failed_symbols = report.loc[report["status"] == "FAILED", "Symbol"].tolist()
        print(f"Failed symbols: {failed_symbols}")
    return report


def fetch_pe_ratio(yahoo_ticker):
    """Read trailing P/E from yfinance. Missing values stay missing."""
    import yfinance as yf

    info = yf.Ticker(yahoo_ticker).info or {}
    pe = info.get("trailingPE", info.get("trailingPe"))
    return pe


def collect_valuation_data(master=None, use_cache=True):
    """
    Level 7: collect P/E where Yahoo Finance provides it.
    Cached to data/processed/valuation_data.csv.
    """
    ensure_directories()
    if master is None:
        master = pd.read_csv(MASTER_CSV)

    cached = None
    if use_cache and VALUATION_CSV.exists():
        cached = pd.read_csv(VALUATION_CSV)
        cached = cached.set_index("Symbol")

    rows = []
    for _, row in master.iterrows():
        symbol = row["Symbol"]
        if cached is not None and symbol in cached.index:
            cached_row = cached.loc[symbol]
            rows.append(
                {
                    "Symbol": symbol,
                    "Company Name": row["Company Name"],
                    "P/E": cached_row.get("P/E"),
                    "valuation_status": cached_row.get("valuation_status", "CACHED"),
                }
            )
            continue
        status = "MISSING"
        pe_value = None
        try:
            pe_value = fetch_pe_ratio(row["YahooTicker"])
            if pe_value is None or (isinstance(pe_value, float) and pd.isna(pe_value)):
                status = "MISSING"
                pe_value = None
            elif float(pe_value) <= 0:
                status = "INVALID_NON_POSITIVE"
                pe_value = None
            else:
                status = "OK"
                pe_value = float(pe_value)
        except Exception:
            status = "UNAVAILABLE"
            pe_value = None
        rows.append(
            {
                "Symbol": symbol,
                "Company Name": row["Company Name"],
                "P/E": pe_value,
                "valuation_status": status,
            }
        )
        time.sleep(DOWNLOAD_PAUSE_SECONDS)

    valuation = pd.DataFrame(rows)
    valuation.to_csv(VALUATION_CSV, index=False)
    missing = int((valuation["valuation_status"] != "OK").sum())
    print(f"Valuation rows: {len(valuation)}; usable P/E: {len(valuation) - missing}; missing/invalid: {missing}")
    return valuation


if __name__ == "__main__":
    from data_loader import load_or_build_master

    master_table, validation = load_or_build_master()
    if validation["errors"]:
        raise SystemExit("Fix constituent validation before downloading prices.")
    test_result = download_test_stock(master_table)
    if test_result.get("status") not in ("SUCCESS", "SKIPPED_EXISTING"):
        print("One-stock test failed. All-50 download was not started.")
        raise SystemExit(1)
    download_all_stocks(master_table)
