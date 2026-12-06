"""Generate Figure 3: Single-column (3.40 in) XY (L=6..30) & Ising (L=6..24) criticality, clock, and reweighting."""

import collections
import csv
import glob
import json
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import PowerNorm
from matplotlib.lines import Line2D
import numpy as np
from scipy.ndimage import gaussian_filter

from style import (
    PALETTE,
    REPO_ROOT,
    add_panel_label,
    apply_prl_single_col_style,
    save_figure,
)


RESULTS_DIR = REPO_ROOT / "code" / "ty_hpc" / "results"

# 8-size progression for XY L=6..30 and 7-size subset for FM L=6..24
XY_SIZES = [6, 9, 12, 15, 18, 24, 27, 30]
XY_COLORS = ["#F28E43", "#E366A5", "#8B43D6", "#2B6DE5", "#0B84A5", "#157F6B", "#0F5132", "#111827"]
XY_MARKERS = ["o", "s", "D", "^", "v", "P", "<", "*"]

FM_SIZES = [6, 9, 12, 15, 18, 21, 24]
FM_COLORS = ["#F28E43", "#E366A5", "#8B43D6", "#2B6DE5", "#0B84A5", "#157F6B", "#111827"]
FM_MARKERS = ["o", "s", "D", "^", "v", "P", "*"]


def load_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def pool_obs(recs, key):
    """Equal-chain mean with inflated inter-chain SE matching analyze_results.py."""
    if len(recs) == 1:
        r0 = recs[0]
        return float(r0[key]), float(r0.get(key + "_se", 0.0))
    vals = np.array([r[key] for r in recs], dtype=float)
    ses = np.array([max(r.get(key + "_se", 0.0), 1e-30) for r in recs], dtype=float)
    mu_eq = float(np.mean(vals))
    se_eq = float(np.std(vals, ddof=1) / math.sqrt(len(vals)))
    se_within = math.sqrt(float(np.sum(ses ** 2))) / len(recs)
    w = 1.0 / (ses ** 2)
    mu_ivw = float(np.sum(w * vals) / np.sum(w))
    chi2 = float(np.sum(((vals - mu_ivw) / ses) ** 2))
    birge = math.sqrt(max(1.0, chi2 / (len(recs) - 1)))
    return mu_eq, max(se_eq, se_within * birge, se_within)


def load_clock_xy(pattern, preferred=("pillar_a_clock_ms",)):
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
        if rec["min_L"] == 6 and rec["max_L"] == 30 and rec["corr"]:
            return rec
    return xy_data["fits"][0]


def draw_panel_a(ax, xy_data, fit):
    """Panel a: Frustrated h < 0 clock Binder crossings U_K(L, h) for L=6..30."""
    pooled = xy_data["pooled"]
    hc = fit["hc"]

    ax.plot([hc, hc], [0.08, 0.48], color="#64748B", lw=0.75, ls="--", zorder=1)
    for L, col, mk in zip(XY_SIZES, XY_COLORS, XY_MARKERS):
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
            hs, u4, yerr=u4_se, fmt=f"-{mk}", ms=2.6 if mk != "*" else 3.2, lw=0.85, elinewidth=0.55,
            color=col, mfc="white", mec=col, mew=0.80, label=f"$L={L}$", zorder=3,
        )

    ax.set_xlim(-0.3215, -0.2905)
    ax.set_ylim(0.115, 0.465)
    ax.set_xticks([-0.32, -0.31, -0.30])
    ax.set_xticks([-0.315, -0.305, -0.295], minor=True)
    ax.set_yticks([0.15, 0.25, 0.35, 0.45])
    ax.set_xlabel(r"$h/J$", labelpad=2.0)
    ax.set_ylabel(r"$U_K$", labelpad=2.0)
    ax.legend(loc="lower left", ncol=2, frameon=False, fontsize=4.9,
              handlelength=0.80, columnspacing=0.36, labelspacing=0.14, borderpad=0.08)
    add_panel_label(ax, "a", x=0.00, y=1.03, fontsize=8.8)


