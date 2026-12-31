"""
Academic charts saved under charts/. Matplotlib only. No 3D plots.
"""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

from config import CHARTS_DIR, OPPORTUNITY_SCORES_CSV
from utils import ensure_directories


def _save(figure, filename):
    ensure_directories()
    path = Path(CHARTS_DIR) / filename
    figure.tight_layout()
    figure.savefig(path, dpi=150)
    plt.close(figure)
    return path


def chart_opportunity_ranking(scores=None, top_n=10):
    if scores is None:
        scores = pd.read_csv(OPPORTUNITY_SCORES_CSV)
    plot_data = scores.dropna(subset=["Final Score"]).head(top_n).iloc[::-1]
    figure, axis = plt.subplots(figsize=(10, 6))
    axis.barh(plot_data["Symbol"], plot_data["Final Score"], color="#1f4e79")
    axis.set_xlabel("Final Score (0-100)")
    axis.set_title(f"Highest-scoring NIFTY 50 stocks under the project methodology (top {top_n})")
    axis.set_xlim(0, 100)
    return _save(figure, "opportunity_score_ranking.png")


def chart_portfolio_allocation(holdings_frame):
    figure, axis = plt.subplots(figsize=(8, 8))
    axis.pie(
        holdings_frame["Current Value"],
        labels=holdings_frame["Symbol"],
        autopct="%1.1f%%",
        startangle=90,
    )
    axis.set_title("Portfolio allocation by current value")
    return _save(figure, "portfolio_allocation.png")


def chart_industry_allocation(industry_frame):
    figure, axis = plt.subplots(figsize=(10, 6))
    ordered = industry_frame.sort_values("Allocation %")
    axis.barh(ordered["Industry"], ordered["Allocation %"], color="#2e75b6")
    axis.set_xlabel("Allocation of current value (%)")
    axis.set_title("Portfolio industry allocation")
    return _save(figure, "portfolio_industry_allocation.png")


def chart_portfolio_performance(portfolio_returns):
    if portfolio_returns is None or len(portfolio_returns) < 2:
        return None
    wealth = (1 + portfolio_returns).cumprod()
    figure, axis = plt.subplots(figsize=(10, 5))
    axis.plot(wealth.index, wealth.values, color="#1f4e79")
    axis.set_title("Indexed historical portfolio path (starting at 1.0)")
    axis.set_xlabel("Date")
    axis.set_ylabel("Growth of 1 invested (constant current weights)")
    axis.axhline(1.0, color="grey", linewidth=0.8)
    return _save(figure, "portfolio_performance.png")


def chart_risk_return(scores):
    plot_data = scores.dropna(subset=["Return 12M", "Annualised Volatility"])
    if plot_data.empty:
        return None
    figure, axis = plt.subplots(figsize=(8, 6))
    axis.scatter(
        plot_data["Annualised Volatility"] * 100,
        plot_data["Return 12M"] * 100,
        alpha=0.8,
        color="#c45911",
    )
    for _, row in plot_data.iterrows():
        axis.annotate(row["Symbol"], (row["Annualised Volatility"] * 100, row["Return 12M"] * 100), fontsize=7)
    axis.set_xlabel("Annualised historical volatility (%)")
    axis.set_ylabel("12-month historical return (%)")
    axis.set_title("NIFTY 50 historical risk versus 12-month return")
    return _save(figure, "risk_vs_return.png")


def generate_all_charts(scores, holdings_frame=None, industries=None, portfolio_returns=None):
    saved = []
    saved.append(chart_opportunity_ranking(scores))
    saved.append(chart_risk_return(scores))
    if holdings_frame is not None and not holdings_frame.empty:
        saved.append(chart_portfolio_allocation(holdings_frame))
    if industries is not None and not industries.empty:
        saved.append(chart_industry_allocation(industries))
    performance = chart_portfolio_performance(portfolio_returns)
    if performance:
        saved.append(performance)
    print("Charts saved:")
    for path in saved:
        if path:
            print(f"  {path}")
    return [path for path in saved if path]
