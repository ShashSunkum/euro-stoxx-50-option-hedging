# Hedging Euro Stoxx 50 Call Options

**[Read the paper (PDF, 11 pages)](paper/hedging-euro-stoxx-50-options.pdf)**

Silas Link, Shashwath Sunkum and Minh To, Aalto University.
Written for TU-E2211 Financial Risk Management I, Fall 2026.

In theory a call option can be replicated perfectly. In practice you rebalance at discrete
times, volatility moves, and trading costs money. We measure how far three standard hedges
are from perfect on real Eurex settlement prices: **delta**, **delta-vega** and
**delta-gamma**, rehedged every 1, 2 and 5 trading days over 15 monthly expiries
(July 2025 to October 2026).

## Main results

Mean squared daily hedging error for the at-the-money call, in index points squared,
averaged over the 13 expiries where all three strategies can be compared:

| Strategy | Every day | Every 2 days | Every 5 days |
|---|---:|---:|---:|
| Delta | 44.5 | 64.3 | 89.2 |
| Delta-vega | 15.2 | 21.5 | 29.1 |
| Delta-gamma | **9.5** | **9.6** | **11.3** |

- **Hedging with a second option helps a lot.** With daily rehedging, the error is 66 %
  lower with delta-vega and 79 % lower with delta-gamma than with delta alone.
- **Delta-gamma is almost insensitive to rehedging frequency.** The other two get clearly
  worse when rehedged less often.
- **Costs change the picture.** At 1 % of traded value, delta-gamma does better rehedged
  every 5 days than daily (error including costs 38 against 74), and delta-vega gains
  little from daily rehedging (36 against 45).
- **The hedged long call loses money on average**, because implied volatility was above
  the volatility later realized.

![Hedging error by strategy and rehedging frequency](assets/fig_2_3_E_by_strategy_freq.png)

### Where the error comes from

Each daily error is split into delta, gamma, theta and vega parts. Delta-vega hedging
removes only part of the vega risk, because next-month implied volatility moves less than
front-month volatility. Delta-gamma hedging removes the gamma error instead, and with it
most of the theta error.

![Hedging error split by Greek](assets/fig_decomp.png)

### Transaction costs

![Hedging error against transaction costs](assets/fig_2_4_cost_tradeoff.png)

The paper also covers a call butterfly, a self-financing replicating portfolio, and the
same experiments on simulated markets where theory gives clear predictions.

## Limits

13 expiries is a small sample, there is one underlying, and daily settlement prices do not
always reflect a trade. Option settlement prices and the index close are also not taken at
the same moment, which adds noise to the measured errors.

## Repository

| Path | Contents |
|---|---|
| `paper/` | The paper as PDF, with its LaTeX source, tables and figures |
| `notebooks/FiRMa1_2_hedging_analysis.ipynb` | Pricing, implied volatilities, hedging, simulations and checks, with saved results |
| `notebooks/FiRMa1_1_data_download.ipynb` | Data download, runs only inside LSEG Workspace |
| `data/` | Empty: the data is licensed (see [data/README.md](data/README.md)) |

## Running the analysis

```
pip install -r requirements.txt
jupyter notebook notebooks/FiRMa1_2_hedging_analysis.ipynb
```

Without the licensed data the notebook runs on **simulated data** and labels every figure
as synthetic, so its numbers will differ from the paper. The saved outputs in the notebook
are from the real data.

## Use of AI tools

We used AI assistants (Claude and ChatGPT) to help write and debug code, check results and
review the report. The paper has the full statement.
