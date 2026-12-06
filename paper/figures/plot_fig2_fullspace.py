"""Generate Figure 2: Single-column (3.40 in) L=2 full-space ED checks & L=4,6 thermal melting."""

import glob
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np

from style import (
    PALETTE,
    REPO_ROOT,
    SIZE_COLORS,
    add_panel_label,
    apply_prl_single_col_style,
    save_figure,
)


RESULTS_DIR = REPO_ROOT / "code" / "ty_hpc" / "results"


def load_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def dedupe_ed(rows):
    seen = {}
    for r in rows:
        seen[round(r["T"], 4)] = r
    return [seen[k] for k in sorted(seen)]


def draw_l2_stack(fig, spec, label, ed_data, sse_d2, sse_d3, obs_top, ylab_top, obs_bot, ylab_bot, show_legend=False):
    """Draw stacked 2-observable ED (line) vs SSE (open symbols) panel."""
    sub = spec.subgridspec(2, 1, hspace=0.15)
    ax1 = fig.add_subplot(sub[0, 0])
    ax2 = fig.add_subplot(sub[1, 0], sharex=ax1)

    ed2 = dedupe_ed(ed_data["d2_Kv0.75_hp0.12"])
    ed3 = dedupe_ed(ed_data["d3_Kv1.40_hm0.21"])
    t_ed2 = np.array([r["T"] for r in ed2])
    t_ed3 = np.array([r["T"] for r in ed3])
    t_sse2 = np.array([1.0 / r["beta"] for r in sse_d2])
    t_sse3 = np.array([1.0 / r["beta"] for r in sse_d3])

    configs = [
        (ax1, obs_top, ylab_top, obs_top == "E_per_face"),
        (ax2, obs_bot, ylab_bot, False),
    ]
    for ax, obs, ylab, negate in configs:
        sign_f = -1.0 if negate else 1.0
        y_ed2 = sign_f * np.array([r[obs] for r in ed2])
        y_ed3 = sign_f * np.array([r[obs] for r in ed3])
        y_s2 = sign_f * np.array([r[obs] for r in sse_d2])
        se_s2 = np.array([r[obs + "_se"] for r in sse_d2])
        y_s3 = sign_f * np.array([r[obs] for r in sse_d3])
        se_s3 = np.array([r[obs + "_se"] for r in sse_d3])

        ax.plot(t_ed2, y_ed2, "-", lw=1.05, color=PALETTE["crimson"],
                label="ED ($d=2$)" if show_legend and ax is ax1 else None, zorder=2)
        ax.errorbar(
            t_sse2, y_s2, yerr=se_s2, fmt="o", ms=3.1, elinewidth=0.65, capsize=1.1,
            color=PALETTE["blue"], mfc="white", mec=PALETTE["blue"], mew=0.95,
            label="SSE ($d=2$)" if show_legend and ax is ax1 else None, zorder=3,
        )
        ax.plot(t_ed3, y_ed3, "--", lw=1.05, color=PALETTE["amber"],
                label="ED ($d=3$)" if show_legend and ax is ax1 else None, zorder=2)
        ax.errorbar(
            t_sse3, y_s3, yerr=se_s3, fmt="s", ms=2.9, elinewidth=0.65, capsize=1.1,
            color=PALETTE["teal"], mfc="white", mec=PALETTE["teal"], mew=0.95,
            label="SSE ($d=3$)" if show_legend and ax is ax1 else None, zorder=3,
        )
        ax.set_ylabel(ylab, labelpad=2.5)
        ax.set_xlim(0.22, 2.88)
        ax.set_xticks([0.5, 1.5, 2.5])
        ax.set_xticks([1.0, 2.0], minor=True)
        if obs == "sign_x_mean":
            ax.axhline(0.0, color="#94A3B8", lw=0.65, ls=":")

    if obs_top == "E_per_face":
        ax1.set_ylim(0.55, 4.25)
        ax1.set_yticks([1, 2, 3, 4])
        ax2.set_ylim(-0.20, 4.80)
        ax2.set_yticks([0, 2, 4])
    else:
        ax1.set_ylim(-0.04, 0.98)
        ax1.set_yticks([0.0, 0.4, 0.8])
        ax2.set_ylim(-0.24, 0.46)
        ax2.set_yticks([-0.2, 0.0, 0.2, 0.4])

    plt.setp(ax1.get_xticklabels(), visible=False)
    ax1.tick_params(labelbottom=False)
    ax2.set_xlabel(r"$T/J$", labelpad=2.0)
    if show_legend:
        ax1.legend(loc="upper right", ncol=1, frameon=False, fontsize=5.5,
                   handlelength=1.1, labelspacing=0.16, borderpad=0.15)
    add_panel_label(ax1, label, x=0.00, y=1.06, fontsize=8.8)