def draw_panel_b(ax, xy_data, fit):
    """Panel b: (2+1)D XY collapse including L=6..30 and unbiased equal-scale clock insets."""
    pooled = xy_data["pooled"]
    hc = fit["hc"]
    nu = fit["nu"]
    b_corr = fit.get("b_corr", 0.0)
    omega = fit.get("omega", 0.789)

    ax.axvline(0.0, color="#64748B", lw=0.75, ls="--", zorder=1)
    for L, col, mk in zip(XY_SIZES, XY_COLORS, XY_MARKERS):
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
            x, u4, yerr=u4_se, fmt=mk, ms=2.6 if mk != "*" else 3.2, elinewidth=0.55,
            color=col, mfc="white", mec=col, mew=0.80, zorder=3,
        )

    ax.set_xlabel(r"$(h-h_{c\!-})L^{1/\nu_{\mathrm{XY}}}$", labelpad=2.0)
    ax.set_ylabel(r"$U_K - b_0 (L/12)^{-\omega}$" if b_corr else r"$U_K$", labelpad=1.5)
    ax.set_xlim(-1.12, 1.13)
    ax.set_ylim(0.11, 0.48)
    ax.set_xticks([-1, 0, 1])
    ax.set_xticks([-0.5, 0.5], minor=True)
    ax.set_yticks([0.15, 0.25, 0.35, 0.45])

    # Equal-range, equal-smoothing, shared-density-norm clock insets (393,216 samples each)
    x_c, y_c = load_clock_xy("clock_L15_hc_*.csv", preferred=("pillar_a_clock_ms",))
    x_o, y_o = load_clock_xy("clock_L15_hm050_*.csv", preferred=("pillar_a_clock_ms",))
    rmax = 0.54
    bins = 63
    sigma = 1.35

    def smooth_density(xs, ys):
        h2, _, _ = np.histogram2d(xs, ys, bins=bins, range=[[-rmax, rmax], [-rmax, rmax]])
        hs = gaussian_filter(h2.T, sigma=sigma)
        return hs / max(float(hs.sum()), 1e-12)

    d_c = smooth_density(x_c, y_c) if len(x_c) else np.zeros((bins, bins))
    d_o = smooth_density(x_o, y_o) if len(x_o) else np.zeros((bins, bins))
    shared_vmax = max(float(d_c.max()), float(d_o.max()), 1e-12)

    for pos, dens, lbl, cmap in [
        ([0.53, 0.57, 0.21, 0.295], d_c, r"$h_{c\!-}$", "Blues"),
        ([0.765, 0.57, 0.21, 0.295], d_o, r"$-0.50$", "YlOrBr"),
    ]:
        ins = ax.inset_axes(pos)
        ins.imshow(
            dens, origin="lower", extent=[-rmax, rmax, -rmax, rmax],
            cmap=cmap, norm=PowerNorm(gamma=1.0, vmin=0.0, vmax=shared_vmax),
            interpolation="bilinear", aspect="equal",
        )
        if lbl != r"$h_{c\!-}$":
            for k in range(6):
                th = np.deg2rad(30 + 60 * k)
                ins.plot([0.28 * rmax * np.cos(th), 0.92 * rmax * np.cos(th)],
                         [0.28 * rmax * np.sin(th), 0.92 * rmax * np.sin(th)],
                         color="#92400E", lw=0.45, ls=":", alpha=0.55)
        ins.set_xticks([])
        ins.set_yticks([])
        ins.set_title(lbl, fontsize=5.8, pad=1.5)
        for sp in ins.spines.values():
            sp.set_linewidth(0.55)
            sp.set_edgecolor("#475569")

    add_panel_label(ax, "b", x=0.00, y=1.03, fontsize=8.8)


