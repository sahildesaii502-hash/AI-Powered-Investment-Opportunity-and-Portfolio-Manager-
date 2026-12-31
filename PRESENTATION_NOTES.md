# PRESENTATION_NOTES.md

Short academic slide plan. Do not invent download counts or scores. Fill numbers from a real run.

## Slide 1 — Title and team

- CSIT881: NIFTY 50 opportunity scanner and portfolio analysis  
- Arnav Agarwal, Sahil Desai, Mahek Shah  
- Academic prototype, not financial advice  
- **Visual:** title slide with NIFTY 50 wording  
- **Likely question:** Is this a trading bot?  
- **Answer:** No. It only analyses historical data and a typed paper portfolio.

## Slide 2 — Problem

- Ranked stock lists are often opaque  
- Students need visible formulas and missing-data rules  
- Portfolio questions: value, concentration, historical risk  
- **Visual:** simple “black box vs transparent rules” diagram  
- **Question:** Why not machine learning?  
- **Answer:** The brief asks for an explainable, beginner Python project.

## Slide 3 — Objectives

- Load the supplied 50-stock CSV  
- Download and clean historical prices  
- Score valuation, momentum and volatility  
- Analyse a user portfolio and draw charts  
- **Visual:** numbered objective list  
- **Question:** Where do prices come from?  
- **Answer:** Yahoo Finance daily history for `SYMBOL.NS`, not the CSV itself.

## Slide 4 — Data and NIFTY 50 scope

- File: `ind_nifty50list.csv` (name, industry, symbol, series, ISIN)  
- 50 rows; membership can change in the real index  
- Yahoo ticker is separate from the NSE symbol  
- **Visual:** snippet of the CSV header and two example rows  
- **Question:** Does the CSV include P/E?  
- **Answer:** No. P/E is requested later and may be missing.

## Slide 5 — Methodology

- Daily return and √252 volatility  
- Lookbacks ~3/6/12 months  
- Percentile scores 0–100  
- **Visual:** pipeline diagram from Outline.md section 24  
- **Question:** Do you use future data?  
- **Answer:** Each metric uses only history up to the last available close.

## Slide 6 — Opportunity scoring

- 40% valuation, 35% momentum, 25% volatility  
- Lower P/E → higher valuation score; missing P/E is renormalised  
- Momentum mix 30/30/40 on 3M/6M/12M  
- **Visual:** formula card  
- **Question:** Is the top score the best buy?  
- **Answer:** It is only highest-scoring under this methodology.

## Slide 7 — Portfolio analysis

- Inputs: symbol, quantity, purchase price  
- Outputs: value, P/L, return %, industry weights  
- Flags from `config.py` thresholds  
- **Visual:** table from a demo portfolio  
- **Question:** Is this connected to a broker?  
- **Answer:** No. Latest cleaned Close is the project price.

## Slide 8 — Results / charts

- Insert real charts from `charts/` after a run  
- [INSERT TOP-10 SCORE CHART]  
- [INSERT ALLOCATION / INDUSTRY CHARTS]  
- **Question:** What dates does this cover?  
- **Answer:** [INSERT FIRST AND LAST PRICE DATES FROM A DOWNLOAD]

## Slide 9 — Limitations and challenges

- Vendor gaps; missing P/E; industry-incomparable valuation  
- Constant-weight portfolio path is an assumption  
- Not real-time  
- **Visual:** data-quality screenshot  
- **Question:** What if a download fails?  
- **Answer:** That ticker is marked failed; other stocks still run.

## Slide 10 — Conclusion and future scope

- Explainable classroom pipeline on NIFTY 50  
- Future: sector-relative valuation, more tests, presentation polish  
- No live trading in scope  
- **Visual:** one-sentence methodology from Outline section 25  
- **Question:** Can this pick winners?  
- **Answer:** It ranks historical analytical scores only.

## Slide 11 — Programming / data-structure concepts

- Lists, dicts, tuples, DataFrames  
- Loops, functions, files, sort, search  
- Tests in `tests/`  
- **Visual:** table copied from README  
- **Question:** What is the complexity of ranking?  
- **Answer:** Sorting n scores is O(n log n); n is 50 here.

## Slide 12 — Q&A

- Demo command: `python src/main.py`  
- Tests: `python -m unittest discover -s tests -v`  
- Leave time for examiner questions  
- **Visual:** thank-you plus Git/folder path if required  
- **Question:** Where is the code?  
- **Answer:** `CSIT881_NIFTY50_Project/src` with settings in `config.py`.
