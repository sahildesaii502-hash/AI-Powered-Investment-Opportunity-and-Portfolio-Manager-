# CSIT881 Project — Cursor Build Outline
## AI Investment Opportunity Scanner + Portfolio Management Analysis

> **Purpose:** This file is the master instruction plan for Cursor.  
> **How to use:** Give Cursor **one level prompt at a time**, in order. Do not ask Cursor to build the entire project in one prompt. After each level, run the stated checks before moving to the next level.

---

# 0. PROJECT CONTEXT — READ FIRST

We are building a beginner-friendly Python project for a CSIT881 Programming and Data Structures assessment.

## Team
- Arnav Agarwal
- Sahil Desai
- Mahek Shah

## Final scope
The project is narrowed to **NIFTY 50 equities**.

The uploaded file:

`ind_nifty50list.csv`

contains the current NIFTY 50 constituent information with these columns:

- Company Name
- Industry
- Symbol
- Series
- ISIN Code

It contains **50 rows**.

Important:
- This CSV is the constituent/reference list.
- It is NOT historical price data.
- Do not pretend that this file contains prices, returns, P/E, volatility, etc.
- Use the symbols from this file to obtain historical market data.
- Use the exact symbols from the CSV rather than manually typing a different list.
- Some Yahoo Finance symbols may need a `.NS` suffix for NSE-listed stocks.
- The project must preserve the original NSE symbol in the project data while separately creating the Yahoo Finance ticker when required.

## Project objective

Build an analytical Python application that:

1. Loads the NIFTY 50 constituent list.
2. Downloads/loads historical price data.
3. Cleans and validates the data.
4. Calculates investment-analysis indicators.
5. Calculates a transparent weighted opportunity score.
6. Ranks the NIFTY 50 stocks according to that methodology.
7. Allows a user to enter a portfolio.
8. Calculates portfolio value, returns, allocation, concentration/diversification and historical risk.
9. Produces simple charts and tables.
10. Generates explainable analytical insights.
11. Demonstrates Python programming and data-structure concepts taught in CSIT881.

## Current methodology

Use an interpretable rule-based scoring system.

### Opportunity score

Final Score:

`Final Score = 40% Valuation Score + 35% Momentum Score + 25% Volatility/Risk Score`

All component scores must be converted to a common 0–100 scale before combining them.

### Components

**Valuation**
- Use P/E where reliable and available.
- Lower P/E should generally receive a higher valuation score.
- Handle missing/invalid P/E safely.
- Do not claim that low P/E automatically means a stock is fundamentally better.
- Document sector-comparison limitations.

**Momentum**
- Use historical price returns, for example:
  - 3-month return
  - 6-month return
  - 12-month return
- Convert the momentum measure to a 0–100 score using a transparent ranking/normalisation method.

**Volatility/Risk**
- Calculate historical volatility from daily returns.
- Lower historical volatility receives a higher risk score.
- Clearly explain that historical volatility is not a guarantee of future risk.

### Important terminology

Do NOT output:
- "BUY"
- "SELL"
- "guaranteed winner"
- "best stock"
- personalised financial advice

Instead use neutral analytical language such as:
- "highest-scoring under this methodology"
- "lower historical volatility"
- "stronger historical momentum"
- "relative valuation score"
- "analytical result"

The score is a project methodology, not a prediction or investment guarantee.

---

# 1. TARGET PROJECT STRUCTURE

Cursor should create and maintain this structure:

```text
CSIT881_NIFTY50_Project/
│
├── data/
│   ├── raw/
│   │   ├── ind_nifty50list.csv
│   │   └── price_data/
│   │
│   ├── processed/
│   │   ├── nifty50_master.csv
│   │   ├── stock_metrics.csv
│   │   ├── opportunity_scores.csv
│   │   └── portfolio_results.csv
│   │
│   └── reports/
│       └── data_quality_report.csv
│
├── src/
│   ├── config.py
│   ├── data_loader.py
│   ├── data_fetcher.py
│   ├── data_cleaner.py
│   ├── indicators.py
│   ├── scoring.py
│   ├── portfolio.py
│   ├── insights.py
│   ├── visualisations.py
│   ├── utils.py
│   └── main.py
│
├── charts/
│
├── tests/
│   ├── test_data_cleaner.py
│   ├── test_indicators.py
│   ├── test_scoring.py
│   └── test_portfolio.py
│
├── README.md
├── requirements.txt
├── Outline.md
└── .gitignore
```

