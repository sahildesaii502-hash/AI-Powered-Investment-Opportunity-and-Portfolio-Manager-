"""
Clean raw historical price files.

Raw CSVs are never overwritten. Cleaned copies are written to
data/processed/price_data/.

Cleaning decisions:
- Dates are parsed and sorted oldest to newest.
- Duplicate dates keep the last row.
- Negative or non-numeric Close values are removed, not invented.
- Missing OHLCV cells are not filled with made-up prices.
- Rows that still cannot support return calculations are dropped.
- Daily return is (Close_t / Close_(t-1)) - 1.
"""

import pandas as pd

from config import PROCESSED_PRICE_DIR, RAW_PRICE_DIR
from utils import ensure_directories, price_csv_path


OHLCV_COLUMNS = ["Open", "High", "Low", "Close", "Volume"]


def load_raw_price_csv(path):
    frame = pd.read_csv(path)
    return frame


def parse_and_sort_dates(frame):
    cleaned = frame.copy()
    if "Date" not in cleaned.columns:
        raise ValueError("Date column is required.")
    cleaned["Date"] = pd.to_datetime(cleaned["Date"], errors="coerce")
    cleaned = cleaned.dropna(subset=["Date"])
    cleaned = cleaned.sort_values("Date")
    cleaned = cleaned.drop_duplicates(subset=["Date"], keep="last")
    return cleaned.reset_index(drop=True)


def coerce_ohlcv(frame):
    cleaned = frame.copy()
    for column in OHLCV_COLUMNS:
        if column in cleaned.columns:
            cleaned[column] = pd.to_numeric(cleaned[column], errors="coerce")
    return cleaned


def drop_unusable_rows(frame):
    """Remove rows that cannot be used. Do not invent replacement prices."""
    cleaned = frame.copy()
    if "Close" not in cleaned.columns:
        raise ValueError("Close column is required.")
    cleaned = cleaned[cleaned["Close"].notna()]
    cleaned = cleaned[cleaned["Close"] > 0]
    return cleaned.reset_index(drop=True)


def add_daily_returns(frame):
    cleaned = frame.copy()
    cleaned["DailyReturn"] = cleaned["Close"].pct_change()
    return cleaned


def clean_price_frame(frame):
    """Run the full cleaning sequence on one stock DataFrame."""
    cleaned = parse_and_sort_dates(frame)
    cleaned = coerce_ohlcv(cleaned)
    cleaned = drop_unusable_rows(cleaned)
    cleaned = add_daily_returns(cleaned)
    return cleaned


def clean_one_file(raw_path, nse_symbol):
    raw = load_raw_price_csv(raw_path)
    cleaned = clean_price_frame(raw)
    ensure_directories()
    output_path = price_csv_path(PROCESSED_PRICE_DIR, nse_symbol)
    cleaned.to_csv(output_path, index=False)
    return {
        "Symbol": nse_symbol,
        "raw_rows": int(len(raw)),
        "cleaned_rows": int(len(cleaned)),
        "missing_close_dropped": int(len(raw) - len(cleaned)),
        "path": str(output_path),
    }


def clean_all_raw_prices(master=None):
    """Clean raw files that match symbols in the NIFTY 50 master list."""
    from config import MASTER_CSV

    ensure_directories()
    if master is None and MASTER_CSV.exists():
        master = pd.read_csv(MASTER_CSV)

    summaries = []
    if master is not None:
        targets = list(master["Symbol"])
    else:
        targets = [path.stem for path in sorted(RAW_PRICE_DIR.glob("*.csv"))]

    if not targets:
        print("No raw price files found. Run the downloader first.")
        return pd.DataFrame()

    for symbol in targets:
        path = price_csv_path(RAW_PRICE_DIR, symbol)
        if not path.exists():
            summaries.append(
                {
                    "Symbol": symbol,
                    "raw_rows": 0,
                    "cleaned_rows": 0,
                    "missing_close_dropped": 0,
                    "path": "",
                    "status": "MISSING_RAW_FILE",
                }
            )
            continue
        try:
            summary = clean_one_file(path, symbol)
            summary["status"] = "CLEANED"
        except Exception as error:
            summary = {
                "Symbol": symbol,
                "raw_rows": 0,
                "cleaned_rows": 0,
                "missing_close_dropped": 0,
                "path": "",
                "status": f"FAILED: {error}",
            }
        summaries.append(summary)
        print(f"{summary['Symbol']}: {summary.get('status')} ({summary.get('cleaned_rows')} rows)")

    return pd.DataFrame(summaries)


if __name__ == "__main__":
    result = clean_all_raw_prices()
    if not result.empty:
        print("\nCleaning complete.")
        print(result.to_string(index=False))
