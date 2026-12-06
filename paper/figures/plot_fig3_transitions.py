"""Generate Figure 3: Frustrated XY & Ising transitions, U(1)->Z6 clock, and d=2->d=3 twist reweighting."""

import csv
import glob
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from style import (
    PALETTE,
    REPO_ROOT,
    SIZE_COLORS,
    SIZE_MARKERS,
    add_panel_label,
    apply_prl_style,
    save_figure,
)


RESULTS_DIR = REPO_ROOT / "code" / "ty_hpc" / "results"


def load_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def load_clock_xy(pattern, preferred=("pillar_a_clock_z6", "pillar_a_clock_ms", "pillar_a_clock")):
    xs, ys = [], []
    for folder in preferred:
        for p in sorted(glob.glob(str(RESULTS_DIR / folder / pattern))):
            with open(p, "r", encoding="utf-8") as fh:
                for row in csv.DictReader(fh):
                    xs.append(float(row["Re_mK"]))
                    ys.append(float(row["Im_mK"]))
        if xs:
            break
    return np.array(xs, dtype=float), np.array(ys, dtype=float)


def pick_primary_xy_fit(xy_data):
    if "primary_fit" in xy_data:
        return xy_data["primary_fit"]
    for rec in xy_data.get("fits", []):
        if rec["min_L"] == 9 and rec["max_L"] == 24 and rec["corr"]:
            return rec
    return xy_data["fits"][0]


def draw_panel_a(ax, xy_data, fit):
    """Panel a: Frustrated h < 0 clock Binder crossings U_K(L, h)."""
    pooled = xy_data["pooled"]
    hc = fit["hc"]
    Ls = [6, 9, 12, 15, 18, 24]

    ax.axvline(hc, color="#64748B", lw=0.85, ls="--", zorder=1)
    for L, col, mk in zip(Ls, SIZE_COLORS, SIZE_MARKERS):
        pts = sorted(
            [r for r in pooled if r["L"] == L and -0.321 <= r["h"] <= -0.290],
            key=lambda r: r["h"],
        )
        if not pts:
            continue
        hs = np.array([r["h"] for r in pts])
        u4 = np.array([r["U4"] for r in pts])
        u4_se = np.array([r["U4_se"] for r in pts])
        ax.errorbar(
            hs, u4, yerr=u4_se, fmt=f"-{mk}", ms=3.5, lw=1.05, elinewidth=0.75,
            color=col, mfc="white", mec=col, mew=1.05, label=f"$L={L}$", zorder=3,
        )

    ax.set_xlim(-0.3215, -0.2905)
    ax.set_ylim(0.14, 0.465)
    ax.set_xlabel(r"$h/J$")
    ax.set_ylabel(r"$U_K$")
    ax.legend(loc="lower left", ncol=2, frameon=False, fontsize=6.6, handlelength=1.2, columnspacing=0.8)
    add_panel_label(ax, "a")


def draw_panel_b(ax, xy_data, fit):
    """Panel b: (2+1)D XY scaling collapse with emergent U(1) vs Z6 clock inset."""
    from matplotlib.colors import PowerNorm
    from scipy.ndimage import gaussian_filter

    pooled = xy_data["pooled"]
    hc = fit["hc"]
    nu = fit["nu"]
    b_corr = fit.get("b_corr", 0.0)
    omega = fit.get("omega", 0.789)
    Ls = [9, 12, 15, 18, 24]

    ax.axvline(0.0, color="#64748B", lw=0.8, ls="--", zorder=1)
    for L, col, mk in zip(Ls, SIZE_COLORS[1:], SIZE_MARKERS[1:]):
        pts = sorted(
            [r for r in pooled if r["L"] == L and -0.313 <= r["h"] <= -0.295],
            key=lambda r: r["h"],
        )
        if not pts:
            continue
        hs = np.array([r["h"] for r in pts])
        x = (hs - hc) * (L ** (1.0 / nu))
        shift = b_corr * ((L / 12.0) ** (-omega)) if b_corr else 0.0
        u4 = np.array([r["U4"] for r in pts]) - shift
        u4_se = np.array([r["U4_se"] for r in pts])
        ax.errorbar(
            x, u4, yerr=u4_se, fmt=mk, ms=3.5, elinewidth=0.7,
            color=col, mfc="white", mec=col, mew=1.05, label=f"$L={L}$", zorder=3,
        )

    ax.set_xlabel(r"$(h-h_{c,-})L^{1/\nu_{\mathrm{XY}}}$")
    ax.set_ylabel(r"$U_K - b_0 (L/12)^{-\omega}$" if b_corr else r"$U_K$")
    ax.set_xlim(-1.20, 1.05)
    ax.set_ylim(0.11, 0.48)
    ax.legend(loc="lower left", frameon=False, fontsize=6.4, handlelength=1.0)

    # Dual clock insets strictly right of x=0 dashed line with generous top margin
    x_c, y_c = load_clock_xy("clock_L15_hc_*.csv", preferred=("pillar_a_clock_ms",))
    x_o, y_o = load_clock_xy("clock_L15_hm050_*.csv", preferred=("pillar_a_clock_ms",))
    lbl_o = r"$-0.50$"
    for pos, xs, ys, lbl, cmap, rmax, gam in [
        ([0.57, 0.56, 0.19, 0.28], x_c, y_c, r"$h_{c,-}$", "Blues", 0.44, 1.4),
        ([0.79, 0.56, 0.19, 0.28], x_o, y_o, lbl_o, "YlOrBr", 0.58, 2.2),
    ]:
        ins = ax.inset_axes(pos)
        if len(xs) > 0:
            h2, _, _ = np.histogram2d(xs, ys, bins=61, range=[[-rmax, rmax], [-rmax, rmax]])
            h2s = gaussian_filter(h2.T, sigma=1.35)
            h2s = h2s / max(h2s.max(), 1e-12)
            ins.imshow(
                h2s, origin="lower", extent=[-rmax, rmax, -rmax, rmax],
                cmap=cmap, norm=PowerNorm(gamma=gam, vmin=0.0, vmax=1.0),
                interpolation="bilinear", aspect="equal",
            )
            if lbl != r"$h_{c,-}$":
                for k in range(6):
                    th = np.deg2rad(30 + 60 * k)
                    ins.plot([0.28 * rmax * np.cos(th), 0.92 * rmax * np.cos(th)],
                             [0.28 * rmax * np.sin(th), 0.92 * rmax * np.sin(th)],
                             color="#92400E", lw=0.45, ls=":", alpha=0.55)
        ins.set_xticks([])
        ins.set_yticks([])
        ins.set_title(lbl, fontsize=6.3, pad=1.8)
        for sp in ins.spines.values():
            sp.set_linewidth(0.6)
            sp.set_edgecolor("#475569")

    add_panel_label(ax, "b")