Do not create unnecessary frameworks or complex architecture.

---

# 2. TECHNOLOGY RULES

Use simple Python tools:

- Python 3
- pandas
- numpy
- yfinance
- matplotlib

Optional:
- seaborn only if genuinely useful, but matplotlib is preferred.
- openpyxl only if an Excel export is actually needed.

Do NOT introduce:
- TensorFlow
- PyTorch
- complicated machine-learning pipelines
- databases unless genuinely necessary
- Flask/Django unless specifically requested later
- broker APIs
- automated trading
- live trading
- complicated optimisation algorithms

The current project is a **data-analysis prototype**, not a trading platform.

---

# 3. LEVEL 1 — ENVIRONMENT AND PROJECT SCAFFOLD

## Cursor prompt

```text
Read Outline.md completely before changing anything.

We are building the CSIT881 NIFTY 50 Investment Opportunity Scanner project described in this file.

For Level 1 only:

1. Inspect the existing project directory.
2. Do not delete any user files.
3. Create the required folder structure from Section 1.
4. Create empty Python modules with clear placeholder comments.
5. Create requirements.txt containing the required Python packages.
6. Create a .gitignore suitable for Python.
7. Create a basic README.md explaining:
   - project name
   - purpose
   - NIFTY 50 scope
   - current rule-based methodology
   - that the project is for academic analysis
8. Do not implement calculations yet.
9. Do not download market data yet.
10. Do not invent additional requirements.

After completing the work, show:
- files created
- files changed
- exact commands needed to install requirements
- exact command to run the project
- any issue found

Stop after Level 1.
```

## Level 1 checkpoint

Verify that the folders/files exist.

Run:

```bash
pip install -r requirements.txt
```

Then move to Level 2 only if installation succeeds.

---

# 4. LEVEL 2 — LOAD AND VALIDATE THE NIFTY 50 CSV

## Cursor prompt

```text
Read Outline.md and inspect the uploaded/available ind_nifty50list.csv before writing code.

For Level 2 only:

1. Implement data_loader.py.
2. Load the NIFTY 50 CSV using pandas.
3. Validate that these columns exist:
   - Company Name
   - Industry
   - Symbol
   - Series
   - ISIN Code
4. Validate that there are 50 constituent rows.
5. Check for:
   - missing symbols
   - duplicate symbols
   - duplicate ISIN codes
   - blank company names
   - blank industries
6. Preserve the original NSE Symbol.
7. Create a separate Yahoo Finance ticker column by adding '.NS' to the NSE symbol where appropriate.
8. Do not manually replace the constituent list with a hardcoded list.
9. Save a clean master file as:
   data/processed/nifty50_master.csv
10. Produce a simple data-quality report.
11. Print a clear summary when the module is run.

Keep the code beginner-friendly:
- functions
- lists
- dictionaries
- loops
- conditionals
- pandas DataFrames

Do not fetch historical prices yet.

After implementation:
- run the code
- show the validation result
- report exactly how many constituents were loaded
- report any data-quality issues

Stop after Level 2.
```

## Level 2 expected result

The program should confirm that the supplied CSV contains 50 constituents and clearly report any validation issue instead of silently continuing.

---

# 5. LEVEL 3 — TEST HISTORICAL PRICE DOWNLOAD WITH ONE STOCK

## Cursor prompt

