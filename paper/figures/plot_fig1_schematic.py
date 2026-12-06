"""Generate Figure 1: Nature/Science-style schematic of sign-free TY regime and projected phase diagram."""

import json
import math

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyBboxPatch, Polygon
import numpy as np

from style import PALETTE, REPO_ROOT, add_panel_label, apply_prl_style, save_figure


def load_hc_plus():
    pb = REPO_ROOT / "code" / "ty_hpc" / "results" / "pillar_b_summary.json"
    if pb.exists():
        data = json.loads(pb.read_text(encoding="utf-8"))
        for rec in data.get("fits", {}).get("d=2", []):
            if rec.get("min_L") == 6 and rec.get("correction") is True:
                return rec["hc"], rec["hc_se"]
    sa = REPO_ROOT / "code" / "ising_ty" / "results" / "scaling_analysis.json"
    if sa.exists():
        data = json.loads(sa.read_text(encoding="utf-8"))
        return data["hc"]["value"], data["hc"]["se"]
    return 0.10478, 6e-5


def load_hc_minus():
    for path in (
        REPO_ROOT / "code" / "ty_hpc" / "results" / "pillar_a_xy_summary.json",
        REPO_ROOT / "code" / "ty_hpc" / "results" / "afm_scaling.json",
    ):
        if path.exists():
            data = json.loads(path.read_text(encoding="utf-8"))
            if "primary_fit" in data:
                return data["primary_fit"]["hc"], data["primary_fit"]["hc_se"]
            if "hc_minus" in data:
                return data["hc_minus"]["value"], data["hc_minus"]["se"]
    return None


def load_coarse_order_params():
    cdir = REPO_ROOT / "code" / "ty_hpc" / "results" / "pillar_a_clock"
    files = sorted(cdir.glob("coarse_*.json"))
    if not files:
        return None
    recs = [json.loads(p.read_text(encoding="utf-8")) for p in files]
    recs.sort(key=lambda r: r["h"])
    return recs


def hex_vertices(cx, cy, r=1.0):
    angles = [math.radians(60 * k + 30) for k in range(6)]
    return [(cx + r * math.cos(a), cy + r * math.sin(a)) for a in angles]


