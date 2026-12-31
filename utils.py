"""Small helper functions used by more than one module."""

from pathlib import Path

import numpy as np
import pandas as pd


def ensure_directories():
    """Create the folders the project writes into, if they do not exist."""
    from config import (
        CHARTS_DIR,
        PROCESSED_DIR,
        PROCESSED_PRICE_DIR,
        RAW_DIR,
        RAW_PRICE_DIR,
        REPORTS_DIR,
    )

    for folder in (
        RAW_DIR,
        RAW_PRICE_DIR,
        PROCESSED_DIR,
        PROCESSED_PRICE_DIR,
        REPORTS_DIR,
        CHARTS_DIR,
    ):
        folder.mkdir(parents=True, exist_ok=True)


def safe_filename(symbol):
    """Turn an NSE symbol into a filesystem-safe name (for example M&M)."""
    cleaned = str(symbol).strip()
    for char in ("&", "/", "\\", " ", "*"):
        cleaned = cleaned.replace(char, "_")
    return cleaned


def price_csv_path(folder, symbol):
    """Return the CSV path used to store one stock's prices."""
    return Path(folder) / f"{safe_filename(symbol)}.csv"


def yahoo_ticker_from_nse(nse_symbol):
    """Keep the NSE symbol unchanged and build a Yahoo Finance ticker."""
    from config import YAHOO_SUFFIX

    return f"{str(nse_symbol).strip()}{YAHOO_SUFFIX}"


def percentile_score(series, higher_is_better=True):
    """
    Convert a numeric Series into a 0-100 cross-sectional rank score.

    Rank/percentile scoring is used so one extreme value cannot dominate.
    Missing values stay missing.
    """
    valid = series.dropna()
    if valid.empty:
        return pd.Series(np.nan, index=series.index)

    ranked = valid.rank(method="average", pct=True, ascending=higher_is_better)
    scores = ranked * 100.0
    return scores.reindex(series.index)


def is_valid_pe(value):
    """P/E is usable only when it is a finite number greater than zero."""
    if value is None or (isinstance(value, float) and np.isnan(value)):
        return False
    try:
        number = float(value)
    except (TypeError, ValueError):
        return False
    return np.isfinite(number) and number > 0
