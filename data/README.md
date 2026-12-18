# Data

The data comes from LSEG Workspace under Aalto University's licence and cannot be
redistributed, so it is not in this repository.

With your own LSEG Workspace access, run `notebooks/FiRMa1_1_data_download.ipynb` inside
CodeBook and put the files here:

| File | Contents |
|---|---|
| `sx5e_2026_options.feather` (or `.csv`) | Daily Eurex settlement, bid, ask and volume for calls and puts, front and next month |
| `sx5e_2026_underlying_rate.feather` (or `.csv`) | Daily Euro Stoxx 50 close and 3-month Euribor |
| `sx5e_2026_log.csv` | Option codes requested and days returned (not needed for the analysis) |

Without these files the analysis notebook uses simulated data.
