"""
Explainable 0-100 opportunity scoring.

Final Score (when all components exist):
    0.40 * Valuation + 0.35 * Momentum + 0.25 * Volatility/Risk

Valuation:
    Lower valid P/E receives a higher score via cross-sectional percentile
    of 1/P/E. Missing, zero or negative P/E is not invented.

Momentum:
    0.30 * 3M + 0.30 * 6M + 0.40 * 12M, then percentile-ranked 0-100.

Volatility/Risk:
    Lower annualised volatility receives a higher score via inverted ranks.

Missing P/E treatment (documented in config.MISSING_PE_STRATEGY):
    The valuation weight is dropped and the remaining weights are
    renormalised so they still sum to 1:
        Final = (0.35 * Momentum + 0.25 * Volatility) / 0.60
    Eligibility status records that valuation was unavailable.

P/E is not comparable across every industry. That limitation belongs in
the report; this module does not hide missing or incomparable values.
"""

import numpy as np
import pandas as pd

from config import (
    MASTER_CSV,
    MISSING_PE_STRATEGY,
    MOMENTUM_WEIGHT_12M,
    MOMENTUM_WEIGHT_3M,
    MOMENTUM_WEIGHT_6M,
    OPPORTUNITY_SCORES_CSV,
    STOCK_METRICS_CSV,
    VALUATION_CSV,
    WEIGHT_MOMENTUM,
    WEIGHT_VALUATION,
    WEIGHT_VOLATILITY,
)
from utils import ensure_directories, is_valid_pe, percentile_score


def load_valuation_table():
    if VALUATION_CSV.exists():
        return pd.read_csv(VALUATION_CSV)
    return pd.DataFrame(columns=["Symbol", "Company Name", "P/E", "valuation_status"])


def prepare_pe(series):
    """Keep strictly positive finite P/E values; others become NaN."""
    numeric = pd.to_numeric(series, errors="coerce")
    numeric = numeric.where(numeric.apply(is_valid_pe), np.nan)
    return numeric


def valuation_scores(pe_series):
    """Higher score for lower P/E using rank of inverse P/E."""
    pe = prepare_pe(pe_series)
    inverse = 1.0 / pe
    return percentile_score(inverse, higher_is_better=True)


def momentum_measure(metrics):
    return (
        MOMENTUM_WEIGHT_3M * metrics["Return 3M"]
        + MOMENTUM_WEIGHT_6M * metrics["Return 6M"]
        + MOMENTUM_WEIGHT_12M * metrics["Return 12M"]
    )


def combine_final_score(valuation, momentum, volatility):
    """
    Combine component scores.

    If valuation is missing, renormalise momentum and volatility weights.
    If momentum or volatility is missing, the composite stays missing.
    """
    final = []
    notes = []
    for val, mom, vol in zip(valuation, momentum, volatility):
        has_val = not pd.isna(val)
        has_mom = not pd.isna(mom)
        has_vol = not pd.isna(vol)
        if not has_mom or not has_vol:
            final.append(np.nan)
            notes.append("INELIGIBLE_MISSING_PRICE_METRICS")
            continue
        if has_val:
            score = (
                WEIGHT_VALUATION * val
                + WEIGHT_MOMENTUM * mom
                + WEIGHT_VOLATILITY * vol
            )
            final.append(float(score))
            notes.append("OK_FULL_SCORE")
        else:
            denominator = WEIGHT_MOMENTUM + WEIGHT_VOLATILITY
            score = (WEIGHT_MOMENTUM * mom + WEIGHT_VOLATILITY * vol) / denominator
            final.append(float(score))
            notes.append("OK_PE_MISSING_RENORMALISED")
    return pd.Series(final, index=valuation.index), pd.Series(notes, index=valuation.index)


def build_opportunity_scores(metrics=None, valuation=None):
    if metrics is None:
        if not STOCK_METRICS_CSV.exists():
            raise FileNotFoundError("stock_metrics.csv not found. Run indicators first.")
        metrics = pd.read_csv(STOCK_METRICS_CSV)
    if valuation is None:
        valuation = load_valuation_table()

    table = metrics.merge(
        valuation[["Symbol", "P/E", "valuation_status"]]
        if not valuation.empty
        else pd.DataFrame({"Symbol": [], "P/E": [], "valuation_status": []}),
        on="Symbol",
        how="left",
    )
    if "P/E" not in table.columns:
        table["P/E"] = np.nan
        table["valuation_status"] = "MISSING"

    table["P/E"] = prepare_pe(table["P/E"])
    table["Valuation Score"] = valuation_scores(table["P/E"])
    table["Momentum Measure"] = momentum_measure(table)
    table["Momentum Score"] = percentile_score(table["Momentum Measure"], higher_is_better=True)
    table["Volatility Score"] = percentile_score(
        table["Annualised Volatility"], higher_is_better=False
    )

    final, status = combine_final_score(
        table["Valuation Score"],
        table["Momentum Score"],
        table["Volatility Score"],
    )
    table["Final Score"] = final
    table["Data Quality/Eligibility Status"] = status
    table["Missing PE Strategy"] = MISSING_PE_STRATEGY

    output_columns = [
        "Symbol",
        "Company Name",
        "Industry",
        "P/E",
        "Valuation Score",
        "Return 3M",
        "Return 6M",
        "Return 12M",
        "Momentum Score",
        "Annualised Volatility",
        "Volatility Score",
        "Final Score",
        "Data Quality/Eligibility Status",
    ]
    result = table[output_columns].copy()
    result = result.sort_values("Final Score", ascending=False, na_position="last")

    ensure_directories()
    result.to_csv(OPPORTUNITY_SCORES_CSV, index=False)

    print("Highest-scoring constituents under the project methodology")
    print(result.head(10).to_string(index=False))
    eligible = int(result["Final Score"].notna().sum())
    print(f"\nScored {eligible} of {len(result)} constituents.")
    return result


if __name__ == "__main__":
    build_opportunity_scores()
