"""
Command-line entry point for the CSIT881 NIFTY 50 analysis project.
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pandas as pd

from config import (
    DATA_QUALITY_CSV,
    MASTER_CSV,
    OPPORTUNITY_SCORES_CSV,
)
from data_cleaner import clean_all_raw_prices
from data_fetcher import collect_valuation_data, download_all_stocks, download_test_stock
from data_loader import load_or_build_master, print_loader_summary
from indicators import build_stock_metrics
from insights import generate_insights
from portfolio import analyse_portfolio, prompt_portfolio
from scoring import build_opportunity_scores
from visualisations import generate_all_charts


LAST_PORTFOLIO = {
    "holdings": None,
    "industries": None,
    "summary": None,
}


def banner():
    print("=" * 40)
    print("NIFTY 50 INVESTMENT ANALYSIS SYSTEM")
    print("=" * 40)
    print("Academic analysis tool. Not financial advice.")
    print()


def menu():
    print("1. View NIFTY 50 opportunity scores")
    print("2. Analyse a portfolio")
    print("3. View portfolio risk and diversification")
    print("4. Generate charts")
    print("5. Refresh market data and scores")
    print("6. Exit")
    print()


def read_choice():
    choice = input("Select an option (1-6): ").strip()
    return choice


def refresh_pipeline(include_download=True):
    """Rebuild processed files from the constituent CSV and market data."""
    master, validation = load_or_build_master()
    print_loader_summary(master, validation)
    if validation["errors"]:
        print("Stopped: constituent file failed validation.")
        return None
    if include_download:
        test = download_test_stock(master)
        if test.get("status") not in ("SUCCESS", "SKIPPED_EXISTING"):
            print("One-stock test failed. Continuing with any existing files only.")
        download_all_stocks(master)
        collect_valuation_data(master, use_cache=True)
    clean_all_raw_prices(master)
    metrics = build_stock_metrics(master)
    scores = build_opportunity_scores(metrics)
    write_quality_audit(master, scores)
    return scores


def write_quality_audit(master, scores):
    """Append a concise audit block to the data-quality report."""
    rows = [
        {
            "Check": "master_constituents",
            "Value": len(master),
            "Status": "OK" if len(master) == 50 else "ISSUE",
            "Details": "NIFTY 50 membership is the supplied list and can change over time.",
        },
        {
            "Check": "scored_constituents",
            "Value": int(scores["Final Score"].notna().sum()),
            "Status": "OK",
            "Details": "Unscored rows remain visible in opportunity_scores.csv.",
        },
        {
            "Check": "missing_pe",
            "Value": int(scores["P/E"].isna().sum()),
            "Status": "INFO",
            "Details": "Missing P/E is not invented; scores are renormalised.",
        },
        {
            "Check": "data_period_note",
            "Value": "",
            "Status": "INFO",
            "Details": "Prices are historical Yahoo Finance daily bars, not real-time quotes.",
        },
    ]
    extra = pd.DataFrame(rows)
    extra.to_csv(DATA_QUALITY_CSV, mode="a", header=not Path(DATA_QUALITY_CSV).exists(), index=False)


def load_scores():
    if not OPPORTUNITY_SCORES_CSV.exists():
        print("Scores not found. Running the data pipeline (this needs internet for downloads).")
        return refresh_pipeline(include_download=True)
    return pd.read_csv(OPPORTUNITY_SCORES_CSV)


def show_scores():
    scores = load_scores()
    if scores is None:
        return
    print("\nNIFTY 50 opportunity scores (highest-scoring under this methodology first)")
    display = scores.copy()
    for column in ["Return 3M", "Return 6M", "Return 12M", "Annualised Volatility"]:
        if column in display.columns:
            display[column] = display[column].map(lambda value: f"{value:.2%}" if pd.notna(value) else "")
    print(display.head(15).to_string(index=False))
    print("\nThe top row is the highest-scoring result under the project methodology.")
    print("It is not labelled a best stock or a buy recommendation.\n")


def run_portfolio():
    try:
        holdings, industries, summary = prompt_portfolio()
    except ValueError as error:
        print(f"Input error: {error}")
        return
    LAST_PORTFOLIO["holdings"] = holdings
    LAST_PORTFOLIO["industries"] = industries
    LAST_PORTFOLIO["summary"] = summary
    print("\nHoldings")
    print(holdings.to_string(index=False))
    print("\nPortfolio totals")
    print(f"Invested value: {summary['total_invested']:.2f}")
    print(f"Current value:  {summary['total_current']:.2f}")
    print(f"Profit/Loss:    {summary['total_profit_loss']:.2f}")
    print(f"Return %:       {summary['total_return_pct']:.2f}")
    print("\nIndustry allocation")
    print(industries.to_string(index=False))
    try:
        amount = input("Optional analysis amount (Enter to skip): ").strip()
        risk = input("Risk preference Conservative / Moderate / Growth-oriented [Moderate]: ").strip() or None
        goal = input("Goal Long-term / Balanced / Growth-oriented [Balanced]: ").strip() or None
        scores = pd.read_csv(OPPORTUNITY_SCORES_CSV) if OPPORTUNITY_SCORES_CSV.exists() else None
        notes, _, _ = generate_insights(
            holdings,
            industries,
            summary,
            scores=scores,
            investment_amount=amount or None,
            risk_preference=risk,
            investment_goal=goal,
        )
        print("\nAnalytical observations")
        for observation, reason in notes:
            print(f"- {observation}")
            print(f"  Why: {reason}")
    except ValueError as error:
        print(f"Preference input error: {error}")


def show_risk():
    if LAST_PORTFOLIO["summary"] is None:
        print("Analyse a portfolio first (option 2).")
        return
    summary = LAST_PORTFOLIO["summary"]
    print("\nRisk and diversification")
    print(f"Number of holdings: {summary['holdings_count']}")
    print(f"Industries represented: {summary['industry_count']}")
    print(f"Largest holding: {summary['largest_holding_pct']:.2f}%")
    print(f"Top 3 concentration: {summary['top3_concentration_pct']:.2f}%")
    if pd.notna(summary["portfolio_volatility"]):
        print(f"Historical portfolio volatility (annualised): {summary['portfolio_volatility']:.2%}")
    else:
        print("Historical portfolio volatility: not enough overlapping data.")
    if pd.notna(summary["max_drawdown"]):
        print(f"Maximum drawdown on the constant-weight path: {summary['max_drawdown']:.2%}")
    for flag in summary["flags"]:
        print(f"Flag: {flag}")
    print("These flags are analytical, not investment recommendations.\n")


def run_charts():
    scores = load_scores()
    if scores is None:
        return
    generate_all_charts(
        scores,
        holdings_frame=LAST_PORTFOLIO["holdings"],
        industries=LAST_PORTFOLIO["industries"],
        portfolio_returns=None
        if LAST_PORTFOLIO["summary"] is None
        else LAST_PORTFOLIO["summary"].get("portfolio_returns"),
    )


def main():
    if len(sys.argv) > 1 and sys.argv[1] in ("--build", "--refresh"):
        refresh_pipeline(include_download=True)
        return
    banner()
    if not MASTER_CSV.exists():
        print("Building the NIFTY 50 master file from the uploaded CSV...")
        load_or_build_master()
    while True:
        menu()
        choice = read_choice()
        if choice == "1":
            show_scores()
        elif choice == "2":
            run_portfolio()
        elif choice == "3":
            show_risk()
        elif choice == "4":
            run_charts()
        elif choice == "5":
            refresh_pipeline(include_download=True)
        elif choice == "6":
            print("Goodbye.")
            break
        else:
            print("Please enter a number from 1 to 6.\n")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nStopped by user.")