```text
Read Outline.md.

For Level 3 only, implement and test historical price downloading.

1. Use yfinance.
2. Do NOT download all 50 stocks yet.
3. Use RELIANCE.NS as the first test ticker if it exists in the NIFTY 50 master file.
4. Download approximately 1 year of daily historical data.
5. Store the test data under:
   data/raw/price_data/
6. Save it as a CSV.
7. Validate that:
   - dates exist
   - Close prices exist
   - rows are greater than zero
   - there are no obviously invalid negative prices
8. Handle download errors clearly.
9. Do not crash with an unexplained traceback if Yahoo Finance fails.
10. Print:
    - ticker
    - start date
    - end date
    - number of rows
    - missing-value summary

Keep the implementation simple.

Stop after the one-stock test and report the result.
```

## Level 3 checkpoint

The one-stock CSV must open correctly.

Do not proceed to all 50 if the one-stock test fails.

---

# 6. LEVEL 4 — DOWNLOAD HISTORICAL DATA FOR ALL 50

## Cursor prompt

```text
Read Outline.md.

The single-stock download has been tested.

For Level 4:

1. Read the Yahoo Finance tickers from nifty50_master.csv.
2. Download historical daily price data for all 50 NIFTY 50 constituents.
3. Use approximately 2 years of daily data so the project can calculate 3-month, 6-month and 12-month indicators with enough observations.
4. Save each stock separately under:
   data/raw/price_data/
5. Use a safe filename based on the NSE symbol.
6. Do not silently overwrite good files unless explicitly intended.
7. Implement error handling so one failed ticker does not stop the entire process.
8. Record successful and failed downloads.
9. Create:
   data/reports/data_quality_report.csv
10. The report should include at least:
    - NSE symbol
    - Yahoo ticker
    - download status
    - row count
    - first date
    - last date
    - missing Close count
    - error message if applicable
11. Add a retry mechanism only if simple and reliable.
12. Add a small delay between requests if appropriate.
13. Do not use live trading APIs.
14. Do not claim the data is real-time.

At the end, print a clear summary:
- 50 requested
- successful count
- failed count
- failed symbols

Stop after Level 4.
```

---

# 7. LEVEL 5 — DATA CLEANING

## Cursor prompt

```text
Read Outline.md.

For Level 5:

Implement data_cleaner.py.

For each stock:

1. Load the raw historical CSV.
2. Convert the Date column to datetime.
3. Sort dates ascending.
4. Remove duplicate dates.
5. Check missing OHLCV values.
6. Handle missing values conservatively.
7. Do not invent prices.
8. Remove rows that cannot be used for the required calculations.
9. Validate that Close prices are positive.
10. Calculate daily percentage returns where appropriate.
11. Save cleaned data to:
    data/processed/
12. Keep raw data untouched.

Create reusable functions instead of one very long function.

Document every important cleaning decision in comments and README.

Stop after Level 5.
```

---

# 8. LEVEL 6 — CALCULATE STOCK INDICATORS

## Cursor prompt

```text
Read Outline.md.

For Level 6, implement indicators.py.

For every stock with sufficient valid data, calculate:

1. Latest closing price.
2. 3-month historical return.
3. 6-month historical return.
4. 12-month historical return.
5. Daily return series.
6. Annualised historical volatility.

Use transparent formulas.

For example:

Daily return:

return_t = (Close_t / Close_(t-1)) - 1

Annualised volatility:

daily_return_standard_deviation * sqrt(252)

Use approximately 252 trading days for annualisation.

Do not use future data to calculate a historical metric.

Create:

data/processed/stock_metrics.csv

Include:
- Symbol
- Company Name
- Industry
- Latest Price
- Return 3M
- Return 6M
- Return 12M
- Annualised Volatility
- Observation Count

Handle insufficient data with NaN and a clear status rather than inventing values.

Print a sample of the resulting table.

Stop after Level 6.
```

---

# 9. LEVEL 7 — COLLECT VALUATION DATA

## Cursor prompt

```text
Read Outline.md.

For Level 7:

Implement a simple valuation-data collection process.

Use yfinance fundamental information where available to obtain P/E information.

Requirements:

1. Use the NIFTY 50 master list.
2. Retrieve P/E-related information where reliably available.
3. Store:
   - Symbol
   - Company Name
   - P/E
   - valuation data status
4. Handle missing, zero, negative or unavailable P/E safely.
5. Do not replace missing P/E with a made-up number.
6. Do not silently use a different valuation metric.
7. Cache/save the collected valuation data so repeated runs do not unnecessarily request the same information.
8. Clearly identify missing values.

Important limitation:
P/E is not perfectly comparable across every industry. The final report must discuss this limitation.

Stop after Level 7.
```

