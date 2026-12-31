"""Tests for return and volatility formulas."""

import sys
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

SRC = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC))

from config import TRADING_DAYS_PER_YEAR  # noqa: E402
from indicators import annualised_volatility, period_return  # noqa: E402


class IndicatorTests(unittest.TestCase):
    def test_period_return(self):
        close = pd.Series([100.0, 101, 102, 110])
        result = period_return(close, trading_days=3)
        self.assertAlmostEqual(result, 0.10, places=6)

    def test_period_return_insufficient_data_is_nan(self):
        close = pd.Series([100.0, 110.0])
        result = period_return(close, trading_days=3)
        self.assertTrue(np.isnan(result))

    def test_annualised_volatility(self):
        daily = pd.Series([0.01, -0.01, 0.02, -0.02, 0.0])
        result = annualised_volatility(daily)
        expected = daily.std(ddof=1) * np.sqrt(TRADING_DAYS_PER_YEAR)
        self.assertAlmostEqual(result, expected, places=8)


if __name__ == "__main__":
    unittest.main()
