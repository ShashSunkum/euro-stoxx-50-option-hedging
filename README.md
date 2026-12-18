<div align="center">

# Hedging Euro Stoxx 50 Call Options

**How close can you get to a perfect hedge with real option prices?**

Silas Link · Shashwath Sunkum · Minh To<br>
<sub>Aalto University · Financial Risk Management I · Fall 2026</sub>

[![Read the paper](https://img.shields.io/badge/Read_the_paper-PDF-257de0?style=for-the-badge)](paper/hedging-euro-stoxx-50-options.pdf)
[![View the analysis](https://img.shields.io/badge/View_the_analysis-Notebook-f47230?style=for-the-badge)](notebooks/FiRMa1_2_hedging_analysis.ipynb)

![Python 3.12](https://img.shields.io/badge/Python-3.12-59636e?style=flat-square)
![Market: Eurex OESX](https://img.shields.io/badge/Market-Eurex_OESX-59636e?style=flat-square)
![Sample: Jul 2025 to Oct 2026](https://img.shields.io/badge/Sample-Jul_2025_to_Oct_2026-59636e?style=flat-square)

</div>

<br>

In theory, a call option can be replicated perfectly. In practice you can only trade at
discrete times, volatility keeps moving, and every trade costs money. We hedge real
Euro Stoxx 50 calls with three strategies, measure what is left over each day, and trace
where that error comes from.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/hedging-error-dark.svg">
  <img src="assets/hedging-error-light.svg" width="100%" alt="Mean squared daily hedging error for the at-the-money call. Rehedged daily: delta 44.5, delta-vega 15.2, delta-gamma 9.5. Every 2 days: 64.3, 21.5, 9.6. Every 5 days: 89.2, 29.1, 11.3.">
</picture>

<table align="center">
  <tr>
    <td align="center" width="25%"><h3>79%</h3>lower error with delta-gamma than with delta</td>
    <td align="center" width="25%"><h3>66%</h3>lower error with delta-vega than with delta</td>
    <td align="center" width="25%"><h3>15</h3>monthly expiries of real Eurex prices</td>
    <td align="center" width="25%"><h3>7</h3>strikes, from 10% in to 10% out of the money</td>
  </tr>
</table>

<p align="center"><sub>Error reductions are for the at-the-money call with daily rehedging, over the 13 expiries where all three strategies can be compared.</sub></p>

## Key findings

### 1. Each hedge removes a different risk

Delta-gamma comes out best because it removes the gamma error and most of the theta error.
Delta-vega halves the vega error but cannot remove it, since next-month implied volatility
moves less than front-month volatility.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/error-by-greek-dark.svg">
  <img src="assets/error-by-greek-light.svg" width="100%" alt="Root mean square size of each error source for the at-the-money call with daily rehedging, for delta, delta-vega and delta-gamma. Total error 6.7, 3.9, 3.1. Gamma 4.4, 2.9, 0.0. Theta 3.4, 2.4, 1.0. Net vega 4.0, 2.0, 2.4. Residual 4.7, 2.7, 2.4.">
</picture>

### 2. Transaction costs can reverse the advice to rehedge often

Without costs, delta-gamma barely depends on how often you rehedge. At 1% of traded value,
its error is 74 when rehedged daily but only 38 when rehedged every 5 days.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/transaction-costs-dark.svg">
  <img src="assets/transaction-costs-light.svg" width="100%" alt="Hedging error including costs, rehedged every 1, 2 and 5 days. At 1% costs: delta 97, 115, 133; delta-vega 36, 40, 45; delta-gamma 74, 45, 38.">
</picture>

### 3. Part of the error is in the data, not the hedge

In-the-money calls first looked harder to hedge than at-the-money calls, which contradicts
theory. A likely cause is timing: option settlement prices and the index close are not
observed at the same moment. Hedging with the forward implied by put-call parity cuts the
in-the-money error **from 56.6 to 19.2** and restores the expected order.

### 4. Hedged long calls lost money on average

Implied volatility was above the volatility that was later realized, so buyers of these
options paid for more movement than the index delivered.

> The paper also hedges a **call butterfly**, follows a **self-financing replicating
> portfolio**, and repeats the experiments on **two simulated markets** where theory gives
> clear predictions.

## Method

For each expiry we start 45 days out, take one call to hedge, and use the next-month call
with the same strike as the second hedging instrument.

| Strategy | Second option held, $\eta$ | Index held, $\alpha$ | Neutral to |
|:--|:-:|:-:|:--|
| **Delta** | $0$ | $\Delta$ | Index moves |
| **Delta-vega** | $\mathcal{V} / \mathcal{V}_{rep}$ | $\Delta - \eta \Delta_{rep}$ | Index moves and volatility |
| **Delta-gamma** | $\Gamma / \Gamma_{rep}$ | $\Delta - \eta \Delta_{rep}$ | Index moves and their curvature |

The daily error is the change in the call's value that the hedge fails to match, and each
run is scored by its mean square:

```math
A_i = \Delta V_i - \alpha_i \, \Delta S_i - \eta_i \, \Delta R_i
\qquad\qquad
E = \frac{1}{n} \sum_{i=0}^{n-1} A_i^2
```

Here $V$ is the hedged call, $S$ the index and $R$ the second option. In this formula,
$\Delta$ in front of a price means its change over one trading day.

```mermaid
flowchart LR
    A["Eurex prices<br/>index, Euribor"] --> B["Dividend yield<br/>put-call parity"]
    B --> C["Implied volatility<br/>and Greeks"]
    C --> D["Hedge<br/>3 strategies, 3 frequencies"]
    S["Simulated<br/>markets"] --> C
    D --> E["Error by Greek"]
    D --> F["Transaction<br/>costs"]
    D --> G["Butterfly and<br/>replication"]
```

## Limitations

- **Small sample:** 13 comparable expiries on one index, so a single turbulent month moves the averages.
- **Settlement prices:** they are rounded and do not always reflect an actual trade.
- **One cost rate for everything:** options cost more to trade than the index, so the advantage of delta-vega and delta-gamma after costs is overstated.

## Explore the repository

| Path | What you'll find |
|:--|:--|
| [`paper/`](paper) | The [paper](paper/hedging-euro-stoxx-50-options.pdf) and its LaTeX source |
| [`FiRMa1_2_hedging_analysis.ipynb`](notebooks/FiRMa1_2_hedging_analysis.ipynb) | The full analysis, with saved results from the real data |
| [`FiRMa1_1_data_download.ipynb`](notebooks/FiRMa1_1_data_download.ipynb) | The data download, which runs only inside LSEG Workspace |
| [`data/`](data) | How to get the data, which is licensed and not included |

<details>
<summary><b>Run it yourself</b></summary>

<br>

```bash
git clone https://github.com/ShashSunkum/euro-stoxx-50-option-hedging.git
cd euro-stoxx-50-option-hedging
pip install -r requirements.txt
jupyter notebook notebooks/FiRMa1_2_hedging_analysis.ipynb
```

Without the licensed data, the notebook runs on **simulated data** and labels every figure
as synthetic, so the numbers will differ from the paper. With LSEG Workspace access, follow
[data/README.md](data/README.md) to reproduce the paper's results.

</details>

---

<div align="center">
<sub>Data from LSEG Workspace under Aalto University's licence. The use of AI tools is disclosed in the paper.</sub>
</div>
