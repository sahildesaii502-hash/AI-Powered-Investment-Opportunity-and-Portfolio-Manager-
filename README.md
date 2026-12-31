# CSIT881 NIFTY 50 Investment Opportunity Scanner

Academic Python project for **CSIT881 Programming and Data Structures**.

**Team:** Arnav Agarwal, Sahil Desai, Mahek Shah

This tool studies **NIFTY 50** equities from the supplied constituent file `ind_nifty50list.csv`. It is a data-analysis prototype for a university assessment. It is **not** a trading platform, **not** personalised financial advice, and it does **not** place buy or sell orders.

## Purpose

1. Load and validate the NIFTY 50 membership list.
2. Download historical daily prices (Yahoo Finance, NSE tickers with a `.NS` suffix).
3. Clean the price files without inventing missing prices.
4. Calculate historical returns and volatility.
5. Collect trailing P/E where Yahoo Finance provides it.
6. Build a transparent 0–100 opportunity score.
7. Analyse a user-typed portfolio (quantity and purchase price).
8. Produce tables, charts and rule-based observations.

The constituent CSV is a **reference list** (company, industry, NSE symbol, series, ISIN). It does **not** contain prices, returns or P/E ratios.

## Scope

- Universe: the 50 rows in `data/raw/ind_nifty50list.csv`.
- Index membership can change over time; this project uses the list supplied for the assignment.
- Prices are **historical**, not real-time.

## Opportunity score methodology

Component scores are mapped to 0–100 with cross-sectional percentile ranks so one extreme value cannot dominate.

**Final Score** (when P/E is available):

`0.40 × Valuation + 0.35 × Momentum + 0.25 × Volatility/Risk`

- **Valuation:** lower valid trailing P/E → higher score (rank of 1/P/E). Missing, zero or negative P/E is **not** replaced with a made-up number. In that case the 40% valuation weight is dropped and momentum/volatility weights are renormalised so they still sum to 1. P/E is not fully comparable across industries; treat it as a limitation.
- **Momentum:** `0.30 × 3M return + 0.30 × 6M return + 0.40 × 12M return`, then ranked 0–100.
- **Volatility/Risk:** lower annualised historical volatility → higher score.  
  Daily return = `(Close_t / Close_(t-1)) - 1`.  
  Annualised volatility = `std(daily returns) × sqrt(252)`.

Historical volatility and returns are not forecasts. The highest-scoring row is **highest-scoring under this methodology**, not a “best stock”.

## Setup

```bash
cd CSIT881_NIFTY50_Project
python -m pip install -r requirements.txt
```

Run the application from the project folder:

```bash
python src/main.py
```

Run tests:

```bash
python -m unittest discover -s tests -v
```

First use: menu option **5** downloads about two years of daily data for all 50 tickers (internet required). Option **1** will also start a download if scores are missing. Existing raw price files are reused so repeated runs do not overwrite good downloads.

## Project layout

See `Outline.md` for the full plan. Important paths:

- `data/raw/ind_nifty50list.csv` — uploaded NIFTY 50 list
- `data/raw/price_data/` — untouched Yahoo Finance downloads
- `data/processed/` — master list, metrics, scores, cleaned prices
- `data/reports/data_quality_report.csv` — validation and download notes
- `charts/` — matplotlib figures
- `src/` — Python modules
- `tests/` — unit tests with small, checkable examples

## Data-quality notes

Missing downloads, missing P/E and insufficient history are written to CSV status columns. They are not filled with fake numbers. Re-run option 5 after a network failure to retry failed tickers (set `SKIP_EXISTING_PRICE_FILES` in `src/config.py` if you need a forced re-download).

Processed results can be rebuilt from raw files plus the constituent CSV.

## Programming and Data Structures Demonstrated

| Concept | Where it is used in this project |
| --- | --- |
| **Lists** | Required CSV column names in `config.py`; lists of holdings and insight notes. |
| **Dictionaries** | Download result records; portfolio summary; validation report in `data_loader.py`. |
| **Tuples** | Allowed risk-preference and goal values in `config.py`. |
| **DataFrames** | Constituent table, prices, metrics, scores and portfolio tables (pandas). |
| **Loops** | Downloading each ticker; building metrics row by row; the main menu loop. |
| **Conditionals** | Validation, missing P/E handling, menu choices, input checks. |
| **Functions** | Each module is split into small named functions rather than one script. |
| **File handling** | Reading the CSV universe; writing raw/processed CSVs and chart PNG files. |
| **Sorting** | Dates sorted ascending when cleaning; scores sorted by Final Score for display. |
| **Searching/filtering** | Symbol lookup in the master list; dropping invalid prices; filtering scored rows. |

### Simple Big-O notes (what the program actually does)

- Walking through the NIFTY 50 list once is **O(n)** with n ≈ 50.
- Dictionary/index lookup of a symbol in the master table is **average O(1)**.
- Sorting 50 scores is **O(n log n)**.
- Aligning daily returns for a portfolio is **O(h × d)** for h holdings and d overlapping dates.
- Filtering a pandas DataFrame depends on the number of rows being scanned.

These sizes are small; the point is to name the operations clearly, not to micro-optimise.

## Limitations

- Yahoo Finance can fail or lag; failed tickers are recorded, not silently invented.
- Trailing P/E is incomplete and not sector-neutral.
- Constant current-value weights are an assumption for historical portfolio volatility.
- NIFTY 50 membership is taken from the assignment file only.

## Language to avoid

The program does not print BUY, SELL, guaranteed winner, or best stock. Use analytical wording from `Outline.md`.
