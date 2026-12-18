"""Draw the README charts (light and dark SVG) from the CSVs in tables/real/.

Run the analysis notebook on the real data first, then from the repo root:
    python assets/make_readme_figures.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.lines import Line2D
from matplotlib.patches import Patch, PathPatch
from matplotlib.path import Path as MPath

OUT = Path(__file__).resolve().parent
SRC = OUT.parent / "tables" / "real"
STRATS = {"delta": "Delta", "delta_vega": "Delta-vega", "delta_gamma": "Delta-gamma"}
THEMES = {
    "light": dict(bg="#ffffff", ink="#1f2328", muted="#59636e", grid="#e4e7eb",
                  colors=["#257de0", "#f47230", "#00b894"]),
    "dark": dict(bg="#0d1117", ink="#f0f6fc", muted="#9198a1", grid="#262c34",
                 colors=["#338ced", "#e76624", "#00a888"]),
}
plt.rcParams.update({"font.family": "sans-serif", "font.size": 12, "svg.hashsalt": "readme",
                     "font.sans-serif": ["Helvetica Neue", "Arial", "DejaVu Sans"]})


def new_fig(t, w, h, ncols=1, **kw):
    fig, axs = plt.subplots(1, ncols, figsize=(w, h), facecolor=t["bg"], **kw)
    for ax in ([axs] if ncols == 1 else axs):
        ax.set_facecolor(t["bg"])
        ax.set_axisbelow(True)
        ax.tick_params(length=0, colors=t["muted"])
        for s in ax.spines.values():
            s.set_visible(False)
    return fig, axs


def bar(ax, pos, value, thick, color, horizontal=False, r_px=4):
    """A bar with a square base and a rounded data end (call after limits are set)."""
    inv = ax.transData.inverted()
    (x0, y0), (x1, y1) = inv.transform([(0, 0), (r_px, r_px)])
    rx, ry = x1 - x0, abs(y1 - y0)
    a, b = pos - thick / 2, pos + thick / 2
    rp, rv = (ry, rx) if horizontal else (rx, ry)
    rv = min(rv, value)
    pts = [(a, 0), (a, value - rv), (a, value), (a + rp, value), (b - rp, value),
           (b, value), (b, value - rv), (b, 0), (a, 0)]
    if horizontal:
        pts = [(v, p) for p, v in pts]
    M, L, C = MPath.MOVETO, MPath.LINETO, MPath.CURVE3
    ax.add_patch(PathPatch(MPath(pts, [M, L, C, C, L, C, C, L, MPath.CLOSEPOLY]), fc=color, lw=0))


def header(fig, t, title, sub, handles):
    h = fig.get_figheight()
    fig.text(0.03, 1 - 0.34 / h, title, color=t["ink"], fontsize=16, fontweight="bold", va="center")
    fig.text(0.03, 1 - 0.66 / h, sub, color=t["muted"], fontsize=11.5, va="center")
    fig.legend(handles=handles, loc="center left", bbox_to_anchor=(0.022, 1 - 1.02 / h), ncol=3,
               frameon=False, labelcolor=t["ink"], fontsize=11.5, handlelength=1.0,
               handleheight=0.8, columnspacing=1.8, borderpad=0)


def swatches(t):
    return [Patch(fc=c, label=s) for c, s in zip(t["colors"], STRATS.values())]


def save(fig, name, mode):
    fig.savefig(OUT / f"{name}-{mode}.svg", facecolor=fig.get_facecolor(), metadata={"Date": None})
    plt.close(fig)


def fig_error(t, mode):
    s = pd.read_csv(SRC / "tab_2_3_E_summary.csv")
    s = s[s.moneyness == 1.0].set_index(["strategy", "k"]).E_mean
    fig, ax = new_fig(t, 10, 5)
    fig.subplots_adjust(left=0.06, right=0.98, top=0.73, bottom=0.09)
    ax.set(xlim=(-0.5, 2.5), ylim=(0, 100), yticks=[0, 25, 50, 75, 100])
    ax.set_xticks(range(3), ["Rehedge every day", "Every 2 days", "Every 5 days"], color=t["ink"])
    ax.grid(axis="y", color=t["grid"], lw=1)
    fig.canvas.draw()
    for i, k in enumerate((1, 2, 5)):
        for j, st in enumerate(STRATS):
            v, x = s[st, k], i + (j - 1) * 0.235
            bar(ax, x, v, 0.14, t["colors"][j])
            ax.text(x, v + 1.8, f"{v:.1f}", ha="center", color=t["ink"], fontsize=12, fontweight="bold")
    header(fig, t, "Adding a second option cuts the hedging error by about two thirds or more",
           "Mean squared daily hedging error, at-the-money call, index points squared, 13 expiries",
           swatches(t))
    save(fig, "hedging-error", mode)


def fig_greeks(t, mode):
    d = pd.read_csv(SRC / "tab_decomp.csv")
    d = d[d.k == 1].set_index(["strategy", "term"]).rms
    terms = [("A", "Total error"), ("d_gamma", "Gamma"), ("d_theta", "Theta"),
             ("net_vega", "Net vega"), ("residual", "Residual")]
    fig, ax = new_fig(t, 10, 5.6)
    fig.subplots_adjust(left=0.125, right=0.97, top=0.76, bottom=0.07)
    ax.set(ylim=(len(terms) - 0.5, -0.5), xlim=(0, 7.2), xticks=[0, 2, 4, 6])
    ax.set_yticks(range(len(terms)), [x[1] for x in terms], color=t["ink"])
    ax.grid(axis="x", color=t["grid"], lw=1)
    fig.canvas.draw()
    for i, (term, _) in enumerate(terms):
        for j, st in enumerate(STRATS):
            v, y = d[st, term], i + (j - 1) * 0.255
            bar(ax, y, v, 0.18, t["colors"][j], horizontal=True) if v > 0.005 else None
            ax.text(v + 0.07, y, f"{v:.1f}", va="center", color=t["ink"], fontsize=11)
    header(fig, t, "Where the hedging error comes from",
           "Typical (root mean square) size of each error source, index points, "
           "at-the-money call, daily rehedging", swatches(t))
    save(fig, "error-by-greek", mode)


def fig_costs(t, mode):
    c = pd.read_csv(SRC / "tab_2_4_costs.csv").set_index(["cost", "strategy", "k"]).E_tc
    fig, axs = new_fig(t, 10, 4.9, ncols=2, sharey=True)
    fig.subplots_adjust(left=0.06, right=0.965, top=0.68, bottom=0.13, wspace=0.12)
    ks = (1, 2, 5)
    for ax, cost, name in zip(axs, (0.0, 0.01), ("No transaction costs", "Costs of 1% of traded value")):
        ax.set(xlim=(0.7, 5.5), ylim=(0, 150), yticks=[0, 50, 100, 150], xticks=ks)
        ax.set_xlabel("Days between rehedges", color=t["muted"])
        ax.set_title(name, loc="left", color=t["ink"], fontsize=12.5, fontweight="bold", pad=10)
        ax.grid(axis="y", color=t["grid"], lw=1)
        for j, st in enumerate(STRATS):
            ys = [c[cost, st, k] for k in ks]
            ax.plot(ks, ys, color=t["colors"][j], lw=2, marker="o", ms=9, mec=t["bg"], mew=2,
                    solid_capstyle="round", clip_on=False, zorder=3)
            near = {(0.01, "delta_vega"): 5, (0.01, "delta_gamma"): -5}.get((cost, st), 0)
            ax.text(5.14, ys[-1] + near, f"{ys[-1]:.0f}", va="center", color=t["ink"], fontsize=11.5)
            first = {(0.01, "delta_vega"): -12}.get((cost, st), 9)
            if (cost, st) != (0.0, "delta_gamma"):   # would overlap the delta-vega label
                ax.text(1, ys[0] + first, f"{ys[0]:.0f}", ha="center", va="center", color=t["ink"], fontsize=11.5)
    handles = [Line2D([], [], color=x, lw=2, marker="o", ms=7, label=s)
               for x, s in zip(t["colors"], STRATS.values())]
    header(fig, t, "At 1% costs, delta-gamma does better with less frequent rehedging",
           "Mean squared daily hedging error including costs, at-the-money call, index points squared",
           handles)
    save(fig, "transaction-costs", mode)


for mode, theme in THEMES.items():
    for draw in (fig_error, fig_greeks, fig_costs):
        draw(theme, mode)
print("wrote", *sorted(p.name for p in OUT.glob("*.svg")))
