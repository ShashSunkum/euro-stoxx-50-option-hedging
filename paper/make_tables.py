"""Write the report's LaTeX tables from the CSVs in tables/real/.

Run from the project folder:  python paper/make_tables.py
Reads <project>/tables/real/*.csv (written by hedging_analysis.ipynb).
Output: paper/tables/*.tex (each one is \\input by main.tex).
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "tables" / "real"
OUT = Path(__file__).resolve().parent / "tables"
OUT.mkdir(exist_ok=True)

STRATS = [("delta", "Delta"), ("delta_vega", "Delta-vega"), ("delta_gamma", "Delta-gamma")]
KS = [1, 2, 5]


def f(x, nd=1):
    s = f"{x:.{nd}f}"
    if s.lstrip("-").strip("0.") == "":  # -0.00 -> 0.00
        s = s.lstrip("-")
    return s.replace("-", "$-$")


def write(name, body):
    (OUT / f"{name}.tex").write_text(body)
    print("wrote", OUT / f"{name}.tex")


# --- data coverage -----------------------------------------------------------
cov = pd.read_csv(SRC / "tab_coverage.csv")
cols = [c for c in cov.columns if c != "cycle"]
lines = [
    r"\begin{tabular}{l" + "c" * len(cols) + "}",
    r"\toprule",
    "Expiry & " + " & ".join(cols) + r" \\",
    r"\midrule",
]
for _, row in cov.iterrows():
    cells = [str(row[c]) if isinstance(row[c], str) else "none" for c in cols]
    lines.append(f"{row['cycle']} & " + " & ".join(cells) + r" \\")
lines += [r"\bottomrule", r"\end{tabular}"]
write("tab_coverage", "\n".join(lines) + "\n")

# --- single option: E by strategy, frequency, moneyness ------------------------
s = pd.read_csv(SRC / "tab_2_3_E_summary.csv")
mons = [(0.95, "ITM (0.95)"), (1.0, "ATM (1.00)"), (1.05, "OTM (1.05)")]
lines = [
    r"\begin{tabular}{llrrr}",
    r"\toprule",
    "Strategy & $k$ & " + " & ".join(m[1] for m in mons) + r" \\",
    r"\midrule",
]
for key, label in STRATS:
    for i, k in enumerate(KS):
        cells = []
        for m, _ in mons:
            r = s[(s.moneyness == m) & (s.strategy == key) & (s.k == k)].iloc[0]
            cells.append(f"{f(r.E_mean)} ({f(r.E_std)})")
        lines.append((label if i == 0 else "") + f" & {k} & " + " & ".join(cells) + r" \\")
    if key != STRATS[-1][0]:
        lines.append(r"\addlinespace")
lines += [r"\bottomrule", r"\end{tabular}"]
write("tab_single", "\n".join(lines) + "\n")

# --- transaction costs, ATM call ------------------------------------------------
c = pd.read_csv(SRC / "tab_2_4_costs.csv")
costs = [0.001, 0.01, 0.05]
lines = [
    r"\begin{tabular}{llr" + "rr" * len(costs) + "}",
    r"\toprule",
    r" & & $c=0$ & \multicolumn{2}{c}{$c=0.1\,\%$} & \multicolumn{2}{c}{$c=1\,\%$} & \multicolumn{2}{c}{$c=5\,\%$} \\",
    r"\cmidrule(lr){3-3}\cmidrule(lr){4-5}\cmidrule(lr){6-7}\cmidrule(lr){8-9}",
    r"Strategy & $k$ & $E$ & cost & $E_{tc}$ & cost & $E_{tc}$ & cost & $E_{tc}$ \\",
    r"\midrule",
]
for key, label in STRATS:
    for i, k in enumerate(KS):
        r0 = c[(c.cost == 0) & (c.strategy == key) & (c.k == k)].iloc[0]
        cells = [f(r0.E)]
        for cc in costs:
            r = c[(c.cost == cc) & (c.strategy == key) & (c.k == k)].iloc[0]
            cells += [f(r.total_cost), f(r.E_tc)]
        lines.append((label if i == 0 else "") + f" & {k} & " + " & ".join(cells) + r" \\")
    if key != STRATS[-1][0]:
        lines.append(r"\addlinespace")
lines += [r"\bottomrule", r"\end{tabular}"]
write("tab_costs", "\n".join(lines) + "\n")

# --- butterfly ----------------------------------------------------------------
b = pd.read_csv(SRC / "tab_3_butterfly.csv")
lines = [
    r"\begin{tabular}{llrrrr}",
    r"\toprule",
    r" & & \multicolumn{2}{c}{no costs} & \multicolumn{2}{c}{$c = 1\,\%$} \\",
    r"\cmidrule(lr){3-4}\cmidrule(lr){5-6}",
    r"Strategy & $k$ & $E$ mean (sd) & $|V_{OP}-V_{RE}|_T$ & cost & $E_{tc}$ \\",
    r"\midrule",
]
for key, label in STRATS[:2]:
    for i, k in enumerate(KS):
        r0 = b[(b.cost == 0) & (b.strategy == key) & (b.k == k)].iloc[0]
        r1 = b[(b.cost == 0.01) & (b.strategy == key) & (b.k == k)].iloc[0]
        cells = [f"{f(r0.E_mean)} ({f(r0.E_std)})", f(r0.abs_final_tracking),
                 f(r1.total_cost), f(r1.E_tc)]
        lines.append((label if i == 0 else "") + f" & {k} & " + " & ".join(cells) + r" \\")
    if key == "delta":
        lines.append(r"\addlinespace")
lines += [r"\bottomrule", r"\end{tabular}"]
write("tab_butterfly", "\n".join(lines) + "\n")

# --- tracking error at expiry (no costs) --------------------------------------
lines = [
    r"\begin{tabular}{lrrrrrr}",
    r"\toprule",
    r" & \multicolumn{3}{c}{ATM call} & \multicolumn{3}{c}{Butterfly} \\",
    r"\cmidrule(lr){2-4}\cmidrule(lr){5-7}",
    r"Strategy & $k=1$ & $k=2$ & $k=5$ & $k=1$ & $k=2$ & $k=5$ \\",
    r"\midrule",
]
for key, label in STRATS:
    cells = [f(c[(c.cost == 0) & (c.strategy == key) & (c.k == k)].iloc[0].abs_final_tracking) for k in KS]
    if key == "delta_gamma":
        cells += ["n/a"] * 3
    else:
        cells += [f(b[(b.cost == 0) & (b.strategy == key) & (b.k == k)].iloc[0].abs_final_tracking) for k in KS]
    lines.append(label + " & " + " & ".join(cells) + r" \\")
lines += [r"\bottomrule", r"\end{tabular}"]
write("tab_tracking", "\n".join(lines) + "\n")

# --- error decomposition, ATM call ---------------------------------------------
d = pd.read_csv(SRC / "tab_decomp.csv")
terms = [
    ("A", r"Total error $A_i$"),
    ("d_delta", "Delta drift"),
    ("d_gamma", "Gamma"),
    ("d_theta", "Theta"),
    ("gamma_theta", "Gamma + theta"),
    ("d_vega_target", "Vega, hedged option"),
    ("d_vega_rep", "Vega, replicating option"),
    ("net_vega", "Net vega"),
    ("residual", "Residual"),
]
for k in (1, 5):
    lines = [
        r"\begin{tabular}{lrrrrrr}",
        r"\toprule",
        r" & \multicolumn{2}{c}{Delta} & \multicolumn{2}{c}{Delta-vega} & \multicolumn{2}{c}{Delta-gamma} \\",
        r"\cmidrule(lr){2-3}\cmidrule(lr){4-5}\cmidrule(lr){6-7}",
        r"Term & mean & RMS & mean & RMS & mean & RMS \\",
        r"\midrule",
    ]
    for t, label in terms:
        cells = []
        for key, _ in STRATS:
            r = d[(d.strategy == key) & (d.k == k) & (d.term == t)].iloc[0]
            cells += [f(r["mean"], 2), f(r.rms, 2)]
        lines.append(label + " & " + " & ".join(cells) + r" \\")
        if t in ("A", "gamma_theta"):
            lines.append(r"\addlinespace")
    lines += [r"\bottomrule", r"\end{tabular}"]
    write(f"tab_decomp_k{k}", "\n".join(lines) + "\n")

# --- simulation vs real, ATM call ----------------------------------------------
sim = pd.read_csv(SRC / "tab_sim.csv")
lines = [
    r"\begin{tabular}{llrrr}",
    r"\toprule",
    r"Strategy & $k$ & GBM (constant vol) & Random vol (toy) & Real data \\",
    r"\midrule",
]
for key, label in STRATS:
    for i, k in enumerate(KS):
        g = sim[(sim.source == "sim_gbm") & (sim.moneyness == 1.0) & (sim.strategy == key) & (sim.k == k)].iloc[0]
        rv = sim[(sim.source == "sim_randvol") & (sim.moneyness == 1.0) & (sim.strategy == key) & (sim.k == k)].iloc[0]
        re = s[(s.moneyness == 1.0) & (s.strategy == key) & (s.k == k)].iloc[0]
        cells = [f"{f(x.E_mean, 2)} [{f(x.E_median, 2)}]" for x in (g, rv, re)]
        lines.append((label if i == 0 else "") + f" & {k} & " + " & ".join(cells) + r" \\")
    if key != STRATS[-1][0]:
        lines.append(r"\addlinespace")
lines += [r"\bottomrule", r"\end{tabular}"]
write("tab_sim", "\n".join(lines) + "\n")