---

# 10. LEVEL 8 — BUILD THE 0–100 SCORING SYSTEM

## Cursor prompt

```text
Read Outline.md.

For Level 8, implement scoring.py.

Build an explainable 0–100 scoring system.

## Valuation Score

Use P/E where valid.

Lower P/E should receive a relatively higher valuation score.

Do not let one extreme value completely distort the result.

If necessary, use percentile/rank-based normalisation rather than a fragile formula.

Missing P/E:
- do not invent a value
- mark the valuation component unavailable
- use a clearly documented fallback/weight adjustment OR exclude the stock from the final composite score
- choose one approach and document it consistently

## Momentum Score

Create a momentum measure from:
- 3M return
- 6M return
- 12M return

Use a transparent weighting, for example:

Momentum Measure =
30% 3M return +
30% 6M return +
40% 12M return

Convert the result to 0–100 using cross-sectional percentile/rank normalisation.

## Volatility/Risk Score

Lower annualised volatility should produce a higher score.

Convert volatility to a 0–100 score using a transparent rank/percentile method.

## Final Score

Final Score =
0.40 * Valuation Score +
0.35 * Momentum Score +
0.25 * Volatility Score

Where a component is unavailable, use the documented missing-data treatment consistently.

Create:

data/processed/opportunity_scores.csv

Include:
- Symbol
- Company Name
- Industry
- P/E
- Valuation Score
- 3M Return
- 6M Return
- 12M Return
- Momentum Score
- Annualised Volatility
- Volatility Score
- Final Score
- Data Quality/Eligibility Status

Sort by Final Score descending for presentation only.

Do not call the top row "best stock".

Use wording such as "highest-scoring under the project methodology".

Add comments explaining every calculation.

Stop after Level 8.
```

---

# 11. LEVEL 9 — PORTFOLIO INPUT AND PORTFOLIO CALCULATIONS

## Cursor prompt

```text
Read Outline.md.

For Level 9, implement portfolio.py.

Create a simple user-input portfolio system.

The user should be able to enter:
- Symbol
- Quantity
- Purchase Price

Do not connect to a brokerage account.

Use the latest available historical price in our downloaded dataset as the current/project price.

Calculate:

1. Purchase Value
   Quantity * Purchase Price

2. Current Value
   Quantity * Current Price

3. Profit/Loss
   Current Value - Purchase Value

4. Return %
   ((Current Value / Purchase Value) - 1) * 100

5. Portfolio total value

6. Portfolio total invested value

7. Portfolio total profit/loss

8. Portfolio total return %

9. Each stock's portfolio allocation %

10. Sector/industry allocation %

11. Largest holding %

12. Number of holdings

13. Historical portfolio volatility where sufficient historical data exists.

For portfolio historical returns:
- align stock dates
- calculate portfolio weights using the chosen methodology
- clearly document assumptions

Validate user input:
- symbol must exist in NIFTY 50 master list
- quantity must be positive
- purchase price must be positive
- duplicate holdings should be handled sensibly

Save results to:

data/processed/portfolio_results.csv

Do not produce financial advice.

Stop after Level 9.
```

---

# 12. LEVEL 10 — DIVERSIFICATION AND RISK ANALYSIS

## Cursor prompt

```text
Read Outline.md.

For Level 10:

Extend portfolio analysis.

Calculate and display:

1. Stock-level allocation.
2. Industry/sector allocation.
3. Largest holding.
4. Top 3 holding concentration.
5. Number of industries represented.
6. Historical portfolio volatility.
7. Optional maximum drawdown if it can be implemented simply and correctly.

Create simple explanatory flags, for example:

- High concentration if one holding exceeds a documented threshold.
- High industry concentration if one industry exceeds a documented threshold.
- Low diversification if the number of represented industries is small.

These are analytical flags, not investment recommendations.

Every threshold must be stored in config.py rather than hardcoded in multiple files.

Stop after Level 10.
```