def draw_l4_panels(ax_c, ax_d, l4_rows, l6_rows):
    """Panels c, d: L=4 (d=2,3) and L=6 (d=2, 3^108) full-space finite-Kv thermal melting."""
    Kvs = [0.6, 1.0, 1.6, 3.0]
    cols = [SIZE_COLORS[0], SIZE_COLORS[1], SIZE_COLORS[3], SIZE_COLORS[4]]
    mks = ["o", "s", "^", "D"]

    for idx, (Kv, col, mk) in enumerate(zip(Kvs, cols, mks)):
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
            Ts, defects, yerr=def_se, fmt=f"-{mk}", ms=2.6, lw=0.90, elinewidth=0.55,
            color=col, mfc="white", mec=col, mew=0.80, zorder=3,
        )
        ax_c.errorbar(
            Ts, flux, yerr=flux_se, fmt=f":{mk}", ms=1.9, lw=0.72, elinewidth=0.42,
            color=col, alpha=0.65, zorder=2,
        )
        lbl = rf"$d=2,\,K_v={Kv:.1f}$" if idx == 0 else rf"$K_v={Kv:.1f}$"
        ax_d.errorbar(
            Ts, cv, yerr=cv_se, fmt=f"-{mk}", ms=2.6, lw=0.90, elinewidth=0.55,
            color=col, mfc="white", mec=col, mew=0.80, label=lbl, zorder=3,
        )

    # Overlay equilibrated L=6 d=2 (3^108 states) Kv=1.0 points validating finite-size convergence
    pts6 = sorted(
        [r for r in l6_rows if r["d"] == 2 and round(r["Kv"], 2) == 1.0 and round(r["h"], 2) == 0.12 and r.get("init") == "random"],
        key=lambda r: 1.0 / r["beta"],
    )
    if pts6:
        Ts6 = np.array([1.0 / r["beta"] for r in pts6])
        def6 = 1.0 - np.array([r["Qv_mean"] for r in pts6])
        def6_se = np.array([r["Qv_mean_se"] for r in pts6])
        cv6 = np.array([r["Cv_per_face"] for r in pts6])
        cv6_se = np.array([r["Cv_per_face_se"] for r in pts6])
        ax_c.errorbar(
            Ts6, def6, yerr=def6_se, fmt="*", ms=4.2, elinewidth=0.55, capsize=0.9,
            color="#9D174D", mfc="#9D174D", mec="#831843", mew=0.45, zorder=5,
        )
        ax_d.errorbar(
            Ts6, cv6, yerr=cv6_se, fmt="*", ms=4.2, elinewidth=0.55, capsize=0.9,
            color="#9D174D", mfc="#9D174D", mec="#831843", mew=0.45,
            label=r"$L=6\ (K_v=1)$", zorder=5,
        )

    # Overlay L=4 d=3 (4^48 states): Kv=1.0 (12-point sharp peak) and Kv=3.0 (bimodal double peak)
    for kv3, fmt3, col3, ms3, lbl3 in [
        (1.0, "--x", "#111827", 3.1, r"$d=3\ (K_v=1)$"),
        (3.0, "-.+", "#334155", 3.5, r"$d=3\ (K_v=3)$"),
    ]:
        pts3 = sorted(
            [r for r in l4_rows if r["d"] == 3 and round(r["Kv"], 2) == kv3 and round(r["h"], 2) == 0.12 and r.get("init") == "random"],
            key=lambda r: 1.0 / r["beta"],
        )
        if not pts3:
            continue
        Ts3 = np.array([1.0 / r["beta"] for r in pts3])
        def3 = 1.0 - np.array([r["Qv_mean"] for r in pts3])
        def3_se = np.array([r["Qv_mean_se"] for r in pts3])
        cv3 = np.array([r["Cv_per_face"] for r in pts3])
        cv3_se = np.array([r["Cv_per_face_se"] for r in pts3])
        ax_c.errorbar(
            Ts3, def3, yerr=def3_se, fmt=fmt3, ms=ms3, lw=0.82, elinewidth=0.55, capsize=0.9,
            color=col3, mew=0.90, zorder=4,
        )
        ax_d.errorbar(
            Ts3, cv3, yerr=cv3_se, fmt=fmt3, ms=ms3, lw=0.82, elinewidth=0.55, capsize=0.9,
            color=col3, mew=0.90, label=lbl3, zorder=4,
        )

    for ax in (ax_c, ax_d):
        ax.set_xlim(0.22, 2.88)
        ax.set_xticks([0.5, 1.5, 2.5])
        ax.set_xticks([1.0, 2.0], minor=True)
        ax.set_xlabel(r"$T/J$", labelpad=2.0)

    ax_c.set_ylim(-0.04, 1.04)
    ax_c.set_yticks([0.0, 0.5, 1.0])
    ax_c.set_ylabel(r"$1-\langle Q_v\rangle,$" + "\n" + r"$1-\langle P_p\rangle$", labelpad=2.0)
    style_handles = [
        Line2D([0], [0], color="#334155", lw=1.00, ls="-", label=r"$1-\langle Q_v\rangle$"),
        Line2D([0], [0], color="#64748B", lw=0.90, ls=":", label=r"$1-\langle P_p\rangle$"),
    ]
    ax_c.legend(handles=style_handles, loc="lower right", bbox_to_anchor=(0.98, 0.02),
                frameon=False, fontsize=5.5, handlelength=1.15, labelspacing=0.18, borderpad=0.1)
    add_panel_label(ax_c, "c", x=0.00, y=1.03, fontsize=8.8)

    ax_d.set_ylim(-0.22, 7.25)
    ax_d.set_yticks([0, 2, 4, 6])
    ax_d.set_ylabel(r"$C_V / N_p$", labelpad=2.5)
    ax_d.legend(loc="upper right", frameon=False, fontsize=5.0, handlelength=1.05, labelspacing=0.14, borderpad=0.12)
    add_panel_label(ax_d, "d", x=0.00, y=1.03, fontsize=8.8)


