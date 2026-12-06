"""Plot the two torus observables directly from the delivered benchmark tables."""

import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

results = Path(__file__).parent / "results"


def read(name):
    with (results / name).open() as f:
        return [{k: float(v) for k, v in row.items()} for row in csv.DictReader(f)]


binder = read("scaling.csv")
sweep = read("cluster.csv")
rare = read("rare_winding.csv")
fig, (left, right) = plt.subplots(1, 2, figsize=(8.3, 3.65), layout="constrained")
colors = ["#286C99", "#00816B", "#A65B00", "#944B83"]
for L, color, marker in zip([6, 8, 12, 16], colors, ["o", "s", "^", "D"]):
    subset = [r for r in binder if r["L"] == L]
    left.errorbar(
        [r["h"] for r in subset],
        [r["U4_a0"] for r in subset],
        yerr=[r["U4_a0_se"] for r in subset],
        color=color,
        marker=marker,
        markersize=4,
        capsize=2,
        linewidth=1.2,
        label=f"L = {L}",
    )
    direct = [
        r for r in sweep if r["L"] == L and r["beta"] == 2 * L and r["p_winding"] > 0
    ]
    right.errorbar(
        [r["h"] for r in direct],
        [r["p_winding"] for r in direct],
        yerr=[r["p_winding_se"] for r in direct],
        color=color,
        marker=marker,
        markersize=4,
        capsize=2,
        linewidth=1.0,
    )
    indirect = [r for r in rare if r["L"] == L]
    if indirect:
        right.errorbar(
            [r["h"] for r in indirect],
            [r["p_winding"] for r in indirect],
            yerr=[r["p_winding_se"] for r in indirect],
            color=color,
            marker=marker,
            markerfacecolor="white",
            markersize=4,
            capsize=2,
            linewidth=1.0,
            linestyle="--",
        )
left.set(xlabel="String tension  $h/J$", ylabel=r"Binder cumulant  $U_4$  ($a=0$)")
right.set(
    xlabel="String tension  $h/J$",
    ylabel=r"Spatial winding probability  $P(a\ne0)$",
    yscale="log",
)
left.legend(frameon=False, fontsize=9)
left.ticklabel_format(axis="x", useOffset=False)
left.set_xticks([0.104, 0.1045, 0.105, 0.1055, 0.106])
right.set_yticks([1, 1e-2, 1e-4, 1e-6, 1e-8, 1e-10])
for ax in [left, right]:
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", alpha=0.2)
fig.savefig(results / "transition.png", dpi=185)