---

# 13. LEVEL 11 — PERSONALISATION WITHOUT FINANCIAL ADVICE

## Cursor prompt

```text
Read Outline.md.

For Level 11, implement insights.py.

Allow the user to provide simple analysis preferences:

- investment amount
- risk preference: Conservative / Moderate / Growth-oriented
- investment goal: Long-term / Balanced / Growth-oriented

Use these inputs only to generate educational analytical observations.

Do NOT tell the user what they should buy or sell.

Examples of acceptable output:

- "The portfolio has a relatively high allocation to one industry."
- "The portfolio contains stocks with different historical volatility levels."
- "Under the project's scoring methodology, Stock X has a higher momentum score."
- "The available historical data shows a positive 12-month return for X."
- "The portfolio has a relatively concentrated allocation."

The output must explain WHY an observation was generated.

Do not use black-box AI.

Keep the system rule-based and transparent.

Stop after Level 11.
```

---

# 14. LEVEL 12 — VISUALISATIONS

## Cursor prompt

```text
Read Outline.md.

For Level 12, implement visualisations.py using matplotlib.

Create clean academic charts.

Required charts:

1. NIFTY 50 opportunity-score ranking
   - horizontal bar chart
   - show the highest-scoring stocks under the methodology
   - preferably top 10 for readability

2. Portfolio allocation
   - bar chart or pie chart

3. Portfolio industry allocation
   - bar chart

4. Portfolio performance
   - line chart if sufficient historical data exists

5. Optional:
   - risk vs return scatter plot

Save charts under:

charts/

Use readable titles, axis labels and legends where necessary.

Do not use misleading chart scales.

Do not use 3D charts.

Make charts suitable for inclusion in a university report/presentation.

Stop after Level 12.
```

---

# 15. LEVEL 13 — MAIN PROGRAM / USER EXPERIENCE

## Cursor prompt

```text
Read Outline.md.

For Level 13, implement main.py.

Create a simple command-line menu.

Example:

========================================
NIFTY 50 INVESTMENT ANALYSIS SYSTEM
========================================

1. View NIFTY 50 opportunity scores
2. Analyse a portfolio
3. View portfolio risk and diversification
4. Generate charts
5. Exit

Requirements:

- clear prompts
- beginner-friendly output
- validation for invalid menu choices
- functions instead of one giant main function
- no unnecessary complexity
- no broker connection
- no live trading
- no automated buy/sell orders

The program must not crash because of normal user input mistakes.

Stop after Level 13.
```

---

# 16. LEVEL 14 — DATA STRUCTURES AND ALGORITHM REQUIREMENTS

## Cursor prompt

```text
Read Outline.md.

This project is for Programming and Data Structures.

Review the entire codebase and make sure the project visibly demonstrates appropriate programming/data-structure concepts.

Identify and document where we use:

1. Lists
2. Dictionaries
3. Tuples
4. DataFrames
5. Loops
6. Conditionals
7. Functions
8. File handling
9. Sorting
10. Searching/filtering

Add a section to README.md called:

"Programming and Data Structures Demonstrated"

Explain each concept using the actual project code.

Also add a simple Big-O discussion.

Examples may include:

- Iterating through NIFTY 50 stocks: O(n)
- Dictionary lookup: average O(1)
- Sorting scores: O(n log n)
- Filtering a DataFrame: dependent on the operation/data size

Do not invent an algorithm that the program does not actually use.

Keep explanations suitable for a beginner.

Stop after Level 14.
```

---

# 17. LEVEL 15 — TESTING

## Cursor prompt

```text
Read Outline.md.

For Level 15, test the complete project.

Create simple unit tests for:

1. CSV loading
2. Symbol validation
3. Return calculation
4. Volatility calculation
5. Score calculation
6. Portfolio profit/loss
7. Portfolio return
8. Allocation percentage
9. Invalid quantity
10. Invalid purchase price
11. Unknown stock symbol

Use small manually verifiable test cases.

Run all tests.

Fix only genuine errors.

Do not change the methodology merely to make tests pass.

At the end report:

- tests passed
- tests failed
- fixes made
- remaining limitations

Stop after Level 15.
```

