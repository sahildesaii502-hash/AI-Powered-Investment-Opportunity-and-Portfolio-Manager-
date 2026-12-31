"""
User-entered portfolio calculations.

The user types Symbol, Quantity and Purchase Price. There is no broker
connection. The latest cleaned Close is used as the project price.

Assumptions for historical portfolio volatility:
- Current-value weights are held constant through the overlapping dates.
- Daily portfolio return is the weighted sum of aligned stock returns.
- Annualised volatility uses 252 trading days.
"""

import numpy as np
import pandas as pd

from config import (
    HIGH_HOLDING_CONCENTRATION,
    HIGH_INDUSTRY_CONCENTRATION,
    LOW_INDUSTRY_COUNT,
    MASTER_CSV,
    PORTFOLIO_RESULTS_CSV,
    PROCESSED_PRICE_DIR,
    STOCK_METRICS_CSV,
    TOP_HOLDINGS_FOR_CONCENTRATION,
    TRADING_DAYS_PER_YEAR,
)
from utils import ensure_directories, price_csv_path


def load_master_lookup():
    master = pd.read_csv(MASTER_CSV)
    return master.set_index("Symbol", drop=False)


def latest_price(symbol):
    path = price_csv_path(PROCESSED_PRICE_DIR, symbol)
    if not path.exists():
        metrics = pd.read_csv(STOCK_METRICS_CSV) if STOCK_METRICS_CSV.exists() else None
        if metrics is not None:
            match = metrics[metrics["Symbol"] == symbol]
            if not match.empty and pd.notna(match.iloc[0]["Latest Price"]):
                return float(match.iloc[0]["Latest Price"])
        return np.nan
    frame = pd.read_csv(path)
    close = pd.to_numeric(frame["Close"], errors="coerce").dropna()
    if close.empty:
        return np.nan
    return float(close.iloc[-1])


def validate_holding(symbol, quantity, purchase_price, master_lookup, seen_symbols):
    """Return (ok, error_message)."""
    symbol = str(symbol).strip().upper()
    if symbol not in master_lookup.index:
        # Allow mixed-case symbols that exist exactly as in the CSV.
        exact = [item for item in master_lookup.index if str(item).upper() == symbol]
        if not exact:
            return False, f"Unknown NIFTY 50 symbol: {symbol}"
        symbol = exact[0]
    if symbol in seen_symbols:
        return False, f"Duplicate holding for {symbol}. Combine quantities instead."
    try:
        quantity = float(quantity)
    except (TypeError, ValueError):
        return False, "Quantity must be a number."
    if quantity <= 0:
        return False, "Quantity must be positive."
    try:
        purchase_price = float(purchase_price)
    except (TypeError, ValueError):
        return False, "Purchase price must be a number."
    if purchase_price <= 0:
        return False, "Purchase price must be positive."
    return True, ""


def normalise_symbol(symbol, master_lookup):
    symbol = str(symbol).strip()
    if symbol in master_lookup.index:
        return symbol
    for item in master_lookup.index:
        if str(item).upper() == symbol.upper():
            return item
    return symbol


def holdings_to_frame(holdings, master_lookup=None):
    """
    holdings: list of dicts with keys symbol, quantity, purchase_price
    """
    if master_lookup is None:
        master_lookup = load_master_lookup()

    rows = []
    seen = set()
    for item in holdings:
        symbol = normalise_symbol(item["symbol"], master_lookup)
        ok, message = validate_holding(
            symbol, item["quantity"], item["purchase_price"], master_lookup, seen
        )
        if not ok:
            raise ValueError(message)
        seen.add(symbol)
        quantity = float(item["quantity"])
        purchase_price = float(item["purchase_price"])
        current_price = latest_price(symbol)
        purchase_value = quantity * purchase_price
        current_value = quantity * current_price if pd.notna(current_price) else np.nan
        profit_loss = current_value - purchase_value if pd.notna(current_value) else np.nan
        return_pct = (
            ((current_value / purchase_value) - 1) * 100
            if pd.notna(current_value) and purchase_value != 0
            else np.nan
        )
        info = master_lookup.loc[symbol]
        rows.append(
            {
                "Symbol": symbol,
                "Company Name": info["Company Name"],
                "Industry": info["Industry"],
                "Quantity": quantity,
                "Purchase Price": purchase_price,
                "Current Price": current_price,
                "Purchase Value": purchase_value,
                "Current Value": current_value,
                "Profit/Loss": profit_loss,
                "Return %": return_pct,
            }
        )

    frame = pd.DataFrame(rows)
    total_current = frame["Current Value"].sum(min_count=1)
    total_invested = frame["Purchase Value"].sum()
    frame["Allocation %"] = np.where(
        pd.notna(total_current) and total_current != 0,
        frame["Current Value"] / total_current * 100,
        np.nan,
    )
    return frame, total_invested, total_current


def industry_allocation(holdings_frame):
    grouped = holdings_frame.groupby("Industry", dropna=False)["Current Value"].sum()
    total = grouped.sum()
    if total == 0 or pd.isna(total):
        return pd.DataFrame(columns=["Industry", "Value", "Allocation %"])
    result = grouped.reset_index()
    result.columns = ["Industry", "Value"]
    result["Allocation %"] = result["Value"] / total * 100
    return result.sort_values("Allocation %", ascending=False)


