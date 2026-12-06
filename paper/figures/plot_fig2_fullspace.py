"""Generate Figure 2: Full-space ED vs SSE verification (L=2) and L=4 finite-Kv thermodynamics."""

import glob
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from style import PALETTE, REPO_ROOT, SIZE_COLORS, SIZE_MARKERS, add_panel_label, apply_prl_style, save_figure


RESULTS_DIR = REPO_ROOT / "code" / "ty_hpc" / "results"


def load_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def dedupe_ed(rows):
    seen = {}
    for r in rows:
        seen[round(r["T"], 4)] = r
    return [seen[k] for k in sorted(seen)]


def draw_l2_stack(fig, spec, label, ed_data, sse_d2, sse_d3, obs_top, ylab_top, obs_bot, ylab_bot, show_legend=False):
    """Draw stacked 2-observable ED (line) vs SSE (open circles) panel matching fig_2610_bench-1."""
    sub = spec.subgridspec(2, 1, hspace=0.08)
    ax1 = fig.add_subplot(sub[0, 0])
    ax2 = fig.add_subplot(sub[1, 0], sharex=ax1)

    ed2 = dedupe_ed(ed_data["d2_Kv0.75_hp0.12"])
    ed3 = dedupe_ed(ed_data["d3_Kv1.40_hm0.21"])
    t_ed2 = np.array([r["T"] for r in ed2])
    t_ed3 = np.array([r["T"] for r in ed3])
    t_sse2 = np.array([1.0 / r["beta"] for r in sse_d2])
    t_sse3 = np.array([1.0 / r["beta"] for r in sse_d3])

    for ax, obs, ylab, negate in [(ax1, obs_top, ylab_top, obs_top == "E_per_face"), (ax2, obs_bot, ylab_bot, False)]:
        sign_f = -1.0 if negate else 1.0
        y_ed2 = sign_f * np.array([r[obs] for r in ed2])
        y_ed3 = sign_f * np.array([r[obs] for r in ed3])
        y_s2 = sign_f * np.array([r[obs] for r in sse_d2])
        se_s2 = np.array([r[obs + "_se"] for r in sse_d2])
        y_s3 = sign_f * np.array([r[obs] for r in sse_d3])
        se_s3 = np.array([r[obs + "_se"] for r in sse_d3])

        ax.plot(t_ed2, y_ed2, "-", lw=1.25, color=PALETTE["crimson"], label="ED ($d=2$)" if show_legend and ax is ax1 else None, zorder=2)
        ax.errorbar(
            t_sse2, y_s2, yerr=se_s2, fmt="o", ms=4.5, elinewidth=0.8, capsize=1.5,
            color=PALETTE["blue"], mfc="white", mec=PALETTE["blue"], mew=1.15,
            label="SSE ($d=2$)" if show_legend and ax is ax1 else None, zorder=3,
        )
        ax.plot(t_ed3, y_ed3, "--", lw=1.25, color=PALETTE["amber"], label="ED ($d=3$)" if show_legend and ax is ax1 else None, zorder=2)
        ax.errorbar(
            t_sse3, y_s3, yerr=se_s3, fmt="s", ms=4.2, elinewidth=0.8, capsize=1.5,
            color=PALETTE["teal"], mfc="white", mec=PALETTE["teal"], mew=1.15,
            label="SSE ($d=3$)" if show_legend and ax is ax1 else None, zorder=3,
        )
        ax.set_ylabel(ylab)
        ax.set_xlim(0.28, 2.65)
        if obs == "sign_x_mean":
            ax.axhline(0.0, color="#94A3B8", lw=0.7, ls=":")

    plt.setp(ax1.get_xticklabels(), visible=False)
    ax1.tick_params(labelbottom=False)
    ax2.set_xlabel(r"$T/J$")
    if show_legend:
        ax1.legend(loc="upper right", ncol=2, frameon=False, fontsize=6.0, handlelength=1.3, columnspacing=0.6)
    add_panel_label(ax1, label, x=-0.18, y=1.04)


