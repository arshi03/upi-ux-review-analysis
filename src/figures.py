"""Draws the report charts from the CSV files in results/."""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import FancyBboxPatch
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RES, FIG = ROOT / "results", ROOT / "figures"
FIG.mkdir(exist_ok=True)
plt.rcParams.update({"font.family": "Liberation Sans", "font.size": 8, "axes.spines.top": False,
                     "axes.spines.right": False, "text.color": "#191919"})
BLUE, GREY, INK2 = "#257de0", "#b9bec5", "#555555"
S = json.loads((RES / "summary.json").read_text())

# Figure 1: workflow with the number of reviews left after each filter
f = list(S["funnel"].items())
steps = [(f"{f[0][1]:,} reviews", "Public dataset, 4 UPI apps"), (f"{f[1][1]:,} reviews", "Same dates for every app"),
         (f"{f[2][1]:,} reviews", "Only 1 and 2 stars"), (f"{f[3][1]:,} reviews", "Five words or longer"),
         ("Label", "First problem named in review"), ("Compare", "Percentages and chi-square test"), ("Redesign", "Two screens for top problems")]
fig, ax = plt.subplots(figsize=(3.35, 3.0)); ax.set_xlim(0, 10); ax.set_ylim(0, 7 * 1.25); ax.axis("off")
for i, (a, b) in enumerate(steps):
    y = (6 - i) * 1.25 + .12
    data = i < 4
    ax.add_patch(FancyBboxPatch((.3, y), 9.4, .86, boxstyle="round,pad=0,rounding_size=.15", fc="#e6f0fc" if data else "#f1f2f4", ec=BLUE if data else "#8a9099", lw=.8))
    ax.text(.7, y + .43, a, va="center", weight="bold", fontsize=8); ax.text(9.35, y + .43, b, va="center", ha="right", fontsize=7.5, color=INK2)
    if i < 6: ax.annotate("", (5, y - .37), (5, y - .02), arrowprops=dict(arrowstyle="-|>", lw=.8, color="#666", mutation_scale=7))
fig.savefig(FIG / "fig1_workflow.png", dpi=300, bbox_inches="tight", pad_inches=.02); plt.close(fig)

# Figure 2: main problem in all low-star reviews
o = pd.read_csv(RES / "problems_overall.csv", index_col=0)
o = o[o.index != "No specific problem named"].sort_values("percent")
fig, ax = plt.subplots(figsize=(3.35, 2.75))
ux = ~o.heuristic.str.startswith("Outside")
ax.barh(o.index, o.percent, color=[BLUE if u else GREY for u in ux], height=.66)
for i, (p, c) in enumerate(zip(o.percent, o["count"])): ax.text(p + .2, i, f"{p:.1f}%", va="center", fontsize=7.5)
ax.set_xlim(0, o.percent.max() * 1.17); ax.xaxis.set_visible(False); ax.spines["bottom"].set_visible(False); ax.tick_params(axis="y", length=0, labelsize=7.8)
h = [plt.Rectangle((0, 0), 1, 1, color=BLUE), plt.Rectangle((0, 0), 1, 1, color=GREY)]
ax.legend(h, ["Usability problem", "Technical or business problem"], fontsize=7, frameon=False, loc="lower right", bbox_to_anchor=(1.02, .0), handlelength=1, handleheight=.8)
fig.savefig(FIG / "fig2_main_problems.png", dpi=300, bbox_inches="tight", pad_inches=.02); plt.close(fig)

# Figure 3: heatmap of usability problems by app
h = pd.read_csv(RES / "usability_by_app_percent.csv", index_col=0)
h = h.loc[h.mean(axis=1).sort_values(ascending=False).index]
cm = LinearSegmentedColormap.from_list("b", ["#f3f8fe", "#8dbdf2", "#257de0", "#0d3f7d"])
fig, ax = plt.subplots(figsize=(3.35, 2.75))
ax.imshow(h.values, cmap=cm, aspect="auto", vmin=0, vmax=48)
for i in range(h.shape[0]):
    for j in range(h.shape[1]):
        v = h.values[i, j]; top = v == h.values[:, j].max()
        ax.text(j, i, f"{v:.0f}%", ha="center", va="center", fontsize=8, color="white" if v > 21 else "#191919", weight="bold" if top else "normal")
ax.set_xticks(range(4), h.columns); ax.set_yticks(range(len(h)), h.index); ax.xaxis.tick_top(); ax.tick_params(length=0, labelsize=7.8)
for s in ax.spines.values(): s.set_visible(False)
ax.set_xticks([x - .5 for x in range(1, 4)], minor=True); ax.set_yticks([y - .5 for y in range(1, len(h))], minor=True)
ax.grid(which="minor", color="white", lw=2); ax.tick_params(which="minor", length=0)
fig.savefig(FIG / "fig3_heatmap.png", dpi=300, bbox_inches="tight", pad_inches=.02); plt.close(fig)
