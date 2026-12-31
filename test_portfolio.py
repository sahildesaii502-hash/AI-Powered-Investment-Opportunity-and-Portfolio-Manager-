"""Tests for portfolio arithmetic and input checks."""

import sys
import unittest
from pathlib import Path
from unittest.mock import patch

import pandas as pd

SRC = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC))

from data_loader import build_master_table, load_constituent_csv  # noqa: E402
from portfolio import (  # noqa: E402
    holdings_to_frame,
    industry_allocation,
    validate_holding,
)


def _lookup():
    frame = load_constituent_csv()
    return build_master_table(frame).set_index("Symbol", drop=False)


class PortfolioTests(unittest.TestCase):
    def test_invalid_quantity(self):
        lookup = _lookup()
        ok, message = validate_holding("RELIANCE", 0, 100, lookup, set())
        self.assertFalse(ok)
        self.assertIn("positive", message.lower())

    def test_invalid_purchase_price(self):
        lookup = _lookup()
        ok, message = validate_holding("RELIANCE", 10, -5, lookup, set())
        self.assertFalse(ok)
        self.assertIn("positive", message.lower())

    def test_unknown_symbol(self):
        lookup = _lookup()
        ok, message = validate_holding("FAKESYM", 10, 100, lookup, set())
        self.assertFalse(ok)
        self.assertIn("Unknown", message)

    def test_profit_loss_and_return(self):
        lookup = _lookup()
        holdings = [
            {"symbol": "RELIANCE", "quantity": 10, "purchase_price": 100},
            {"symbol": "TCS", "quantity": 5, "purchase_price": 200},
        ]

        def fake_price(symbol):
            return {"RELIANCE": 110.0, "TCS": 180.0}[symbol]

        with patch("portfolio.latest_price", side_effect=fake_price):
            frame, invested, current = holdings_to_frame(holdings, lookup)

        self.assertAlmostEqual(invested, 10 * 100 + 5 * 200)
        self.assertAlmostEqual(current, 10 * 110 + 5 * 180)
        reliance = frame[frame["Symbol"] == "RELIANCE"].iloc[0]
        self.assertAlmostEqual(reliance["Profit/Loss"], 100.0)
        self.assertAlmostEqual(reliance["Return %"], 10.0)

    def test_allocation_percentage(self):
        lookup = _lookup()
        holdings = [
            {"symbol": "RELIANCE", "quantity": 1, "purchase_price": 100},
            {"symbol": "TCS", "quantity": 1, "purchase_price": 100},
        ]

        with patch("portfolio.latest_price", side_effect=lambda symbol: 100.0 if symbol == "RELIANCE" else 300.0):
            frame, _, current = holdings_to_frame(holdings, lookup)

        self.assertAlmostEqual(current, 400.0)
        reliance_share = frame[frame["Symbol"] == "RELIANCE"].iloc[0]["Allocation %"]
        tcs_share = frame[frame["Symbol"] == "TCS"].iloc[0]["Allocation %"]
        self.assertAlmostEqual(reliance_share, 25.0)
        self.assertAlmostEqual(tcs_share, 75.0)

    def test_industry_allocation_sums_to_100(self):
        frame = pd.DataFrame(
            {
                "Industry": ["Financial Services", "Financial Services", "Information Technology"],
                "Current Value": [50.0, 50.0, 100.0],
            }
        )
        industries = industry_allocation(frame)
        self.assertAlmostEqual(industries["Allocation %"].sum(), 100.0)


if __name__ == "__main__":
    unittest.main()
