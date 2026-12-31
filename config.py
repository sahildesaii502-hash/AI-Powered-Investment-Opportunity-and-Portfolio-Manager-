"""
Project-wide settings for the CSIT881 NIFTY 50 analysis tool.

All thresholds, weights and file paths live here so they are not
hardcoded across multiple modules.
"""

from pathlib import Path

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_DIR = PROJECT_ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
RAW_PRICE_DIR = RAW_DIR / "price_data"
PROCESSED_DIR = DATA_DIR / "processed"
PROCESSED_PRICE_DIR = PROCESSED_DIR / "price_data"
REPORTS_DIR = DATA_DIR / "reports"
CHARTS_DIR = PROJECT_ROOT / "charts"

NIFTY50_CSV = RAW_DIR / "ind_nifty50list.csv"
MASTER_CSV = PROCESSED_DIR / "nifty50_master.csv"
STOCK_METRICS_CSV = PROCESSED_DIR / "stock_metrics.csv"
VALUATION_CSV = PROCESSED_DIR / "valuation_data.csv"
OPPORTUNITY_SCORES_CSV = PROCESSED_DIR / "opportunity_scores.csv"
PORTFOLIO_RESULTS_CSV = PROCESSED_DIR / "portfolio_results.csv"
DATA_QUALITY_CSV = REPORTS_DIR / "data_quality_report.csv"

REQUIRED_CONSTITUENT_COLUMNS = [
    "Company Name",
    "Industry",
    "Symbol",
    "Series",
    "ISIN Code",
]
EXPECTED_CONSTITUENT_COUNT = 50

# ---------------------------------------------------------------------------
# Market data
# ---------------------------------------------------------------------------
YAHOO_SUFFIX = ".NS"
PRICE_HISTORY_YEARS = 2
TEST_HISTORY_YEARS = 1
TEST_NSE_SYMBOL = "RELIANCE"
TRADING_DAYS_PER_YEAR = 252
DOWNLOAD_PAUSE_SECONDS = 0.4
DOWNLOAD_MAX_ATTEMPTS = 2
SKIP_EXISTING_PRICE_FILES = True

# Approximate calendar windows used for return lookbacks.
RETURN_WINDOWS = {
    "3M": 63,
    "6M": 126,
    "12M": 252,
}

# ---------------------------------------------------------------------------
# Opportunity score weights (must sum to 1.0)
# ---------------------------------------------------------------------------
WEIGHT_VALUATION = 0.40
WEIGHT_MOMENTUM = 0.35
WEIGHT_VOLATILITY = 0.25

MOMENTUM_WEIGHT_3M = 0.30
MOMENTUM_WEIGHT_6M = 0.30
MOMENTUM_WEIGHT_12M = 0.40

# If P/E is missing, redistribute remaining weights so they still sum to 1.
# Final = (w_m * mom + w_v * vol) / (w_m + w_v)
MISSING_PE_STRATEGY = "renormalise_available_components"

# ---------------------------------------------------------------------------
# Portfolio analysis flags (analytical, not advice)
# ---------------------------------------------------------------------------
HIGH_HOLDING_CONCENTRATION = 0.30
HIGH_INDUSTRY_CONCENTRATION = 0.40
LOW_INDUSTRY_COUNT = 3
TOP_HOLDINGS_FOR_CONCENTRATION = 3

VALID_RISK_PREFERENCES = ("Conservative", "Moderate", "Growth-oriented")
VALID_GOALS = ("Long-term", "Balanced", "Growth-oriented")
