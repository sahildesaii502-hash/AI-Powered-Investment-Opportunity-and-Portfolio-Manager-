"""
Rule-based educational observations. This module does not give buy/sell advice.
"""

import pandas as pd

from config import (
    HIGH_HOLDING_CONCENTRATION,
    HIGH_INDUSTRY_CONCENTRATION,
    VALID_GOALS,
    VALID_RISK_PREFERENCES,
)


def _preference_or_default(value, allowed, default):
    if value is None:
        return default
    text = str(value).strip()
    for option in allowed:
        if option.lower() == text.lower():
            return option
    raise ValueError(f"Unsupported value '{value}'. Choose one of: {', '.join(allowed)}")


def generate_insights(
    holdings_frame,
    industries,
    summary,
    scores=None,
    investment_amount=None,
    risk_preference=None,
    investment_goal=None,
):
    """
    Build a list of (observation, reason) pairs from explicit rules.
    """
    risk_preference = _preference_or_default(
        risk_preference, VALID_RISK_PREFERENCES, "Moderate"
    )
    investment_goal = _preference_or_default(investment_goal, VALID_GOALS, "Balanced")

    notes = []

    if investment_amount is not None:
        try:
            amount = float(investment_amount)
            if amount > 0 and summary["total_current"] and amount != summary["total_current"]:
                notes.append(
                    (
                        "The entered analysis amount differs from current portfolio value.",
                        f"Entered amount {amount:.2f} versus current value "
                        f"{summary['total_current']:.2f}. The calculations still use holding quantities.",
                    )
                )
        except (TypeError, ValueError):
            notes.append(
                (
                    "Investment amount could not be read as a number.",
                    "The amount field is used only as context for the write-up, not to change scores.",
                )
            )

    if summary["flags"]:
        for flag in summary["flags"]:
            notes.append((flag, "This flag is triggered by thresholds stored in config.py."))
    else:
        notes.append(
            (
                "No concentration flags were triggered at the current thresholds.",
                f"Largest holding threshold is {HIGH_HOLDING_CONCENTRATION * 100:.0f}% and "
                f"industry threshold is {HIGH_INDUSTRY_CONCENTRATION * 100:.0f}%.",
            )
        )

    if not industries.empty:
        top = industries.iloc[0]
        notes.append(
            (
                f"The largest industry allocation is {top['Industry']} at {top['Allocation %']:.1f}%.",
                "Industry shares are current-value weights grouped from the NIFTY 50 industry labels.",
            )
        )

    vols = holdings_frame.merge(
        scores[["Symbol", "Annualised Volatility", "Momentum Score", "Final Score"]]
        if scores is not None and not scores.empty
        else holdings_frame[["Symbol"]],
        on="Symbol",
        how="left",
    ) if scores is not None else holdings_frame

    if scores is not None and "Annualised Volatility" in vols.columns:
        vol_values = vols["Annualised Volatility"].dropna()
        if len(vol_values) >= 2:
            spread = vol_values.max() - vol_values.min()
            notes.append(
                (
                    "The portfolio contains stocks with different historical volatility levels.",
                    f"Annualised volatility across holdings spans {spread:.2%} in this dataset.",
                )
            )
        if risk_preference == "Conservative" and summary.get("portfolio_volatility"):
            notes.append(
                (
                    "A conservative preference is being used as context for reading historical risk.",
                    f"Historical portfolio volatility in this dataset is "
                    f"{summary['portfolio_volatility']:.2%} annualised. "
                    "Historical volatility is not a guarantee of future risk.",
                )
            )
        if risk_preference == "Growth-oriented" and "Momentum Score" in vols.columns:
            top_mom = vols.sort_values("Momentum Score", ascending=False).iloc[0]
            if pd.notna(top_mom.get("Momentum Score")):
                notes.append(
                    (
                        f"Under the project's scoring methodology, {top_mom['Symbol']} "
                        "has a higher momentum score among current holdings.",
                        "Momentum is the weighted mix of 3-month, 6-month and 12-month historical returns.",
                    )
                )

    if scores is not None and "Return 12M" in scores.columns:
        merged = holdings_frame.merge(scores[["Symbol", "Return 12M"]], on="Symbol", how="left")
        positive = merged[merged["Return 12M"] > 0]
        for _, row in positive.head(3).iterrows():
            notes.append(
                (
                    f"The available historical data shows a positive 12-month return for {row['Symbol']}.",
                    "This is a historical observation from cleaned closing prices, not a forecast.",
                )
            )

    if investment_goal == "Long-term":
        notes.append(
            (
                "A long-term goal is recorded for this analysis session.",
                "The tool still uses the same historical windows (up to about 12 months) "
                "and does not change the opportunity-score formula.",
            )
        )

    notes.append(
        (
            "These notes are analytical results for an academic project.",
            "They are not personalised financial advice and do not recommend buying or selling.",
        )
    )
    return notes, risk_preference, investment_goal