def draw_panel_a(ax):
    """Panel a: Airy 2610_schem-inspired diagram of FDLU < TQD < TY(A,chi,eps) and honeycomb sigma-loop."""
    ax.set_xlim(0.0, 10.0)
    ax.set_ylim(0.0, 10.0)
    ax.axis("off")

    # Outer muted gray region: generic non-Abelian (sign-problematic)
    bg_generic = FancyBboxPatch(
        (0.35, 0.35), 9.3, 9.2, boxstyle="round,pad=0.18,rounding_size=0.45",
        facecolor="#ECEFF4", edgecolor="#CBD5E1", linewidth=0.9, zorder=0,
    )
    ax.add_patch(bg_generic)
    ax.text(
        8.95, 1.05, "Generic non-Abelian\n(e.g. Fibonacci)",
        fontsize=6.8, style="italic", color="#64748B", ha="right", va="bottom", linespacing=1.22,
    )

    # Main glowing sky-blue sign-free TY region (inspired by fig_2610_schem-1.png)
    ty_box = FancyBboxPatch(
        (0.55, 2.35), 8.90, 7.0, boxstyle="round,pad=0.16,rounding_size=0.45",
        facecolor="#CDE8F6", edgecolor="#7CC4E8", linewidth=1.1, zorder=1,
    )
    ax.add_patch(ty_box)

    # Subtle pill tag top-left wide enough for full text
    tag_box = FancyBboxPatch(
        (0.85, 8.38), 6.55, 0.72, boxstyle="round,pad=0.06,rounding_size=0.25",
        facecolor="#B3DCF2", edgecolor="#7CC4E8", linewidth=0.7, zorder=2,
    )
    ax.add_patch(tag_box)
    ax.text(
        4.12, 8.74, r"Sign-free $\mathrm{TY}(A,\chi,\epsilon)$ trace ($d_\sigma=\sqrt{d}$)",
        fontsize=6.7, color="#0B4F6C", ha="center", va="center", fontweight="bold", zorder=3,
    )
    ax.text(
        0.95, 7.80, r"Finite $K_v, T$",
        fontsize=6.6, style="italic", color="#0B4F6C", ha="left", va="center", zorder=3,
    )

    # Nested sage-green region: Twisted Quantum Doubles (sqrt(d) in Z)
    tqd_box = FancyBboxPatch(
        (0.95, 2.65), 3.65, 3.30, boxstyle="round,pad=0.12,rounding_size=0.38",
        facecolor="#B7DEC9", edgecolor="#6AB691", linewidth=0.95, zorder=2,
    )
    ax.add_patch(tqd_box)
    ax.text(
        1.18, 5.65, r"Twisted QDs",
        fontsize=6.8, color="#115E46", ha="left", va="top", fontweight="bold", zorder=3,
    )
    ax.text(
        1.18, 5.05, r"$\sqrt{d}\in\mathbb{Z},\ \Phi_\omega\!\equiv\!+1$",
        fontsize=6.1, style="italic", color="#115E46", ha="left", va="top", zorder=3,
    )

    # Innermost warm amber region: FDLU-stoquastic (d=1)
    fdlu_box = FancyBboxPatch(
        (1.18, 2.88), 2.75, 1.25, boxstyle="round,pad=0.08,rounding_size=0.30",
        facecolor="#FCE5B6", edgecolor="#E6A947", linewidth=0.9, zorder=3,
    )
    ax.add_patch(fdlu_box)
    ax.text(
        2.55, 3.50, "FDLU ($d=1$)",
        fontsize=6.7, color="#8A4B08", ha="center", va="center", fontweight="bold", zorder=4,
    )

    # Delicate shaded honeycomb lattice in the upper-right of the TY box (fading ball-and-stick)
    r = 0.64
    dx = math.sqrt(3) * r
    dy = 1.5 * r
    cx0, cy0 = 7.05, 5.65
    centers = [
        (cx0, cy0),
        (cx0 - dx, cy0),
        (cx0 + dx, cy0),
        (cx0 - 0.5 * dx, cy0 + dy),
        (cx0 + 0.5 * dx, cy0 + dy),
        (cx0 - 0.5 * dx, cy0 - dy),
        (cx0 + 0.5 * dx, cy0 - dy),
    ]
    edge_dict = {}
    node_set = {}

    def qpt(pt):
        return (round(pt[0], 3), round(pt[1], 3))

    for cx, cy in centers:
        vs = hex_vertices(cx, cy, r)
        for i in range(6):
            p1, p2 = vs[i], vs[(i + 1) % 6]
            k1, k2 = qpt(p1), qpt(p2)
            node_set[k1] = p1
            node_set[k2] = p2
            ek = tuple(sorted([k1, k2]))
            edge_dict[ek] = (p1, p2)

    # Identify central hexagon sigma loop edges
    c_vs = hex_vertices(cx0, cy0, r)
    c_edges = set()
    for i in range(6):
        c_edges.add(tuple(sorted([qpt(c_vs[i]), qpt(c_vs[(i + 1) % 6])])))

    for ek, (p1, p2) in edge_dict.items():
        if ek in c_edges:
            ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color="#F9B4A4", lw=4.5, solid_capstyle="round", alpha=0.55, zorder=3)
            ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color=PALETTE["crimson"], lw=2.1, solid_capstyle="round", zorder=4)
        else:
            dist = math.hypot(0.5 * (p1[0] + p2[0]) - cx0, 0.5 * (p1[1] + p2[1]) - cy0)
            alpha = max(0.18, 0.85 - 0.25 * dist)
            ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color="#475569", lw=1.15, alpha=alpha, solid_capstyle="round", zorder=3)

    # Glossy vertex spheres matching fig_2610_schem-1.png
    c_nodes = {qpt(v) for v in c_vs}
    for nk, (vx, vy) in node_set.items():
        dist = math.hypot(vx - cx0, vy - cy0)
        alpha = max(0.25, 0.95 - 0.26 * dist)
        col = "#7C3AED" if nk in c_nodes else "#94A3B8"
        rad = 0.14 if nk in c_nodes else 0.10
        ax.add_patch(Circle((vx, vy), rad, facecolor=col, edgecolor="none", alpha=alpha, zorder=5))
        if nk in c_nodes:
            ax.add_patch(Circle((vx - 0.035, vy + 0.04), rad * 0.34, facecolor="#DDD6FE", edgecolor="none", alpha=0.85, zorder=6))

    ax.text(cx0, cy0, r"$T_p$" "\n" r"$\sigma$-loop", fontsize=6.1, color="#991B1B", ha="center", va="center", fontweight="bold", linespacing=1.08, zorder=6)
    ax.text(cx0 + 1.35, cy0 - 1.00, r"$a\in A$", fontsize=6.4, style="italic", color="#334155", ha="left", va="center", zorder=5)

    add_panel_label(ax, "a", x=-0.04, y=0.98)


