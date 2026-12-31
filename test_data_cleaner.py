"""Tests for constituent loading and price cleaning."""

import sys
import unittest
from pathlib import Path

import pandas as pd

SRC = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC))

from config import EXPECTED_CONSTITUENT_COUNT, NIFTY50_CSV  # noqa: E402
from data_cleaner import clean_price_frame  # noqa: E402
from data_loader import (  # noqa: E402
    build_master_table,
    load_constituent_csv,
    validate_constituents,
)


class DataLoaderTests(unittest.TestCase):
    def test_csv_loads_fifty_constituents(self):
        frame = load_constituent_csv(NIFTY50_CSV)
        self.assertEqual(len(frame), EXPECTED_CONSTITUENT_COUNT)

    def test_required_columns_present(self):
        frame = load_constituent_csv(NIFTY50_CSV)
        report = validate_constituents(frame)
        self.assertEqual(report["errors"], [])

    def test_unknown_symbol_not_in_master(self):
        frame = load_constituent_csv(NIFTY50_CSV)
        master = build_master_table(frame)
        self.assertNotIn("NOTASTOCK", set(master["Symbol"]))
        self.assertIn("RELIANCE", set(master["Symbol"]))

    def test_yahoo_ticker_suffix(self):
        frame = load_constituent_csv(NIFTY50_CSV)
        master = build_master_table(frame)
        reliance = master[master["Symbol"] == "RELIANCE"].iloc[0]
        self.assertEqual(reliance["YahooTicker"], "RELIANCE.NS")

    def test_duplicate_symbol_is_reported(self):
        frame = load_constituent_csv(NIFTY50_CSV)
        broken = pd.concat([frame, frame.iloc[[0]]], ignore_index=True)
        report = validate_constituents(broken)
        self.assertTrue(any("Duplicate symbols" in item for item in report["errors"]))


class DataCleanerTests(unittest.TestCase):
    def test_duplicate_dates_removed_and_returns_added(self):
        raw = pd.DataFrame(
            {
                "Date": ["2024-01-03", "2024-01-01", "2024-01-01", "2024-01-02"],
                "Close": [12.0, 10.0, 9.0, 11.0],
                "Open": [12.0, 10.0, 9.0, 11.0],
                "High": [12.0, 10.0, 9.0, 11.0],
                "Low": [12.0, 10.0, 9.0, 11.0],
                "Volume": [1, 1, 1, 1],
            }
        )
        cleaned = clean_price_frame(raw)
        self.assertEqual(len(cleaned), 3)
        self.assertTrue(cleaned["Date"].is_monotonic_increasing)
        # Duplicate 2024-01-01 keeps the last Close (9.0), then 11.0 → 22.22% daily return.
        self.assertAlmostEqual(cleaned["Close"].iloc[0], 9.0)
        self.assertAlmostEqual(cleaned["DailyReturn"].iloc[1], (11.0 / 9.0) - 1, places=6)

    def test_negative_close_removed(self):
        raw = pd.DataFrame(
            {
                "Date": ["2024-01-01", "2024-01-02"],
                "Close": [10.0, -1.0],
            }
        )
        cleaned = clean_price_frame(raw)
        self.assertEqual(len(cleaned), 1)


if __name__ == "__main__":
    unittest.main()
