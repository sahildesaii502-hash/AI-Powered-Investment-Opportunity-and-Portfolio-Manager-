"""
CSIT881 NIFTY 50 Investment Opportunity Scanner
Streamlit presentation layer for the existing backend.

Run from the project folder:
    streamlit run app.py

The backend modules in src/ are reused without changing their calculations.
Academic analysis tool only. Not financial advice.
"""

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from config import (  # noqa: E402
    DATA_QUALITY_CSV,
    HIGH_HOLDING_CONCENTRATION,
    HIGH_INDUSTRY_CONCENTRATION,
    LOW_INDUSTRY_COUNT,
    OPPORTUNITY_SCORES_CSV,
    VALID_GOALS,
    VALID_RISK_PREFERENCES,
)
from insights import generate_insights  # noqa: E402
from portfolio import analyse_portfolio  # noqa: E402


st.set_page_config(
    page_title="NIFTY 50 Investment Analysis",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ----------------------------- Styling -------------------------------------

st.markdown(
    """
    <style>
    .stApp {
        background: #f5f7fb;
    }

    [data-testid="stHeader"] {
        background: rgba(245,247,251,0.92);
    }

    [data-testid="stSidebar"] {
        background: #101828;
    }

    [data-testid="stSidebar"] * {
        color: #eef2f6;
    }

    .hero {
        padding: 28px 30px 25px 30px;
        border-radius: 18px;
        background: linear-gradient(135deg, #101828 0%, #1d3557 100%);
        color: white;
        margin-bottom: 22px;
        box-shadow: 0 8px 28px rgba(16,24,40,0.13);
    }

    .hero h1 {
        margin: 0 0 7px 0;
        font-size: 34px;
        letter-spacing: -0.8px;
    }

    .hero p {
        margin: 0;
        color: #d8e2ef;
        font-size: 15px;
    }

    .eyebrow {
        text-transform: uppercase;
        letter-spacing: 1.5px;
        font-size: 11px;
        font-weight: 700;
        color: #98b8db;
        margin-bottom: 8px;
    }

    .section-title {
        font-size: 23px;
        font-weight: 750;
        color: #172033;
        margin: 10px 0 4px 0;
    }

    .section-subtitle {
        color: #667085;
        font-size: 14px;
        margin-bottom: 16px;
    }

    .info-card {
        background: white;
        border: 1px solid #e4e7ec;
        border-radius: 14px;
        padding: 17px 18px;
        height: 100%;
        box-shadow: 0 2px 10px rgba(16,24,40,0.035);
    }

    .info-card .label {
        color: #667085;
        font-size: 12px;
        font-weight: 650;
        text-transform: uppercase;
        letter-spacing: .55px;
    }

    .info-card .value {
        color: #101828;
        font-size: 24px;
        font-weight: 750;
        margin-top: 4px;
    }

    .info-card .small {
        color: #667085;
        font-size: 12px;
        margin-top: 3px;
    }

    .score-pill {
        display: inline-block;
        padding: 4px 9px;
        border-radius: 999px;
        background: #eef4ff;
        color: #2457a6;
        font-size: 12px;
        font-weight: 700;
    }

    .note-card {
        background: #fff;
        border-left: 4px solid #3b82f6;
        border-radius: 9px;
        padding: 12px 15px;
        margin: 7px 0;
        border-top: 1px solid #e4e7ec;
        border-right: 1px solid #e4e7ec;
        border-bottom: 1px solid #e4e7ec;
    }

    .note-card strong {
        color: #172033;
    }

    .note-card span {
        color: #667085;
        font-size: 13px;
    }

    .footer {
        margin-top: 28px;
        padding: 18px 0 6px 0;
        border-top: 1px solid #dfe3ea;
        color: #667085;
        font-size: 12px;
        text-align: center;
    }

    div[data-testid="stMetric"] {
        background: white;
        border: 1px solid #e4e7ec;
        border-radius: 13px;
        padding: 13px 15px;
        box-shadow: 0 2px 10px rgba(16,24,40,0.035);
    }

    .stButton > button[kind="primary"] {
        border-radius: 9px;
        font-weight: 700;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ----------------------------- Helpers -------------------------------------

@st.cache_data(show_spinner=False)
def load_scores():
    return pd.read_csv(OPPORTUNITY_SCORES_CSV)


@st.cache_data(show_spinner=False)
def load_quality():
    if DATA_QUALITY_CSV.exists():
        return pd.read_csv(DATA_QUALITY_CSV)
    return pd.DataFrame()


def money(value):
    if pd.isna(value):
        return "—"
    return f"₹{value:,.0f}"


def pct(value, digits=1):
    if pd.isna(value):
        return "—"
    return f"{value:.{digits}f}%"


def score_label(value):
    if pd.isna(value):
        return "Not scored"
    if value >= 75:
        return "High score"
    if value >= 50:
        return "Mid-range"
    return "Lower score"


def section(title, subtitle=None):
    st.markdown(f'<div class="section-title">{title}</div>', unsafe_allow_html=True)
    if subtitle:
        st.markdown(
            f'<div class="section-subtitle">{subtitle}</div>',
            unsafe_allow_html=True,
        )


def card(label, value, small=""):
    st.markdown(
        f"""
        <div class="info-card">
            <div class="label">{label}</div>
            <div class="value">{value}</div>
            <div class="small">{small}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def make_score_chart(data, top_n=10):
    plot_data = data.dropna(subset=["Final Score"]).head(top_n).iloc[::-1]
    fig, ax = plt.subplots(figsize=(8.5, 5.1))
    ax.barh(plot_data["Symbol"], plot_data["Final Score"])
    ax.set_xlim(0, 100)
    ax.set_xlabel("Final score (0–100)")
    ax.set_title("Highest-scoring constituents under the project methodology")
    ax.grid(axis="x", alpha=0.18)
    fig.tight_layout()
    return fig


def make_risk_return_chart(data):
    plot_data = data.dropna(
        subset=["Return 12M", "Annualised Volatility"]
    ).copy()
    fig, ax = plt.subplots(figsize=(8.5, 5.1))
    ax.scatter(
        plot_data["Annualised Volatility"] * 100,
        plot_data["Return 12M"] * 100,
        alpha=0.78,
    )
    for _, row in plot_data.iterrows():
        ax.annotate(
            row["Symbol"],
            (row["Annualised Volatility"] * 100, row["Return 12M"] * 100),
            fontsize=7,
            xytext=(4, 4),
            textcoords="offset points",
        )
    ax.axhline(0, linewidth=0.8, alpha=0.35)
    ax.axvline(
        plot_data["Annualised Volatility"].median() * 100,
        linewidth=0.8,
        alpha=0.35,
    )
    ax.set_xlabel("Annualised historical volatility (%)")
    ax.set_ylabel("12-month historical return (%)")
    ax.set_title("Historical risk versus 12-month return")
    ax.grid(alpha=0.15)
    fig.tight_layout()
    return fig


def make_bar_chart(data, label_col, value_col, title, xlabel):
    plot_data = data.sort_values(value_col, ascending=True)
    fig, ax = plt.subplots(figsize=(8.5, 5.2))
    ax.barh(plot_data[label_col].astype(str), plot_data[value_col])
    ax.set_title(title)
    ax.set_xlabel(xlabel)
    ax.grid(axis="x", alpha=0.16)
    fig.tight_layout()
    return fig


# ----------------------------- Data check ----------------------------------

if not OPPORTUNITY_SCORES_CSV.exists():
    st.error(
        "The opportunity scores file is missing. Run the backend first with "
        "`python src/main.py` and choose option 5 to refresh the data."
    )
    st.stop()

try:
    scores = load_scores()
except Exception as exc:
    st.error(f"Could not load the opportunity scores file: {exc}")
    st.stop()

required_score_columns = {
    "Symbol",
    "Company Name",
    "Industry",
    "Final Score",
    "Return 12M",
    "Annualised Volatility",
}
missing_columns = required_score_columns.difference(scores.columns)
if missing_columns:
    st.error(
        "The opportunity score file is missing required columns: "
        + ", ".join(sorted(missing_columns))
    )
    st.stop()

eligible_scores = scores.dropna(subset=["Final Score"]).copy()
industries = sorted(scores["Industry"].dropna().unique().tolist())
symbols = sorted(scores["Symbol"].dropna().unique().tolist())


# ----------------------------- Sidebar -------------------------------------

with st.sidebar:
    st.markdown("## 📊 NIFTY 50")
    st.caption("CSIT881 • Investment Analysis System")
    st.divider()

    page = st.radio(
        "Navigate",
        [
            "🏠 Dashboard",
            "🎯 Opportunity Scanner",
            "💼 Portfolio Lab",
            "🔎 Data & Methodology",
        ],
        label_visibility="collapsed",
    )

    st.divider()
    st.markdown("### Project status")
    st.success(f"{len(scores)} constituents loaded")
    st.info(f"{len(eligible_scores)} constituents scored")

    st.caption(
        "Prices are historical data. This application is an academic "
        "analysis prototype and does not place trades."
    )


# ----------------------------- Header --------------------------------------

st.markdown(
    """
    <div class="hero">
        <div class="eyebrow">CSIT881 • Programming & Data Structures</div>
        <h1>NIFTY 50 Investment Analysis</h1>
        <p>
            A transparent academic dashboard for opportunity scoring,
            portfolio analysis, risk and diversification.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)


# ============================= DASHBOARD ===================================

if page == "🏠 Dashboard":
    section(
        "Project dashboard",
        "A presentation-ready overview of the dataset and the project's analytical framework.",
    )

    m1, m2, m3, m4 = st.columns(4)
    with m1:
        card("Universe", "NIFTY 50", "50 supplied constituents")
    with m2:
        card("Scored", str(len(eligible_scores)), "Rows with a final score")
    with m3:
        card("Score range", f"{eligible_scores['Final Score'].min():.1f}–{eligible_scores['Final Score'].max():.1f}", "0–100 methodology")
    with m4:
        card("Historical inputs", "3M / 6M / 12M", "Returns + annualised volatility")

    st.write("")
    left, right = st.columns([1.45, 1])

    with left:
        section(
            "Top opportunity scores",
            "These are the highest scores produced by the project's rules—not buy recommendations.",
        )
        top = eligible_scores.head(10).copy()
        display = top[
            ["Symbol", "Company Name", "Industry", "Final Score", "P/E"]
        ].copy()
        display["Score interpretation"] = display["Final Score"].map(score_label)
        st.dataframe(
            display,
            hide_index=True,
            use_container_width=True,
            column_config={
                "Final Score": st.column_config.ProgressColumn(
                    "Final Score", min_value=0, max_value=100, format="%.1f"
                ),
                "P/E": st.column_config.NumberColumn("P/E", format="%.2f"),
            },
        )

    with right:
        section(
            "How the score works",
            "The weights are taken directly from the project's backend configuration.",
        )
        card("Valuation", "40%", "Lower valid P/E receives a higher score")
        st.write("")
        card("Momentum", "35%", "3M 30% • 6M 30% • 12M 40%")
        st.write("")
        card("Volatility / risk", "25%", "Lower historical volatility scores higher")

    st.write("")
    c1, c2 = st.columns(2)
    with c1:
        section("Score ranking")
        st.pyplot(make_score_chart(eligible_scores, 10), use_container_width=True)
    with c2:
        section("Risk versus return")
        st.pyplot(make_risk_return_chart(scores), use_container_width=True)

    st.info(
        "Interpretation: the score is a cross-sectional academic ranking based on "
        "valuation, historical momentum and historical volatility. It is not a forecast."
    )


# ========================== OPPORTUNITY SCANNER ============================

elif page == "🎯 Opportunity Scanner":
    section(
        "Opportunity scanner",
        "Explore the 0–100 opportunity score while keeping the project's original methodology unchanged.",
    )

    c1, c2, c3 = st.columns([1.15, 1.15, 1])
    with c1:
        industry_filter = st.selectbox("Industry", ["All industries"] + industries)
    with c2:
        top_n = st.slider("Number of rows", min_value=5, max_value=50, value=15)
    with c3:
        sort_by = st.selectbox(
            "Sort by",
            ["Final Score", "Return 12M", "Momentum Score", "Volatility Score"],
        )

    if industry_filter == "All industries":
        filtered = scores.copy()
    else:
        filtered = scores[scores["Industry"] == industry_filter].copy()

    filtered = filtered.sort_values(
        sort_by,
        ascending=False if sort_by != "Volatility Score" else False,
        na_position="last",
    )
    shown = filtered.head(top_n).copy()

    table = shown.copy()
    for col in ["Return 3M", "Return 6M", "Return 12M", "Annualised Volatility"]:
        if col in table.columns:
            table[col] = table[col] * 100

    st.dataframe(
        table,
        hide_index=True,
        use_container_width=True,
        column_config={
            "Final Score": st.column_config.ProgressColumn(
                "Final Score", min_value=0, max_value=100, format="%.1f"
            ),
            "Valuation Score": st.column_config.NumberColumn(
                "Valuation Score", format="%.1f"
            ),
            "Momentum Score": st.column_config.NumberColumn(
                "Momentum Score", format="%.1f"
            ),
            "Volatility Score": st.column_config.NumberColumn(
                "Volatility Score", format="%.1f"
            ),
            "P/E": st.column_config.NumberColumn("P/E", format="%.2f"),
            "Return 3M": st.column_config.NumberColumn("Return 3M", format="%.1f%%"),
            "Return 6M": st.column_config.NumberColumn("Return 6M", format="%.1f%%"),
            "Return 12M": st.column_config.NumberColumn("Return 12M", format="%.1f%%"),
            "Annualised Volatility": st.column_config.NumberColumn(
                "Annualised Volatility", format="%.1f%%"
            ),
        },
    )

    st.write("")
    selected_symbol = st.selectbox(
        "Inspect one constituent",
        filtered["Symbol"].tolist() if not filtered.empty else symbols,
    )

    selected = scores[scores["Symbol"] == selected_symbol].iloc[0]
    a, b, c, d = st.columns(4)
    with a:
        card("Final score", f"{selected['Final Score']:.1f}", score_label(selected["Final Score"]))
    with b:
        card("P/E", f"{selected['P/E']:.2f}" if pd.notna(selected["P/E"]) else "N/A", "Trailing P/E in supplied data")
    with c:
        card("12M return", pct(selected["Return 12M"] * 100), "Historical")
    with d:
        card("Volatility", pct(selected["Annualised Volatility"] * 100), "Annualised historical")

    st.write("")
    section(
        f"{selected_symbol} — component breakdown",
        f"{selected['Company Name']} • {selected['Industry']}",
    )
    components = pd.DataFrame(
        {
            "Component": ["Valuation", "Momentum", "Volatility / Risk", "Final"],
            "Score": [
                selected["Valuation Score"],
                selected["Momentum Score"],
                selected["Volatility Score"],
                selected["Final Score"],
            ],
        }
    )
    st.bar_chart(components.set_index("Component")["Score"], y_label="Score")

    st.warning(
        "Important limitation: P/E is not fully comparable across every industry, "
        "and missing P/E values are not invented. When P/E is unavailable, the backend "
        "renormalises the remaining score weights."
    )


# ============================== PORTFOLIO ==================================

elif page == "💼 Portfolio Lab":
    section(
        "Portfolio analysis lab",
        "Enter a small sample portfolio or your own holdings. The backend calculates current value using the latest price available in the project's cleaned data.",
    )

    st.markdown(
        """
        <div class="info-card">
            <b>How to enter data</b><br>
            Choose a NIFTY 50 symbol, enter the number of shares and the purchase
            price. Add rows with <b>+ Add row</b>. Duplicate symbols are rejected
            by the existing backend validation.
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.write("")

    if "portfolio_editor" not in st.session_state:
        st.session_state.portfolio_editor = pd.DataFrame(
            {
                "symbol": ["TCS", "HDFCBANK"],
                "quantity": [10.0, 20.0],
                "purchase_price": [3000.0, 1500.0],
            }
        )

    edited = st.data_editor(
        st.session_state.portfolio_editor,
        num_rows="dynamic",
        use_container_width=True,
        hide_index=True,
        key="portfolio_editor_widget",
        column_config={
            "symbol": st.column_config.SelectboxColumn(
                "NIFTY 50 symbol",
                options=symbols,
                required=True,
            ),
            "quantity": st.column_config.NumberColumn(
                "Quantity",
                min_value=0.0,
                step=1.0,
                format="%.2f",
                required=True,
            ),
            "purchase_price": st.column_config.NumberColumn(
                "Purchase price (₹)",
                min_value=0.0,
                step=100.0,
                format="₹%.2f",
                required=True,
            ),
        },
    )

    st.write("")
    c1, c2, c3 = st.columns([1.2, 1, 1])
    with c1:
        analysis_amount = st.text_input(
            "Analysis amount (optional)",
            placeholder="Example: 100000",
        )
    with c2:
        risk = st.selectbox("Risk preference", VALID_RISK_PREFERENCES, index=1)
    with c3:
        goal = st.selectbox("Goal", VALID_GOALS, index=1)

    analyse = st.button(
        "Analyse portfolio",
        type="primary",
        use_container_width=True,
    )

    if analyse:
        rows = edited.dropna(
            subset=["symbol", "quantity", "purchase_price"]
        ).copy()

        holdings = [
            {
                "symbol": str(row["symbol"]),
                "quantity": str(row["quantity"]),
                "purchase_price": str(row["purchase_price"]),
            }
            for _, row in rows.iterrows()
        ]

        if not holdings:
            st.warning("Please enter at least one complete holding.")
        else:
            try:
                frame, industry_table, summary = analyse_portfolio(holdings)
                notes, _, _ = generate_insights(
                    frame,
                    industry_table,
                    summary,
                    scores=scores,
                    investment_amount=analysis_amount or None,
                    risk_preference=risk,
                    investment_goal=goal,
                )
                st.session_state.portfolio_result = {
                    "frame": frame,
                    "industry": industry_table,
                    "summary": summary,
                    "notes": notes,
                    "risk": risk,
                    "goal": goal,
                }
            except ValueError as exc:
                st.error(f"Input error: {exc}")
            except Exception as exc:
                st.error(
                    "The portfolio could not be analysed. Check that the symbols, "
                    "quantities and purchase prices are valid and that the processed "
                    f"price files are present.\n\nDetails: {exc}"
                )

    result = st.session_state.get("portfolio_result")

    if result:
        frame = result["frame"]
        industry_table = result["industry"]
        summary = result["summary"]
        notes = result["notes"]

        st.write("")
        section("Portfolio snapshot", "Calculated from the existing backend output.")

        k1, k2, k3, k4 = st.columns(4)
        with k1:
            card("Invested value", money(summary["total_invested"]), "Purchase value")
        with k2:
            card("Current value", money(summary["total_current"]), "Latest available cleaned price")
        with k3:
            pl_text = money(summary["total_profit_loss"])
            card("Profit / loss", pl_text, f"Return: {summary['total_return_pct']:.2f}%")
        with k4:
            card("Holdings", str(summary["holdings_count"]), f"{summary['industry_count']} industries")

        st.write("")
        section("Holdings detail")
        holdings_display = frame.copy()
        for col in [
            "Purchase Price",
            "Current Price",
            "Purchase Value",
            "Current Value",
            "Profit/Loss",
        ]:
            holdings_display[col] = holdings_display[col].round(2)
        holdings_display["Allocation %"] = holdings_display["Allocation %"].round(1)
        holdings_display["Return %"] = holdings_display["Return %"].round(2)

        st.dataframe(
            holdings_display,
            hide_index=True,
            use_container_width=True,
            column_config={
                "Purchase Price": st.column_config.NumberColumn(
                    "Purchase price", format="₹%.2f"
                ),
                "Current Price": st.column_config.NumberColumn(
                    "Current price", format="₹%.2f"
                ),
                "Purchase Value": st.column_config.NumberColumn(
                    "Purchase value", format="₹%.2f"
                ),
                "Current Value": st.column_config.NumberColumn(
                    "Current value", format="₹%.2f"
                ),
                "Profit/Loss": st.column_config.NumberColumn(
                    "Profit / Loss", format="₹%.2f"
                ),
                "Return %": st.column_config.NumberColumn(
                    "Return", format="%.2f%%"
                ),
                "Allocation %": st.column_config.NumberColumn(
                    "Allocation", format="%.1f%%"
                ),
            },
        )

        st.write("")
        section("Allocation & diversification")

        a, b = st.columns(2)
        with a:
            if not frame.empty:
                allocation_chart = make_bar_chart(
                    frame[["Symbol", "Allocation %"]],
                    "Symbol",
                    "Allocation %",
                    "Current-value allocation by holding",
                    "Allocation (%)",
                )
                st.pyplot(allocation_chart, use_container_width=True)

        with b:
            if not industry_table.empty:
                industry_chart = make_bar_chart(
                    industry_table,
                    "Industry",
                    "Allocation %",
                    "Current-value allocation by industry",
                    "Allocation (%)",
                )
                st.pyplot(industry_chart, use_container_width=True)

        r1, r2, r3, r4 = st.columns(4)
        with r1:
            card("Largest holding", pct(summary["largest_holding_pct"]), "Concentration")
        with r2:
            card("Top 3 concentration", pct(summary["top3_concentration_pct"]), "Combined current value")
        with r3:
            vol = summary["portfolio_volatility"]
            card("Annualised volatility", pct(vol * 100) if pd.notna(vol) else "N/A", "Historical")
        with r4:
            dd = summary["max_drawdown"]
            card("Maximum drawdown", pct(dd * 100) if pd.notna(dd) else "N/A", "Historical path")

        if summary["flags"]:
            st.write("")
            section("Risk & diversification flags")
            for flag in summary["flags"]:
                st.warning(flag)
        else:
            st.success(
                "No concentration flags were triggered under the thresholds stored in the backend."
            )

        returns = summary.get("portfolio_returns")
        if returns is not None and len(returns) > 1:
            st.write("")
            section(
                "Historical portfolio path",
                "Growth of 1 using constant current-value weights over overlapping historical dates.",
            )
            wealth = (1 + pd.Series(returns).fillna(0)).cumprod()
            st.line_chart(wealth, y_label="Growth of 1")

        st.write("")
        section(
            "Analytical observations",
            f"Context used: {result['risk']} risk preference • {result['goal']} goal",
        )
        for observation, why in notes:
            st.markdown(
                f"""
                <div class="note-card">
                    <strong>{observation}</strong><br>
                    <span>Why: {why}</span>
                </div>
                """,
                unsafe_allow_html=True,
            )

        st.caption(
            "These observations are generated by explicit rules in the backend. "
            "They are not personalised investment recommendations."
        )


# ========================= DATA & METHODOLOGY ===============================

else:
    section(
        "Data quality & methodology",
        "Use this page during your presentation to explain where the numbers come from and what the system checks.",
    )

    quality = load_quality()

    if quality.empty:
        st.info("No data-quality report was found.")
    else:
        ok_count = int((quality["Status"] == "OK").sum()) if "Status" in quality else 0
        info_count = int((quality["Status"] == "INFO").sum()) if "Status" in quality else 0
        issue_count = int((quality["Status"] == "ISSUE").sum()) if "Status" in quality else 0

        q1, q2, q3, q4 = st.columns(4)
        with q1:
            card("Quality checks", str(len(quality)), "Rows in audit report")
        with q2:
            card("OK", str(ok_count), "Passed checks")
        with q3:
            card("Information", str(info_count), "Known limitations / notes")
        with q4:
            card("Issues", str(issue_count), "Reported issues")

        st.write("")
        st.dataframe(quality, hide_index=True, use_container_width=True)

    st.write("")
    section("Scoring methodology")

    m1, m2, m3 = st.columns(3)
    with m1:
        card("Valuation", "40%", "Lower valid trailing P/E → higher score")
    with m2:
        card("Momentum", "35%", "3M 30% • 6M 30% • 12M 40%")
    with m3:
        card("Volatility / Risk", "25%", "Lower historical volatility → higher score")

    with st.expander("Why is the final score 0–100?"):
        st.write(
            "Component scores use cross-sectional percentile ranking. "
            "This keeps the three components on a common 0–100 scale before "
            "their configured weights are combined."
        )

    with st.expander("What happens when P/E is missing?"):
        st.write(
            "The project does not invent a P/E value. The valuation component is "
            "left missing and the momentum and volatility weights are renormalised "
            "so the available components still form the final score."
        )

    with st.expander("What does historical volatility mean?"):
        st.write(
            "Daily return is calculated from consecutive closing prices. "
            "Annualised volatility is the sample standard deviation of daily "
            "returns multiplied by the square root of 252 trading days."
        )

    with st.expander("Portfolio risk assumptions"):
        st.write(
            "Portfolio historical volatility uses current-value weights across "
            "dates where all selected holdings have aligned daily return data. "
            "Maximum drawdown is calculated from the resulting growth-of-1 path."
        )

    with st.expander("Project limitations"):
        st.write(
            "Prices are historical rather than real-time. Yahoo Finance data can "
            "fail or lag. Trailing P/E is incomplete and is not sector-neutral. "
            "NIFTY 50 membership comes from the supplied assignment file and can "
            "change over time."
        )

    st.write("")
    section("Programming concepts demonstrated")
    concepts = pd.DataFrame(
        {
            "Concept": [
                "Lists",
                "Dictionaries",
                "Tuples",
                "DataFrames",
                "Loops",
                "Conditionals",
                "Functions",
                "File handling",
                "Sorting / filtering",
            ],
            "Where used": [
                "Required columns, holdings and insight notes",
                "Download records, portfolio summaries and validation reports",
                "Allowed risk and goal values",
                "Constituents, prices, metrics, scores and portfolio tables",
                "Ticker processing, metrics and menu flow",
                "Validation, missing data and menu choices",
                "Separate modules for each major task",
                "CSV input and processed output",
                "Score ranking and DataFrame filtering",
            ],
        }
    )
    st.dataframe(concepts, hide_index=True, use_container_width=True)

    st.info(
        f"Portfolio concentration thresholds: {HIGH_HOLDING_CONCENTRATION:.0%} "
        f"for a single holding, {HIGH_INDUSTRY_CONCENTRATION:.0%} for an industry, "
        f"and {LOW_INDUSTRY_COUNT} or fewer industries for the low-diversification flag."
    )


st.markdown(
    """
    <div class="footer">
        CSIT881 NIFTY 50 Investment Analysis • Academic project •
        Historical data only • Not financial advice
    </div>
    """,
    unsafe_allow_html=True,
)