def draw_panel_c(ax, pb_summary):
    """Panel c: Positive-field 3D Ising Binder crossings (d=2 solid vs d=3 open) & collapse inset."""
    rows = [load_json(p) for p in glob.glob(str(RESULTS_DIR / "pillar_b" / "*.json"))]
    fit2 = next(r for r in pb_summary["fits"]["d=2"] if r["min_L"] == 6 and r["correction"])
    hc = fit2["hc"]
    nu = fit2["nu"]
    Ls = [6, 9, 12, 15, 18]

    ax.axvline(hc, color="#64748B", lw=0.85, ls="--", zorder=1)
    for d, ls, mfc_solid in [(2, "-", True), (3, ":", False)]:
        for L, col, mk in zip(Ls, SIZE_COLORS, SIZE_MARKERS):
            pts = sorted(
                [r for r in rows if r["d"] == d and r["L"] == L and 0.1030 <= r["h"] <= 0.1066],
                key=lambda r: r["h"],
            )
            if not pts:
                continue
            hs = np.array([r["h"] for r in pts])
            u4 = np.array([r["U4_FM_w0"] for r in pts])
            u4_se = np.array([r["U4_FM_w0_se"] for r in pts])
            lbl = f"$L={L}$" if d == 2 else None
            ax.errorbar(
                hs, u4, yerr=u4_se, fmt=f"{ls}{mk}", ms=3.2 if d == 2 else 3.6, lw=1.0, elinewidth=0.65,
                color=col, mfc=col if mfc_solid else "white", mec=col, mew=0.95, label=lbl,
                alpha=0.95 if d == 2 else 0.78, zorder=3 if d == 2 else 2,
            )

    ax.set_xlim(0.1029, 0.1066)
    ax.set_ylim(0.13, 0.70)
    ax.set_xlabel(r"$h/J$")
    ax.set_ylabel(r"$U_{\mathrm{FM}}$")
    ax.legend(loc="lower right", ncol=2, frameon=False, fontsize=6.5, handlelength=1.1, columnspacing=0.6)

    # Compact d=2 & d=3 collapse inset strictly clear of L=6 line
    ins = ax.inset_axes([0.14, 0.58, 0.43, 0.36])
    for d, mfc_solid in [(2, True), (3, False)]:
        for L, col, mk in zip(Ls, SIZE_COLORS, SIZE_MARKERS):
            pts = [r for r in rows if r["d"] == d and r["L"] == L and 0.1038 <= r["h"] <= 0.1062]
            if not pts:
                continue
            hs = np.array([r["h"] for r in pts])
            x = 100.0 * (hs - hc) * (L ** (1.0 / nu))
            u4 = np.array([r["U4_FM_w0"] for r in pts])
            ins.plot(x, u4, mk, ms=2.2, color=col, mfc=col if mfc_solid else "white", mec=col, mew=0.7)
    ins.axvline(0.0, color="#64748B", lw=0.6, ls=":")
    ins.set_ylim(0.21, 0.54)
    ins.set_xlabel(r"$10^2(h-h_{c,+})L^{1/\nu}$", fontsize=5.6, labelpad=0.6)
    ins.tick_params(labelsize=5.6, length=2.2, pad=1.5)
    add_panel_label(ax, "c")