---

# 18. LEVEL 16 — FULL DATA QUALITY AUDIT

## Cursor prompt

```text
Read Outline.md.

Perform a final data-quality audit.

Check:

- Exactly 50 NIFTY 50 constituents in the master list.
- Duplicate symbols.
- Missing symbols.
- Failed Yahoo Finance downloads.
- Date ranges.
- Missing prices.
- Duplicate dates.
- Invalid prices.
- Missing P/E values.
- Insufficient observations.
- Missing final scores.
- Outlier values.

Create or update:

data/reports/data_quality_report.csv

Also create a concise human-readable summary in README.md.

Do not hide failed or missing data.

If a stock cannot be scored because required data is missing, explicitly mark it.

Stop after Level 16.
```

---

# 19. LEVEL 17 — CODE QUALITY AND BEGINNER READABILITY

## Cursor prompt

```text
Read Outline.md.

Review every Python file.

Improve code quality without making it unnecessarily advanced.

Requirements:

- meaningful variable names
- small functions
- comments for important calculations
- docstrings for major functions
- no duplicated logic where easy to remove
- no unused imports
- no dead code
- no hardcoded NIFTY 50 stock list
- no hidden magic numbers
- configuration values should be in config.py
- clear error messages
- consistent formatting

Do not rewrite working code just for stylistic reasons.

The final code should be understandable to a beginner who knows basic Python.

Stop after Level 17.
```

---

# 20. LEVEL 18 — FINAL REPORT SUPPORT

## Cursor prompt

```text
Read Outline.md.

Do not write the final university report yet.

Instead, generate a report-support document:

REPORT_NOTES.md

Structure it according to the CSIT881 project guidance:

1. Title
2. Group Details
3. Introduction
4. Problem Statement
5. Objectives
6. Literature/Background Review
7. Methodology
8. Project Plan
9. Implementation
10. Results and Analysis
11. Challenges
12. Conclusion
13. Future Work
14. References
15. Appendix suggestions

For every section that depends on actual project results, insert placeholders rather than inventing results.

Example:

[INSERT ACTUAL NUMBER OF SUCCESSFULLY DOWNLOADED STOCK DATASETS]

[INSERT FINAL SCORE TABLE]

[INSERT PORTFOLIO TEST RESULTS]

Explain which charts/tables should be inserted.

Do not fabricate citations.

Stop after Level 18.
```

---

# 21. LEVEL 19 — PRESENTATION SUPPORT

## Cursor prompt

```text
Read Outline.md.

Create PRESENTATION_NOTES.md.

Design a concise academic presentation structure:

Slide 1 — Title and team
Slide 2 — Problem
Slide 3 — Objectives
Slide 4 — Data and NIFTY 50 scope
Slide 5 — Methodology
Slide 6 — Opportunity scoring
Slide 7 — Portfolio analysis
Slide 8 — Results/charts
Slide 9 — Limitations and challenges
Slide 10 — Conclusion and future scope
Slide 11 — Programming/data-structure concepts
Slide 12 — Q&A

For every slide provide:
- slide title
- 3–5 concise bullet points
- suggested visual
- likely question from examiner
- short answer

Do not invent numerical results.

Use actual project outputs only where available.

Stop after Level 19.
```

---

# 22. LEVEL 20 — FINAL DEMO AND SUBMISSION AUDIT

## Cursor prompt