def main():
    apply_prl_single_col_style()
    ed_data = load_json(RESULTS_DIR / "L2_fullspace_ed.json")
    sse_d2 = sorted([load_json(p) for p in glob.glob(str(RESULTS_DIR / "pillar_c" / "L2_d2_*.json"))], key=lambda r: 1.0 / r["beta"])
    sse_d3 = sorted([load_json(p) for p in glob.glob(str(RESULTS_DIR / "pillar_c" / "L2_d3_*.json"))], key=lambda r: 1.0 / r["beta"])
    l4_paths = glob.glob(str(RESULTS_DIR / "pillar_c" / "L4_*.json")) + glob.glob(str(RESULTS_DIR / "overnight" / "fs_d3" / "*.json"))
    l4_rows = [load_json(p) for p in l4_paths]
    l6_rows = [load_json(p) for p in glob.glob(str(RESULTS_DIR / "overnight" / "fs_L6" / "*.json"))]

    fig = plt.figure(figsize=(3.40, 3.85))
    fig.subplots_adjust(left=0.172, right=0.985, top=0.945, bottom=0.095)
    gs = fig.add_gridspec(2, 2, wspace=0.33, hspace=0.34, height_ratios=[1.22, 0.96])
    draw_l2_stack(
        fig, gs[0, 0], "a", ed_data, sse_d2, sse_d3,
        "E_per_face", r"$-E/N_p$", "Cv_per_face", r"$C_V/N_p$", show_legend=False,
    )
    draw_l2_stack(
        fig, gs[0, 1], "b", ed_data, sse_d2, sse_d3,
        "Bp_mean", r"$\langle B_p\rangle$", "sign_x_mean", r"$\langle(-1)^{x_e}\rangle$", show_legend=True,
    )
    ax_c = fig.add_subplot(gs[1, 0])
    ax_d = fig.add_subplot(gs[1, 1])
    draw_l4_panels(ax_c, ax_d, l4_rows, l6_rows)

    pdf_path, svg_path, png_path = save_figure(fig, "fig2_fullspace")
    print(f"Wrote {pdf_path}, {svg_path}, and {png_path}")


if __name__ == "__main__":
    main()