def draw_panel_d(ax, pt_summary, pb_summary, xy_fit):
    """Panel d: Winding fraction P(w!=0) for d=2 vs d=3 against exact reweighting prediction."""
    L_show = 9
    a_recs = [r for r in pt_summary["records"] if r["L"] == L_show]
    b_rows = [load_json(p) for p in glob.glob(str(RESULTS_DIR / "pillar_b" / "*.json"))]
    b_recs = [r for r in b_rows if r["L"] == L_show]
    c_recs = [load_json(p) for p in glob.glob(str(RESULTS_DIR / "pillar_a_clock" / "ptbridge_*.json"))]
    c_recs = [r for r in c_recs if r["L"] == L_show]

    by_dh = {}
    for r in a_recs + b_recs + c_recs:
        by_dh[(r["d"], round(r["h"], 4))] = r

    hs2 = sorted(h for (d, h) in by_dh if d == 2)
    p2_w = np.array([by_dh[(2, h)]["P_w_nonzero"] for h in hs2])
    p2_w_se = np.array([by_dh[(2, h)]["P_w_nonzero_se"] for h in hs2])
    p2_000 = np.array([by_dh[(2, h)]["P_w00"] * (1.0 - by_dh[(2, h)]["P_t1_given_w0"]) for h in hs2])
    pred_p3 = p2_w / (1.0 + 0.5 * p2_000)

    hs3 = sorted(h for (d, h) in by_dh if d == 3)
    p3_w = np.array([by_dh[(3, h)]["P_w_nonzero"] for h in hs3])
    p3_w_se = np.array([by_dh[(3, h)]["P_w_nonzero_se"] for h in hs3])

    hc_plus = next(r for r in pb_summary["fits"]["d=2"] if r["min_L"] == 6 and r["correction"])["hc"]
    ax.axvline(xy_fit["hc"], color="#94A3B8", lw=0.8, ls="--", zorder=1)
    ax.axvline(hc_plus, color="#94A3B8", lw=0.8, ls="--", zorder=1)
    ax.axhline(2.0 / 3.0, color=PALETTE["blue"], lw=0.75, ls=":", alpha=0.8)
    ax.axhline(3.0 / 5.0, color=PALETTE["crimson"], lw=0.75, ls=":", alpha=0.8)
    ax.text(0.0, 0.695, r"$2/3$", fontsize=6.5, color=PALETTE["blue"], ha="center", va="bottom")
    ax.text(0.0, 0.545, r"$3/5$", fontsize=6.5, color=PALETTE["crimson"], ha="center", va="top")

    ax.errorbar(hs2, p2_w, yerr=p2_w_se, fmt="o", ms=3.6, elinewidth=0.7, color=PALETTE["blue"],
                label=r"$d=2$ ($P_2$)", zorder=3)
    ax.plot(hs2, pred_p3, "-", lw=1.25, color="#111827",
            label=r"$\frac{P_2}{1 + P_2(0,0,0)/2}$", zorder=4)
    ax.errorbar(hs3, p3_w, yerr=p3_w_se, fmt="D", ms=3.3, elinewidth=0.7, color=PALETTE["crimson"],
                mfc="white", mew=1.05, label=r"$d=3$ ($P_3$)", zorder=5)

    ax.set_xlim(-0.45, 0.17)
    ax.set_ylim(-0.04, 0.77)
    ax.set_xlabel(r"$h/J$")
    ax.set_ylabel(r"$P(w\neq 0)$")
    # Legend strictly in wide-open center whitespace h in [-0.24, +0.06], y in [0.04, 0.48]
    ax.legend(loc="center", bbox_to_anchor=(0.48, 0.30), frameon=False, fontsize=6.4, handlelength=1.2, labelspacing=0.35)
    add_panel_label(ax, "d")


def main():
    apply_prl_style()
    xy_data = load_json(RESULTS_DIR / "pillar_a_xy_summary.json")
    pt_summary = load_json(RESULTS_DIR / "pillar_a_pt_summary.json")
    pb_summary = load_json(RESULTS_DIR / "pillar_b_summary.json")
    fit = pick_primary_xy_fit(xy_data)

    fig, axes = plt.subplots(2, 2, figsize=(7.05, 4.95), gridspec_kw={"wspace": 0.25, "hspace": 0.28})
    draw_panel_a(axes[0, 0], xy_data, fit)
    draw_panel_b(axes[0, 1], xy_data, fit)
    draw_panel_c(axes[1, 0], pb_summary)
    draw_panel_d(axes[1, 1], pt_summary, pb_summary, fit)

    pdf_path, svg_path, png_path = save_figure(fig, "fig3_transitions")
    print(f"Wrote {pdf_path}, {svg_path}, and {png_path}")


if __name__ == "__main__":
    main()
