# REPORT_NOTES.md — CSIT881 report support

Do not paste fabricated numbers into the university report. Replace every `[INSERT …]` marker with output from a real run of this project.

## 1. Title

AI Investment Opportunity Scanner and Portfolio Management Analysis for NIFTY 50 Equities  
(CSIT881 Programming and Data Structures)

## 2. Group Details

- Arnav Agarwal  
- Sahil Desai  
- Mahek Shah  

[INSERT STUDENT IDS / TUTORIAL GROUP IF REQUIRED]

## 3. Introduction

This project is a beginner-level Python application that:

- uses the supplied NIFTY 50 constituent list as the stock universe
- downloads historical daily prices
- computes transparent indicators and a weighted opportunity score
- analyses a user-entered paper portfolio

The work is academic analysis, not a brokerage product.

Insert: one-paragraph problem motivation (why beginners need an explainable scanner rather than a black-box model).

## 4. Problem Statement

Investors and students often see ranked “tips” without seeing the data, formulas or missing-value rules. The problem addressed here is:

How can a NIFTY 50 universe be loaded, measured and ranked with **visible rules**, and how can a simple portfolio be described in terms of value, allocation and historical risk **without** issuing buy/sell advice?

## 5. Objectives

1. Load and validate `ind_nifty50list.csv` (50 constituents).  
2. Obtain historical OHLCV data via Yahoo Finance NSE tickers (`SYMBOL.NS`).  
3. Clean prices conservatively (no invented Close values).  
4. Compute 3M/6M/12M returns and annualised volatility.  
5. Attach trailing P/E where available.  
6. Produce 0–100 component scores and a weighted final score.  
7. Accept a typed portfolio and compute P/L, weights and diversification flags.  
8. Draw academic charts and write rule-based observations.  
9. Show lists, dictionaries, DataFrames, sorting and testing as required by CSIT881.

## 6. Literature / Background Review

Do not invent citations. Add only sources you actually used, for example:

- NSE / NIFTY 50 index methodology (index membership can change)
- Yahoo Finance as a data vendor (acknowledge delays and gaps)
- Textbook definitions of simple return and historical volatility
- Any CSIT881 lecture notes you cite in the official bibliography style

[INSERT REAL REFERENCES YOUR TEAM LOOKED UP]

## 7. Methodology

Copy the scoring paragraph from `Outline.md` section 25, then expand:

**Universe:** columns Company Name, Industry, Symbol, Series, ISIN Code from the uploaded CSV. Original NSE `Symbol` is kept; `YahooTicker` is derived.

**Returns:** `(Close_t / Close_(t-1)) - 1`. Horizon returns use about 63, 126 and 252 trading days.

**Volatility:** `std(daily returns) × √252`.

**Valuation:** trailing P/E; lower P/E → higher valuation score via rank of 1/P/E. Invalid P/E stays missing. Missing-P/E rule: renormalise momentum (35%) and volatility (25%) weights. Limitation: P/E is not comparable across every industry.

**Final score:** 40% / 35% / 25% when all parts exist.

**Portfolio:** current project price = last cleaned Close. Historical portfolio volatility uses **constant current-value weights** on overlapping dates.

**Language:** no BUY/SELL/best-stock claims.

## 8. Project Plan

Map the 20 outline levels to weeks / team roles.

[INSERT YOUR ACTUAL TIMELINE AND WHO IMPLEMENTED WHICH MODULE]

## 9. Implementation

Describe modules in `src/` (`data_loader`, `data_fetcher`, `data_cleaner`, `indicators`, `scoring`, `portfolio`, `insights`, `visualisations`, `main`). Mention `config.py` as the single place for weights and concentration thresholds.

Insert screenshots of the CLI menu and a code excerpt of the final-score formula (from `scoring.py`).

## 10. Results and Analysis

Replace placeholders after you run `python src/main.py` option 5, then option 1 and a sample portfolio.

- Constituents loaded: [INSERT ACTUAL NUMBER OF SUCCESSFULLY VALIDATED CONSTITUENTS]  
- Successful price downloads: [INSERT ACTUAL NUMBER OF SUCCESSFULLY DOWNLOADED STOCK DATASETS]  
- Failed tickers: [INSERT FAILED SYMBOLS OR “none”]  
- Usable P/E count: [INSERT FROM valuation_data.csv]  
- Data window: [INSERT FIRST DATE] to [INSERT LAST DATE]  
- Highest-scoring under the methodology: [INSERT FINAL SCORE TABLE — top 10 from opportunity_scores.csv]  
- Sample portfolio: [INSERT PORTFOLIO TEST RESULTS from portfolio_results.csv]  
- Charts to paste: `charts/opportunity_score_ranking.png`, `portfolio_allocation.png`, `portfolio_industry_allocation.png`, `portfolio_performance.png`, `risk_vs_return.png`

Discuss what the scores **do and do not** mean. Do not call the top name the best investment.

## 11. Challenges

Likely real issues (confirm against your run):

- Yahoo Finance rate limits or empty history  
- Symbols that need the `.NS` suffix (`M&M`, `BAJAJ-AUTO`)  
- Missing trailing P/E  
- Aligning dates for portfolio volatility  

[INSERT WHAT ACTUALLY FAILED OR WAS SLOW]

## 12. Conclusion

Restate that the scanner is an explainable classroom methodology on a fixed NIFTY 50 list.

## 13. Future Work

Possible extensions (only if you did not implement them): sector-relative P/E, more lookbacks, Excel export, a simple GUI. Do not promise live trading.

## 14. References

[INSERT ONLY SOURCES YOU USED]

## 15. Appendix suggestions

- Full `opportunity_scores.csv`  
- `data_quality_report.csv`  
- Unit test output  
- `config.py` weights  
- Cleaned sample price file header  
