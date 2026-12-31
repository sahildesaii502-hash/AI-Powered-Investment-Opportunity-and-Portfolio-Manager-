"""
Load and validate the NIFTY 50 constituent CSV.

This file is a membership/reference list. It does not contain prices.
"""

import pandas as pd

from config import (
    DATA_QUALITY_CSV,
    EXPECTED_CONSTITUENT_COUNT,
    MASTER_CSV,
    NIFTY50_CSV,
    REQUIRED_CONSTITUENT_COLUMNS,
)
from utils import ensure_directories, yahoo_ticker_from_nse


def load_constituent_csv(csv_path=None):
    """Read the uploaded NIFTY 50 list with pandas."""
    path = csv_path or NIFTY50_CSV
    if not path.exists():
        raise FileNotFoundError(
            f"NIFTY 50 CSV not found at {path}. Place ind_nifty50list.csv in data/raw/."
        )
    return pd.read_csv(path)


def validate_constituents(frame):
    """
    Check columns, row count and basic completeness.

    Returns a dictionary of issues. An empty 'errors' list means the
    file can be used as the project universe.
    """
    report = {
        "row_count": int(len(frame)),
        "errors": [],
        "warnings": [],
        "missing_symbols": 0,
        "duplicate_symbols": 0,
        "duplicate_isins": 0,
        "blank_company_names": 0,
        "blank_industries": 0,
    }

    missing_columns = [
        column for column in REQUIRED_CONSTITUENT_COLUMNS if column not in frame.columns
    ]
    if missing_columns:
        report["errors"].append(f"Missing columns: {missing_columns}")
        return report

    if len(frame) != EXPECTED_CONSTITUENT_COUNT:
        report["errors"].append(
            f"Expected {EXPECTED_CONSTITUENT_COUNT} constituents, found {len(frame)}."
        )

    symbols = frame["Symbol"].astype(str).str.strip()
    isins = frame["ISIN Code"].astype(str).str.strip()
    names = frame["Company Name"].astype(str).str.strip()
    industries = frame["Industry"].astype(str).str.strip()

    blank_symbols = symbols.isin(["", "nan", "None"])
    report["missing_symbols"] = int(blank_symbols.sum())
    if report["missing_symbols"]:
        report["errors"].append("One or more symbols are missing.")

    duplicate_symbols = symbols[symbols.duplicated(keep=False) & ~blank_symbols]
    report["duplicate_symbols"] = int(duplicate_symbols.nunique())
    if not duplicate_symbols.empty:
        report["errors"].append(
            f"Duplicate symbols: {sorted(duplicate_symbols.unique().tolist())}"
        )

    duplicate_isins = isins[isins.duplicated(keep=False) & ~isins.isin(["", "nan"])]
    report["duplicate_isins"] = int(duplicate_isins.nunique())
    if not duplicate_isins.empty:
        report["errors"].append(
            f"Duplicate ISIN codes: {sorted(duplicate_isins.unique().tolist())}"
        )

    report["blank_company_names"] = int(names.isin(["", "nan", "None"]).sum())
    report["blank_industries"] = int(industries.isin(["", "nan", "None"]).sum())
    if report["blank_company_names"]:
        report["warnings"].append("Blank company names found.")
    if report["blank_industries"]:
        report["warnings"].append("Blank industries found.")

    return report


def build_master_table(frame):
    """Preserve NSE symbols and add a separate Yahoo Finance ticker column."""
    master = frame.copy()
    master["Symbol"] = master["Symbol"].astype(str).str.strip()
    master["Company Name"] = master["Company Name"].astype(str).str.strip()
    master["Industry"] = master["Industry"].astype(str).str.strip()
    master["Series"] = master["Series"].astype(str).str.strip()
    master["ISIN Code"] = master["ISIN Code"].astype(str).str.strip()
    master["YahooTicker"] = master["Symbol"].apply(yahoo_ticker_from_nse)
    return master


def save_master_and_quality_report(master, validation):
    """Write nifty50_master.csv and start the data-quality report."""
    ensure_directories()
    master.to_csv(MASTER_CSV, index=False)

    quality_rows = [
        {
            "Check": "constituent_count",
            "Value": validation["row_count"],
            "Status": "OK" if validation["row_count"] == EXPECTED_CONSTITUENT_COUNT else "ISSUE",
            "Details": "; ".join(validation["errors"]) if validation["errors"] else "",
        },
        {
            "Check": "missing_symbols",
            "Value": validation["missing_symbols"],
            "Status": "OK" if validation["missing_symbols"] == 0 else "ISSUE",
            "Details": "",
        },
        {
            "Check": "duplicate_symbols",
            "Value": validation["duplicate_symbols"],
            "Status": "OK" if validation["duplicate_symbols"] == 0 else "ISSUE",
            "Details": "",
        },
        {
            "Check": "duplicate_isins",
            "Value": validation["duplicate_isins"],
            "Status": "OK" if validation["duplicate_isins"] == 0 else "ISSUE",
            "Details": "",
        },
        {
            "Check": "blank_company_names",
            "Value": validation["blank_company_names"],
            "Status": "OK" if validation["blank_company_names"] == 0 else "WARNING",
            "Details": "",
        },
        {
            "Check": "blank_industries",
            "Value": validation["blank_industries"],
            "Status": "OK" if validation["blank_industries"] == 0 else "WARNING",
            "Details": "",
        },
    ]
    pd.DataFrame(quality_rows).to_csv(DATA_QUALITY_CSV, index=False)
    return MASTER_CSV, DATA_QUALITY_CSV


def load_or_build_master(csv_path=None):
    """Full Level 2 pipeline: load, validate, save master file."""
    frame = load_constituent_csv(csv_path)
    validation = validate_constituents(frame)
    master = build_master_table(frame)
    save_master_and_quality_report(master, validation)
    return master, validation


def print_loader_summary(master, validation):
    print("NIFTY 50 constituent load summary")
    print("-" * 40)
    print(f"Rows loaded: {validation['row_count']}")
    print(f"Master file: {MASTER_CSV}")
    if validation["errors"]:
        print("Validation errors:")
        for error in validation["errors"]:
            print(f"  - {error}")
    else:
        print("Validation: no blocking errors.")
    if validation["warnings"]:
        print("Warnings:")
        for warning in validation["warnings"]:
            print(f"  - {warning}")
    print("First five constituents:")
    print(master[["Company Name", "Industry", "Symbol", "YahooTicker"]].head().to_string(index=False))


if __name__ == "__main__":
    master_table, report = load_or_build_master()
    print_loader_summary(master_table, report)
    if report["errors"]:
        raise SystemExit(1)
