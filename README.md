# Hedging Euro Stoxx 50 call options

TU-E2211 Financial Risk Management I, Fall 2026: hedging assignment with real data.
Silas Link, Shashwath Sunkum, Minh To. Aalto University.

We hedge Euro Stoxx 50 call options (Eurex OESX) with delta, delta-vega and delta-gamma
hedging, rehedging every 1, 2 and 5 trading days, over 15 monthly expiries (July 2025 to
October 2026), with transaction costs, a call butterfly and a self-financing replicating
portfolio.

## Contents

| File | What it is |
|---|---|
| `FiRMa1_hedging_report_Link_Sunkum_To.pdf` | The report. |
| `FiRMa1_1_data_download.ipynb` | Part 1: downloads the data from LSEG Workspace. Runs only inside LSEG Workspace CodeBook (data licence). Saved outputs are from the run that produced `data/`. |
| `FiRMa1_2_hedging_analysis.ipynb` | Part 2: everything else (pricing, implied volatilities, hedging, simulations, checks). Produces every table and figure in the report. Saved outputs are from a full run on `data/`. |
| `data/sx5e_2026_options.*` | Daily option prices: Eurex settlement, bid, ask, volume (calls and puts, front and next month). |
| `data/sx5e_2026_underlying_rate.*` | Daily Euro Stoxx 50 close and 3-month Euribor. |
| `data/sx5e_2026_log.csv` | Every option code requested and how many days LSEG returned. |

Each data file is given as `.feather` and as `.csv` (same content).

## Running the analysis

1. Python 3 with `numpy`, `pandas`, `scipy`, `matplotlib` and Jupyter. `pyarrow` is optional
   (for the `.feather` files; without it the `.csv` files are used).
   Tested with Python 3.12, numpy 1.26, pandas 2.2, scipy 1.14, matplotlib 3.9.
2. Keep `data/` next to `FiRMa1_2_hedging_analysis.ipynb` and run all cells (under a minute).
3. Tables go to `tables/real/` and figures to `figures/real/`. Cells starting with
   `# check:` are tests; the last cell prints `ALL CHECKS PASSED`.

If `data/` is missing, the notebook runs on simulated stand-in data instead, and every
figure is labelled as synthetic.

The data is from LSEG Workspace under Aalto University's licence and is included only for
grading. Please do not redistribute it.