```text
Read Outline.md.

Perform the final project audit.

Check that:

1. The project runs from a clean environment.
2. requirements.txt is complete.
3. NIFTY 50 constituent CSV is loaded correctly.
4. Historical data exists for successfully downloaded stocks.
5. Data cleaning works.
6. Indicators work.
7. Opportunity scores work.
8. Portfolio calculations work.
9. Risk/diversification analysis works.
10. Charts generate.
11. Tests pass.
12. README is understandable.
13. REPORT_NOTES.md contains no fabricated results.
14. PRESENTATION_NOTES.md contains no fabricated results.
15. No code makes buy/sell claims.
16. No secret keys/passwords/API credentials are stored.
17. Raw data is preserved.
18. Processed data is reproducible.
19. The project clearly states its data dates.
20. Limitations are documented.

Run the complete project.

If something fails:
- identify the exact cause
- fix it
- rerun the affected test
- then rerun the full project

At the end provide:

FINAL STATUS:
- Ready / Not Ready
- Remaining issues
- Exact command for final demo
- Exact files to submit
- Exact files that should NOT be submitted if they contain unnecessary cache/temp data

Stop after the audit.
```

---

# 23. IMPORTANT RULES FOR CURSOR

Cursor must follow these rules throughout the project:

### Rule 1 — Do not build everything at once
Only implement the level requested by the current prompt.

### Rule 2 — Inspect before changing
Before modifying a file, inspect its current contents.

### Rule 3 — Preserve user data
Never delete or overwrite raw downloaded data unnecessarily.

### Rule 4 — Never invent financial data
Missing data must remain missing or be handled by an explicitly documented rule.

### Rule 5 — No hidden methodology
Every score must be explainable from visible formulas/rules.

### Rule 6 — No financial advice
The application is an academic analytical tool.

### Rule 7 — No live trading
The project does not execute trades.

### Rule 8 — No hardcoded 50-stock list
The constituent CSV is the source of the stock universe.

### Rule 9 — Reproducibility
The project should be able to regenerate processed results from the raw data.

### Rule 10 — Beginner-friendly code
Prefer clear code over clever code.

### Rule 11 — Error handling
A single missing stock/data request must not destroy the entire pipeline.

### Rule 12 — No fabricated results
Never create fake prices, returns, P/E values, rankings or portfolio results.

### Rule 13 — Date awareness
Record the actual historical data period used.

### Rule 14 — NIFTY 50 membership
The project should clearly state that the analysis uses the NIFTY 50 constituent list supplied for the project and that historical index membership can change over time.

### Rule 15 — Academic integrity
External sources and datasets must be acknowledged in the final report.

---

# 24. FINAL EXPECTED PIPELINE

The finished project should follow this pipeline:

```text
NIFTY 50 CSV
     ↓
Load & Validate
     ↓
Create Yahoo Finance Tickers
     ↓
Historical Price Data
     ↓
Data Cleaning
     ↓
Stock Indicators
     ↓
Valuation Data
     ↓
0–100 Component Scores
     ↓
Weighted Opportunity Score
     ↓
NIFTY 50 Ranking
     ↓
Portfolio Input
     ↓
Portfolio Performance
     ↓
Risk & Diversification
     ↓
Analytical Insights
     ↓
Charts
     ↓
Report + Presentation
```

---

# 25. FINAL METHODOLOGY SUMMARY

The project should be explainable in one paragraph:

> The system uses the NIFTY 50 constituent list as its stock universe and combines historical market data with available valuation information. Historical returns are used to measure momentum, while historical daily-return volatility is used as a risk indicator. Valuation, momentum and volatility are converted into comparable 0–100 scores and combined using weights of 40%, 35% and 25%, respectively, to produce an overall opportunity score. The system also analyses a user-entered portfolio by calculating value, return, allocation, concentration, industry diversification and historical risk. The results are presented through tables, charts and rule-based analytical insights.

---

# 26. WHAT THE FINAL PROJECT SHOULD DEMONSTRATE

The examiner should be able to see:

- Real-world fintech problem
- NIFTY 50 financial dataset
- Python programming
- Data structures
- Data cleaning
- Financial calculations
- Risk measurement
- Portfolio analysis
- Sorting/ranking
- Visualisation
- Error handling
- Testing
- Explainable methodology
- Reproducible analysis
- Clear limitations
- Team/project documentation

The project should remain achievable by a beginner and should prioritise correctness, explainability and presentation quality over unnecessary technical complexity.