def concentration_stats(holdings_frame):
    allocations = holdings_frame["Allocation %"].dropna().sort_values(ascending=False)
    largest = float(allocations.iloc[0]) if not allocations.empty else np.nan
    top_n = float(allocations.head(TOP_HOLDINGS_FOR_CONCENTRATION).sum()) if not allocations.empty else np.nan
    industries = holdings_frame["Industry"].nunique(dropna=True)
    flags = []
    if pd.notna(largest) and largest / 100 >= HIGH_HOLDING_CONCENTRATION:
        flags.append(
            f"High holding concentration: largest position is {largest:.1f}% "
            f"(threshold {HIGH_HOLDING_CONCENTRATION * 100:.0f}%)."
        )
    industry_table = industry_allocation(holdings_frame)
    if not industry_table.empty:
        top_industry_share = float(industry_table.iloc[0]["Allocation %"])
        if top_industry_share / 100 >= HIGH_INDUSTRY_CONCENTRATION:
            flags.append(
                f"High industry concentration: {industry_table.iloc[0]['Industry']} "
                f"is {top_industry_share:.1f}% of current value "
                f"(threshold {HIGH_INDUSTRY_CONCENTRATION * 100:.0f}%)."
            )
    if industries <= LOW_INDUSTRY_COUNT:
        flags.append(
            f"Low industry diversification: {industries} industries represented "
            f"(threshold {LOW_INDUSTRY_COUNT})."
        )
    return {
        "holdings_count": int(len(holdings_frame)),
        "largest_holding_pct": largest,
        "top3_concentration_pct": top_n,
        "industry_count": int(industries),
        "flags": flags,
    }


def aligned_daily_returns(symbols):
    """Outer-join daily returns, then keep dates present for every holding."""
    series_list = []
    for symbol in symbols:
        path = price_csv_path(PROCESSED_PRICE_DIR, symbol)
        if not path.exists():
            return pd.DataFrame()
        frame = pd.read_csv(path)
        frame["Date"] = pd.to_datetime(frame["Date"], errors="coerce")
        if "DailyReturn" not in frame.columns:
            frame["DailyReturn"] = pd.to_numeric(frame["Close"], errors="coerce").pct_change()
        one = frame.dropna(subset=["Date"]).set_index("Date")["DailyReturn"]
        one.name = symbol
        series_list.append(one)
    if not series_list:
        return pd.DataFrame()
    combined = pd.concat(series_list, axis=1, join="inner")
    return combined.dropna()


def portfolio_historical_risk(holdings_frame):
    """Constant current-value weights on overlapping daily returns."""
    if holdings_frame.empty or holdings_frame["Current Value"].isna().any():
        return {"annualised_volatility": np.nan, "max_drawdown": np.nan, "obs": 0}

    total = holdings_frame["Current Value"].sum()
    if total == 0:
        return {"annualised_volatility": np.nan, "max_drawdown": np.nan, "obs": 0}

    weights = holdings_frame.set_index("Symbol")["Current Value"] / total
    returns = aligned_daily_returns(list(holdings_frame["Symbol"]))
    if returns.empty or len(returns) < 2:
        return {"annualised_volatility": np.nan, "max_drawdown": np.nan, "obs": int(len(returns))}

    aligned_weights = weights.reindex(returns.columns).fillna(0)
    portfolio_returns = returns.mul(aligned_weights, axis=1).sum(axis=1)
    vol = float(portfolio_returns.std(ddof=1) * np.sqrt(TRADING_DAYS_PER_YEAR))
    wealth = (1 + portfolio_returns).cumprod()
    drawdown = wealth / wealth.cummax() - 1
    max_drawdown = float(drawdown.min()) if not drawdown.empty else np.nan
    return {
        "annualised_volatility": vol,
        "max_drawdown": max_drawdown,
        "obs": int(len(portfolio_returns)),
        "returns": portfolio_returns,
    }


def analyse_portfolio(holdings):
    master_lookup = load_master_lookup()
    holdings_frame, total_invested, total_current = holdings_to_frame(holdings, master_lookup)
    total_pl = total_current - total_invested if pd.notna(total_current) else np.nan
    total_return = (
        ((total_current / total_invested) - 1) * 100
        if pd.notna(total_current) and total_invested != 0
        else np.nan
    )
    industries = industry_allocation(holdings_frame)
    concentration = concentration_stats(holdings_frame)
    risk = portfolio_historical_risk(holdings_frame)

    summary = {
        "total_invested": float(total_invested),
        "total_current": float(total_current) if pd.notna(total_current) else np.nan,
        "total_profit_loss": float(total_pl) if pd.notna(total_pl) else np.nan,
        "total_return_pct": float(total_return) if pd.notna(total_return) else np.nan,
        "holdings_count": concentration["holdings_count"],
        "largest_holding_pct": concentration["largest_holding_pct"],
        "top3_concentration_pct": concentration["top3_concentration_pct"],
        "industry_count": concentration["industry_count"],
        "flags": concentration["flags"],
        "portfolio_volatility": risk["annualised_volatility"],
        "max_drawdown": risk["max_drawdown"],
        "risk_observations": risk["obs"],
        "portfolio_returns": risk.get("returns"),
    }

    ensure_directories()
    holdings_frame.to_csv(PORTFOLIO_RESULTS_CSV, index=False)
    return holdings_frame, industries, summary


def prompt_portfolio():
    """Interactive entry used by the command-line menu."""
    print("Enter holdings. Leave the symbol blank to finish.")
    holdings = []
    while True:
        symbol = input("Symbol: ").strip()
        if symbol == "":
            break
        quantity = input("Quantity: ").strip()
        price = input("Purchase price: ").strip()
        holdings.append(
            {"symbol": symbol, "quantity": quantity, "purchase_price": price}
        )
    if not holdings:
        raise ValueError("No holdings were entered.")
    return analyse_portfolio(holdings)


if __name__ == "__main__":
    print("Run this module from main.py so the full menu is available.")