def draw_panel_c(ax, pb_summary):
    """Panel c: Ferromagnetic h > 0 Binder crossings (d=2 solid vs d=3 open, L=6..24) & collapse inset."""
    paths = sorted(glob.glob(str(RESULTS_DIR / "pillar_b" / "*.json"))) + sorted(
        glob.glob(str(RESULTS_DIR / "overnight" / "fm24" / "*.json"))
    )
    raw = [load_json(p) for p in paths]
    grp = collections.defaultdict(list)
    for r in raw:
        grp[(r["d"], r["L"], round(r["h"], 6))].append(r)

    pooled_fm = {}
    for (d, L, h), recs in grp.items():
        u4, u4_se = pool_obs(recs, "U4_FM_w0")
        pooled_fm.setdefault((d, L), []).append({"h": h, "U4": u4, "U4_se": u4_se})
    for k in pooled_fm:
        pooled_fm[k].sort(key=lambda x: x["h"])

    fit2 = next(r for r in pb_summary["fits"]["d=2"] if r["min_L"] == 6 and r["max_L"] == 24 and r["correction"])
    hc = fit2["hc"]
    nu = fit2["nu"]

    ax.plot([hc, hc], [0.08, 0.48], color="#64748B", lw=0.75, ls="--", zorder=1)
    for d, ls, mfc_solid in [(3, ":", False), (2, "-", True)]:
        for L, col, mk in zip(FM_SIZES, FM_COLORS, FM_MARKERS):
            pts = [r for r in pooled_fm.get((d, L), []) if 0.1030 <= r["h"] <= 0.1066]
            if not pts:
                continue
            hs = np.array([r["h"] for r in pts])
            u4 = np.array([r["U4"] for r in pts])
            u4_se = np.array([r["U4_se"] for r in pts])
            lbl = f"$L={L}$" if d == 2 else None
            ms = (2.0 if mk != "*" else 2.8) if d == 2 else (3.6 if mk != "*" else 4.2)
            ax.errorbar(
                hs, u4, yerr=u4_se, fmt=f"{ls}{mk}", ms=ms,
                lw=0.82 if d == 2 else 0.68, elinewidth=0.52,
                color=col, mfc=col if mfc_solid else "white", mec=col, mew=0.78, label=lbl,
                alpha=0.96 if d == 2 else 0.85, zorder=3 if d == 2 else 2,
            )

    ax.set_xlim(0.1029, 0.1066)
    ax.set_ylim(0.08, 0.78)
    ax.set_xticks([0.103, 0.105])
    ax.set_xticks([0.104, 0.106], minor=True)
    ax.set_yticks([0.2, 0.4, 0.6])
    ax.set_xlabel(r"$h/J$", labelpad=2.0)
    ax.set_ylabel(r"$U_{\mathrm{FM}}$", labelpad=2.0)

    dim_handles = [
        Line2D([0], [0], color="#334155", lw=0.85, ls="-", marker="o", ms=2.5, mfc="#334155", label=r"$d=2$"),
        Line2D([0], [0], color="#334155", lw=0.75, ls=":", marker="o", ms=3.5, mfc="white", mew=0.80, label=r"$d=3$"),
    ]
    dim_leg = ax.legend(handles=dim_handles, loc="upper right", bbox_to_anchor=(0.99, 0.98),
                        frameon=False, fontsize=5.2, handlelength=1.05, labelspacing=0.16, borderpad=0.1)
    ax.add_artist(dim_leg)
    size_handles = [
        Line2D([0], [0], color=col, lw=0.85, marker=mk, ms=2.2 if mk != "*" else 3.0, mfc=col, label=f"$L={L}$")
        for L, col, mk in zip(FM_SIZES, FM_COLORS, FM_MARKERS)
    ]
    ax.legend(handles=size_handles, loc="lower right", bbox_to_anchor=(0.99, 0.01), ncol=2, frameon=False, fontsize=4.8,
              handlelength=0.75, columnspacing=0.34, labelspacing=0.13, borderpad=0.06)

    ins = ax.inset_axes([0.13, 0.60, 0.47, 0.35])
    for d, mfc_solid in [(3, False), (2, True)]:
        for L, col, mk in zip(FM_SIZES, FM_COLORS, FM_MARKERS):
            pts = [r for r in pooled_fm.get((d, L), []) if 0.1038 <= r["h"] <= 0.1062]
            if not pts:
                continue
            hs = np.array([r["h"] for r in pts])
            x = 100.0 * (hs - hc) * (L ** (1.0 / nu))
            u4 = np.array([r["U4"] for r in pts])
            ms_i = (1.6 if mk != "*" else 2.2) if d == 2 else (2.5 if mk != "*" else 3.0)
            ins.plot(x, u4, mk, ms=ms_i, color=col,
                     mfc=col if mfc_solid else "white", mec=col, mew=0.58, zorder=3 if d == 2 else 2)
    ins.axvline(0.0, color="#64748B", lw=0.55, ls=":")
    ins.set_ylim(0.20, 0.56)
    ins.set_xticks([0, 10])
    ins.set_yticks([0.3, 0.5])
    ins.set_xlabel(r"$10^2(h-h_{c\!+})L^{1/\nu}$", fontsize=5.1, labelpad=0.8)
    ins.tick_params(labelsize=5.2, length=2.0, pad=1.2)
    add_panel_label(ax, "c", x=0.00, y=1.03, fontsize=8.8)