def draw_l4_panels(ax_c, ax_d, l4_rows):
    """Panels c, d: L=4 (3^48) finite-Kv thermal defect proliferation and specific heat C_V/N_p."""
    from matplotlib.lines import Line2D

    Kvs = [0.6, 1.0, 1.6, 3.0]
    cols = [SIZE_COLORS[0], SIZE_COLORS[1], SIZE_COLORS[3], SIZE_COLORS[4]]
    mks = ["o", "s", "^", "D"]

    for Kv, col, mk in zip(Kvs, cols, mks):
        pts = sorted(
            [r for r in l4_rows if r["d"] == 2 and round(r["Kv"], 2) == Kv and round(r["h"], 2) == 0.12 and r.get("init") == "random"],
            key=lambda r: 1.0 / r["beta"],
        )
        if not pts:
            continue
        Ts = np.array([1.0 / r["beta"] for r in pts])
        defects = 1.0 - np.array([r["Qv_mean"] for r in pts])
        def_se = np.array([r["Qv_mean_se"] for r in pts])
        flux = 1.0 - np.array([r["Bp_ab_mean"] for r in pts])
        flux_se = np.array([r["Bp_ab_mean_se"] for r in pts])
        cv = np.array([r["Cv_per_face"] for r in pts])
        cv_se = np.array([r["Cv_per_face_se"] for r in pts])

        ax_c.errorbar(
            Ts, defects, yerr=def_se, fmt=f"-{mk}", ms=3.4, lw=1.1, elinewidth=0.7,
            color=col, mfc="white", mec=col, mew=1.0, zorder=3,
        )
        ax_c.errorbar(
            Ts, flux, yerr=flux_se, fmt=f":{mk}", ms=2.6, lw=0.85, elinewidth=0.5,
            color=col, alpha=0.65, zorder=2,
        )
        ax_d.errorbar(
            Ts, cv, yerr=cv_se, fmt=f"-{mk}", ms=3.4, lw=1.1, elinewidth=0.7,
            color=col, mfc="white", mec=col, mew=1.0, label=rf"$K_v={Kv:.1f}$", zorder=3,
        )

    # Overlay L=4 d=3 (4^48 states) Kv=1.0 check
    pts3 = sorted(
        [r for r in l4_rows if r["d"] == 3 and round(r["Kv"], 2) == 1.0 and round(r["h"], 2) == 0.12],
        key=lambda r: 1.0 / r["beta"],
    )
    if pts3:
        Ts3 = np.array([1.0 / r["beta"] for r in pts3])
        def3 = 1.0 - np.array([r["Qv_mean"] for r in pts3])
        cv3 = np.array([r["Cv_per_face"] for r in pts3])
        ax_c.plot(Ts3, def3, "--P", ms=3.5, lw=0.95, color="#111827", mfc="white", zorder=4)
        ax_d.plot(Ts3, cv3, "--P", ms=3.5, lw=0.95, color="#111827", mfc="white", label=r"$d=3\ (K_v=1)$", zorder=4)

    ax_c.set_xlim(0.22, 2.90)
    ax_c.set_ylim(-0.04, 1.04)
    ax_c.set_xlabel(r"$T/J$")
    ax_c.set_ylabel(r"$1-\langle Q_v\rangle,\ 1-\langle B_p^{\mathrm{ab}}\rangle$")
    # Compact 2-row linestyle legend strictly in empty bottom-right below Kv=3.0
    style_handles = [
        Line2D([0], [0], color="#334155", lw=1.2, ls="-", label=r"$1-\langle Q_v\rangle$"),
        Line2D([0], [0], color="#64748B", lw=1.1, ls=":", label=r"$1-\langle B_p^{\mathrm{ab}}\rangle$"),
    ]
    ax_c.legend(handles=style_handles, loc="lower right", bbox_to_anchor=(0.98, 0.02),
                frameon=False, fontsize=6.4, handlelength=1.4, labelspacing=0.22, borderpad=0.1)
    add_panel_label(ax_c, "c", x=-0.18, y=1.03)

    ax_d.set_xlim(0.22, 2.90)
    ax_d.set_xlabel(r"$T/J$")
    ax_d.set_ylabel(r"$C_V / N_p$")
    ax_d.legend(loc="upper right", frameon=False, fontsize=6.3, handlelength=1.2, labelspacing=0.25)
    add_panel_label(ax_d, "d", x=-0.18, y=1.03)


def main():
    apply_prl_style()
    ed_data = load_json(RESULTS_DIR / "L2_fullspace_ed.json")
    sse_d2 = sorted([load_json(p) for p in glob.glob(str(RESULTS_DIR / "pillar_c" / "L2_d2_*.json"))], key=lambda r: 1.0 / r["beta"])
    sse_d3 = sorted([load_json(p) for p in glob.glob(str(RESULTS_DIR / "pillar_c" / "L2_d3_*.json"))], key=lambda r: 1.0 / r["beta"])
    l4_rows = [load_json(p) for p in glob.glob(str(RESULTS_DIR / "pillar_c" / "L4_*.json"))]

    fig = plt.figure(figsize=(7.05, 5.45))
    gs = fig.add_gridspec(2, 2, wspace=0.28, hspace=0.38, height_ratios=[1.15, 0.95])
    draw_l2_stack(
        fig, gs[0, 0], "a", ed_data, sse_d2, sse_d3,
        "E_per_face", r"$-E/N_p$", "Cv_per_face", r"$C_V/N_p$", show_legend=True,
    )
    draw_l2_stack(
        fig, gs[0, 1], "b", ed_data, sse_d2, sse_d3,
        "Bp_mean", r"$\langle B_p\rangle$", "sign_x_mean", r"$\langle(-1)^{x_e}\rangle$", show_legend=False,
    )
    ax_c = fig.add_subplot(gs[1, 0])
    ax_d = fig.add_subplot(gs[1, 1])
    draw_l4_panels(ax_c, ax_d, l4_rows)

    pdf_path, svg_path, png_path = save_figure(fig, "fig2_fullspace")
    print(f"Wrote {pdf_path}, {svg_path}, and {png_path}")


if __name__ == "__main__":
    main()