def draw_panel_b(ax):
    """Panel b: Clean projected ground-state diagram (K_v > |h| - J/2) and L=12 order parameters."""
    hc_plus, hc_plus_se = load_hc_plus()
    hc_minus_info = load_hc_minus()
    has_hc_minus = hc_minus_info is not None
    hc_minus = hc_minus_info[0] if has_hc_minus else -0.303

    ax.set_xlim(-0.60, 0.40)
    ax.set_ylim(0.0, 1.0)
    ax.set_xticks([-0.6, -0.4, -0.2, 0.0, 0.2, 0.4])
    ax.set_yticks([0.11, 0.29])
    ax.set_yticklabels([r"$d=3$", r"$d=2$"], fontsize=7.8, fontweight="bold")
    ax.tick_params(axis="y", length=0, pad=4)
    ax.set_xlabel(r"$\sigma$-string tension $h/J$ ($K_v > |h|-J/2$)")

    y_split = 0.38
    ax.axvspan(-0.60, hc_minus, ymin=y_split, ymax=1.0, color="#FEF2D8", alpha=0.85, zorder=0)
    ax.axvspan(hc_minus, hc_plus, ymin=y_split, ymax=1.0, color="#DCF2EB", alpha=0.85, zorder=0)
    ax.axvspan(hc_plus, 0.40, ymin=y_split, ymax=1.0, color="#DCEFF7", alpha=0.85, zorder=0)

    ax.axvline(hc_minus, color=PALETTE["amber"], lw=1.15, ls="-" if has_hc_minus else "--", zorder=3)
    ax.axvline(hc_plus, color=PALETTE["blue"], lw=1.25, ls="-", zorder=3)

    # Measured L=12 order parameter points
    coarse = load_coarse_order_params()
    if coarse:
        y0, y_span = 0.395, 0.275
        left = [r for r in coarse if r["h"] <= 0.001]
        right = [r for r in coarse if r["h"] >= -0.001]
        hl = np.array([r["h"] for r in left])
        yl = y0 + y_span * 3.0 * np.array([r["mK2_w0"] for r in left])
        yel = y_span * 3.0 * np.array([r["mK2_w0_se"] for r in left])
        ax.errorbar(
            hl, yl, yerr=yel, fmt="-o", ms=2.6, lw=1.1, elinewidth=0.7,
            color=PALETTE["amber"], mfc="white", mec=PALETTE["amber"], mew=0.85, zorder=4,
        )
        hr = np.array([r["h"] for r in right])
        yr = y0 + y_span * np.array([r["M2_w0"] for r in right])
        yer = y_span * np.array([r["M2_w0_se"] for r in right])
        ax.errorbar(
            hr, yr, yerr=yer, fmt="-s", ms=2.5, lw=1.1, elinewidth=0.7,
            color=PALETTE["blue"], mfc="white", mec=PALETTE["blue"], mew=0.85, zorder=4,
        )

    ax.text(-0.57, 0.65, r"$3\langle |m_K|^2\rangle$", fontsize=6.7, color="#92400E", ha="left")
    ax.text(0.37, 0.71, r"$\langle m_{\mathrm{FM}}^2\rangle$", fontsize=6.7, color=PALETTE["blue"], ha="right")

    # Minimalist phase labels
    ax.text(0.5 * (-0.60 + hc_minus), 0.92, r"$\sqrt{3}\!\times\!\sqrt{3}$ Clock" "\n" r"$+\,\mathcal{D}(A)$",
            fontsize=7.0, fontweight="bold", color="#92400E", ha="center", va="top", linespacing=1.18)
    ax.text(0.5 * (hc_minus + hc_plus), 0.92, r"Non-Abelian" "\n" r"$\mathcal{Z}(\mathrm{TY})$",
            fontsize=7.2, fontweight="bold", color=PALETTE["teal"], ha="center", va="top", linespacing=1.18)
    ax.text(0.5 * (hc_plus + 0.40), 0.92, r"Abelian" "\n" r"$\mathcal{D}(A)$",
            fontsize=7.0, fontweight="bold", color=PALETTE["blue"], ha="center", va="top", linespacing=1.18)

    ax.text(hc_minus - 0.015, 0.72, r"$h_{c,-}$", fontsize=6.8, color="#92400E", ha="right", va="center", fontweight="bold")
    ax.text(hc_plus + 0.015, 0.72, r"$h_{c,+}$", fontsize=6.8, color=PALETTE["blue"], ha="left", va="center", fontweight="bold")

    # Fixed point marker
    ax.scatter([0.0], [0.43], marker="*", s=55, color=PALETTE["teal"], zorder=5, edgecolors="white", linewidths=0.4)
    ax.text(0.0, 0.47, r"$h=0$", fontsize=6.2, color=PALETTE["teal"], ha="center", va="bottom")

    # Lower d=2 vs d=3 comparison strips
    ax.axhline(y_split, color="#334155", lw=0.85, zorder=4)
    ax.axhline(0.19, color="#CBD5E1", lw=0.7, zorder=2)
    ax.axhspan(0.19, y_split, color="#F8FAFC", zorder=0)
    ax.axhspan(0.00, 0.19, color="#F1F5F9", zorder=0)

    # d=2 row
    ax.text(0.5 * (-0.60 + hc_minus), 0.285, r"$\mathcal{D}(\mathbb{Z}_2)$ SET, $\mathrm{GSD}=4$",
            fontsize=5.8, color="#92400E", ha="center", va="center")
    ax.text(0.5 * (hc_minus + hc_plus), 0.285, r"$\mathcal{Z}(\mathrm{Ising})$ ($\mathrm{GSD}=9$)",
            fontsize=6.0, color=PALETTE["teal"], ha="center", va="center", fontweight="bold")
    ax.text(0.5 * (hc_plus + 0.40), 0.285, r"TC $\mathcal{D}(\mathbb{Z}_2)$ ($\mathrm{GSD}=4$)",
            fontsize=5.8, color=PALETTE["blue"], ha="center", va="center")

    # d=3 row
    ax.text(0.5 * (-0.60 + hc_minus), 0.095, r"$\mathcal{D}(\mathbb{Z}_3)$ SET, $\mathrm{GSD}=9$",
            fontsize=5.8, color="#92400E", ha="center", va="center")
    ax.text(0.5 * (hc_minus + hc_plus), 0.095, r"$\mathcal{Z}(\mathrm{TY}(\mathbb{Z}_3))$ ($\mathrm{GSD}=15$)",
            fontsize=5.9, color=PALETTE["teal"], ha="center", va="center", fontweight="bold")
    ax.text(0.5 * (hc_plus + 0.40), 0.095, r"$\mathcal{D}(\mathbb{Z}_3)$ ($\mathrm{GSD}=9$)",
            fontsize=5.8, color=PALETTE["blue"], ha="center", va="center")

    add_panel_label(ax, "b", x=-0.12, y=0.98)


def main():
    apply_prl_style()
    fig = plt.figure(figsize=(7.05, 3.05))
    gs = fig.add_gridspec(1, 2, width_ratios=[0.98, 1.15], wspace=0.18)
    ax_a = fig.add_subplot(gs[0, 0])
    ax_b = fig.add_subplot(gs[0, 1])
    draw_panel_a(ax_a)
    draw_panel_b(ax_b)
    pdf_path, png_path = save_figure(fig, "fig1_schematic")
    print(f"Wrote {pdf_path} and {png_path}")


if __name__ == "__main__":
    main()