def draw_panel_d(ax, pt_summary, pb_summary, xy_fit):
    """Panel d: Winding fraction P(w!=0) for d=2 vs d=3 against exact reweighting."""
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

    hc_plus = next(r for r in pb_summary["fits"]["d=2"] if r["min_L"] == 6 and r["max_L"] == 24 and r["correction"])["hc"]
    ax.axvline(xy_fit["hc"], color="#94A3B8", lw=0.75, ls="--", zorder=1)
    ax.axvline(hc_plus, color="#94A3B8", lw=0.75, ls="--", zorder=1)
    ax.axhline(2.0 / 3.0, color=PALETTE["blue"], lw=0.70, ls=":", alpha=0.80)
    ax.axhline(3.0 / 5.0, color=PALETTE["crimson"], lw=0.70, ls=":", alpha=0.80)

    ax.text(-0.08, 0.688, r"$2/3$", fontsize=5.7, color=PALETTE["blue"], ha="center", va="bottom")
    ax.text(-0.08, 0.542, r"$3/5$", fontsize=5.7, color=PALETTE["crimson"], ha="center", va="top")
    ax.text(xy_fit["hc"] + 0.014, 0.725, r"$h_{c\!-}$", fontsize=5.4, color="#475569", ha="left", va="center")
    ax.text(hc_plus - 0.012, 0.725, r"$h_{c\!+}$", fontsize=5.4, color="#475569", ha="right", va="center")

    ax.errorbar(hs2, p2_w, yerr=p2_w_se, fmt="o", ms=2.6, elinewidth=0.60, color=PALETTE["blue"],
                label=r"$d=2$ ($P_2$)", zorder=3)
    ax.plot(hs2, pred_p3, "-", lw=1.05, color="#111827",
            label=r"Eq. (5) from $P_2$", zorder=4)
    ax.errorbar(hs3, p3_w, yerr=p3_w_se, fmt="D", ms=2.4, elinewidth=0.60, color=PALETTE["crimson"],
                mfc="white", mew=0.85, label=r"$d=3$ ($P_3$)", zorder=5)

    ax.set_xlim(-0.45, 0.17)
    ax.set_ylim(-0.04, 0.78)
    ax.set_xticks([-0.4, -0.2, 0.0])
    ax.set_xticks([-0.3, -0.1, 0.1], minor=True)
    ax.set_yticks([0.0, 0.2, 0.4, 0.6])
    ax.set_xlabel(r"$h/J$", labelpad=2.0)
    ax.set_ylabel(r"$P(w\neq 0)$", labelpad=2.0)
    ax.legend(loc="lower left", bbox_to_anchor=(0.35, 0.06), frameon=False, fontsize=4.8,
              handlelength=0.80, labelspacing=0.22, borderpad=0.05)
    add_panel_label(ax, "d", x=0.00, y=1.03, fontsize=8.8)


def main():
    apply_prl_single_col_style()
    xy_data = load_json(RESULTS_DIR / "pillar_a_xy_summary.json")
    pt_summary = load_json(RESULTS_DIR / "pillar_a_pt_summary.json")
    pb_summary = load_json(RESULTS_DIR / "pillar_b_summary.json")
    fit = pick_primary_xy_fit(xy_data)

    fig, axes = plt.subplots(2, 2, figsize=(3.40, 4.25), gridspec_kw={"wspace": 0.31, "hspace": 0.36})
    fig.subplots_adjust(left=0.150, right=0.985, top=0.945, bottom=0.095)
    draw_panel_a(axes[0, 0], xy_data, fit)
    draw_panel_b(axes[0, 1], xy_data, fit)
    draw_panel_c(axes[1, 0], pb_summary)
    draw_panel_d(axes[1, 1], pt_summary, pb_summary, fit)

    pdf_path, svg_path, png_path = save_figure(fig, "fig3_transitions")
    print(f"Wrote {pdf_path}, {svg_path}, and {png_path}")


if __name__ == "__main__":
    main()
