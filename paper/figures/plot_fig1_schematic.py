"""Generate Figure 1: Sleek 3-panel Nature/Nature Physics overview of TY trace, landscape, and phases."""

import json
import math

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch, Polygon
import numpy as np

from style import PALETTE, REPO_ROOT, add_panel_label, apply_prl_style, save_figure


def load_hc_plus():
    pb = REPO_ROOT / "code" / "ty_hpc" / "results" / "pillar_b_summary.json"
    if pb.exists():
        data = json.loads(pb.read_text(encoding="utf-8"))
        for rec in data.get("fits", {}).get("d=2", []):
            if rec.get("min_L") == 6 and rec.get("correction") is True:
                return rec["hc"], rec["hc_se"]
    return 0.10478, 6e-5


def load_hc_minus():
    path = REPO_ROOT / "code" / "ty_hpc" / "results" / "pillar_a_xy_summary.json"
    if path.exists():
        data = json.loads(path.read_text(encoding="utf-8"))
        if "primary_fit" in data:
            return data["primary_fit"]["hc"], data["primary_fit"]["hc_se"]
    return -0.30251, 5.4e-4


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


def iso(x, y, z=0.0):
    """Project 2D plane coordinates (x, y) tilted into sleek 2.5D isometric view at elevation z."""
    X = 0.88 * x + 0.34 * y
    Y = -0.18 * x + 0.42 * y + z
    return X, Y


def draw_shaded_sphere(ax, cx, cy, r, base_col, hi_col, rim_col="#1E293B", zorder=10):
    """Draw a glossy 3D-shaded sphere with subtle shadow, core gradient ring, and specular highlight."""
    ax.add_patch(Circle((cx + 0.03, cy - 0.04), r * 1.05, facecolor="#0F172A", edgecolor="none", alpha=0.14, zorder=zorder))
    ax.add_patch(Circle((cx, cy), r, facecolor=base_col, edgecolor=rim_col, lw=0.6, zorder=zorder + 1))
    ax.add_patch(Circle((cx - 0.18 * r, cy + 0.18 * r), r * 0.58, facecolor=hi_col, edgecolor="none", alpha=0.55, zorder=zorder + 2))
    ax.add_patch(Circle((cx - 0.32 * r, cy + 0.34 * r), r * 0.22, facecolor="white", edgecolor="none", alpha=0.85, zorder=zorder + 3))


def draw_panel_a(ax):
    """Panel a: 2.5D Isometric Partial-Trace Mechanism (Honeycomb TY -> Tr_A -> Dual SSE spins)."""
    ax.set_xlim(-3.05, 3.05)
    ax.set_ylim(-3.35, 3.35)
    ax.set_aspect("equal")
    ax.set_anchor("N")
    ax.axis("off")

    z_top = 1.48
    z_bot = -1.42

    r = 0.86
    dx = math.sqrt(3) * r
    dy = 1.5 * r
    centers_2d = [
        (0.0, 0.0),
        (dx, 0.0),
        (-dx, 0.0),
        (0.5 * dx, dy),
        (-0.5 * dx, dy),
        (0.5 * dx, -dy),
        (-0.5 * dx, -dy),
    ]

    # --- 1. Bottom Isometric Dual Triangular Lattice Layer (positive SSE spin plane) ---
    tile_corners = [(-2.35, -2.05), (2.35, -2.05), (2.35, 2.05), (-2.35, 2.05)]
    bot_poly = Polygon([iso(px, py, z_bot) for px, py in tile_corners],
                       facecolor="#FBF8F3", edgecolor="#CBD5E1", lw=0.95, alpha=0.96, zorder=1)
    ax.add_patch(bot_poly)

    # Dual triangular bonds connecting neighboring hexagon centers
    dual_edges = []
    for i in range(len(centers_2d)):
        for j in range(i + 1, len(centers_2d)):
            if math.hypot(centers_2d[i][0] - centers_2d[j][0], centers_2d[i][1] - centers_2d[j][1]) < 1.82 * r:
                dual_edges.append((i, j))

    # Central hexagon domain wall projected onto bottom plane (exact dual cut of center->outer bonds)
    c_hex = hex_vertices(0.0, 0.0, r)
    c_hex_bot = [iso(vx, vy, z_bot) for vx, vy in c_hex]
    ax.add_patch(Polygon(c_hex_bot, facecolor="#DBEAFE", edgecolor="none", alpha=0.62, zorder=2))

    for i, j in dual_edges:
        p1 = iso(*centers_2d[i], z_bot)
        p2 = iso(*centers_2d[j], z_bot)
        is_cut = (i == 0 or j == 0)
        ax.plot([p1[0], p2[0]], [p1[1], p2[1]],
                color="#94A3B8" if not is_cut else "#64748B",
                lw=0.85, ls="--" if is_cut else "-", alpha=0.75, zorder=3)

    # Projected glowing sigma domain wall on bottom plane
    loop_bx = [p[0] for p in c_hex_bot] + [c_hex_bot[0][0]]
    loop_by = [p[1] for p in c_hex_bot] + [c_hex_bot[0][1]]
    ax.plot(loop_bx, loop_by, color="#FCA5A5", lw=4.2, alpha=0.55, solid_joinstyle="round", zorder=4)
    ax.plot(loop_bx, loop_by, color=PALETTE["crimson"], lw=1.65, ls="-", solid_joinstyle="round", zorder=5)

    # Dual spin spheres: center spin UP (sapphire), 6 outer spins DOWN (coral-amber)
    for idx, (cx, cy) in enumerate(centers_2d):
        sx, sy = iso(cx, cy, z_bot)
        if idx == 0:
            draw_shaded_sphere(ax, sx, sy, 0.22, "#1D4E89", "#60A5FA", rim_col="#0F2D52", zorder=6)
        else:
            draw_shaded_sphere(ax, sx, sy, 0.18, "#D96B43", "#FDBA74", rim_col="#7C2D12", zorder=6)

    ax.text(-2.75, -2.62, r"Dual SSE ($w>0$)", fontsize=6.4, color="#334155", ha="left", va="top", fontweight="bold")
    ax.text(1.55, -2.72, r"$s_i s_j = (-1)^{x_e}$", fontsize=6.2, color="#475569", ha="center", va="top")

    # --- 2. Translucent Vertical Projection Veil labeled Tr_A ---
    for k in range(6):
        xt, yt = iso(c_hex[k][0], c_hex[k][1], z_top)
        xb, yb = iso(c_hex[k][0], c_hex[k][1], z_bot)
        k2 = (k + 1) % 6
        xt2, yt2 = iso(c_hex[k2][0], c_hex[k2][1], z_top)
        xb2, yb2 = iso(c_hex[k2][0], c_hex[k2][1], z_bot)
        if k in (3, 4, 5):  # front faces of the prism
            ax.add_patch(Polygon([(xt, yt), (xt2, yt2), (xb2, yb2), (xb, yb)],
                                 facecolor="#BAE6FD", edgecolor="none", alpha=0.20, zorder=7))
        ax.plot([xt, xb], [yt, yb], color="#38BDF8", lw=0.75, ls=":", alpha=0.72, zorder=7)

    # Clean floating Tr_A projection arrow + pill above both glass planes
    arr = FancyArrowPatch((0.0, 0.56), (0.0, -0.48), arrowstyle="-|>,head_width=3.2,head_length=4.5",
                          lw=1.45, color="#0B6884", zorder=20)
    ax.add_patch(arr)
    ax.text(0.42, 0.04, r"$\mathrm{Tr}_A$", fontsize=8.0, color="#0B4F6C", fontweight="bold",
            ha="left", va="center", zorder=21,
            bbox=dict(boxstyle="round,pad=0.18", fc="#E0F2FE", ec="#7DD3FC", lw=0.8, alpha=0.96))

    # --- 3. Top Isometric Layer: Honeycomb String-Net with a in A & sigma loop ---
    top_poly = Polygon([iso(px, py, z_top) for px, py in tile_corners],
                       facecolor="#E8F6FC", edgecolor="#7DD3FC", lw=0.95, alpha=0.88, zorder=13)
    ax.add_patch(top_poly)

    # Collect honeycomb edges cleanly
    def qpt(pt):
        return (round(pt[0], 3), round(pt[1], 3))

    edge_map = {}
    node_map = {}
    c_edge_keys = set()
    for i in range(6):
        c_edge_keys.add(tuple(sorted([qpt(c_hex[i]), qpt(c_hex[(i + 1) % 6])])))

    for cx, cy in centers_2d:
        vs = hex_vertices(cx, cy, r)
        for i in range(6):
            p1, p2 = vs[i], vs[(i + 1) % 6]
            k1, k2 = qpt(p1), qpt(p2)
            node_map[k1] = p1
            node_map[k2] = p2
            edge_map[tuple(sorted([k1, k2]))] = (p1, p2)

    for ek, (p1, p2) in edge_map.items():
        x1, y1 = iso(p1[0], p1[1], z_top)
        x2, y2 = iso(p2[0], p2[1], z_top)
        if ek in c_edge_keys:
            ax.plot([x1, x2], [y1, y2], color="#FCA5A5", lw=4.8, alpha=0.58, solid_capstyle="round", zorder=15)
            ax.plot([x1, x2], [y1, y2], color=PALETTE["crimson"], lw=2.05, solid_capstyle="round", zorder=16)
        else:
            ax.plot([x1, x2], [y1, y2], color="#0E7490", lw=1.05, alpha=0.50, solid_capstyle="round", zorder=14)

    c_node_keys = {qpt(v) for v in c_hex}
    for nk, (vx, vy) in node_map.items():
        px, py = iso(vx, vy, z_top)
        if nk in c_node_keys:
            ax.add_patch(Circle((px, py), 0.085, facecolor="#C43C24", edgecolor="white", lw=0.5, zorder=17))
        else:
            ax.add_patch(Circle((px, py), 0.055, facecolor="#0E7490", edgecolor="none", alpha=0.55, zorder=15))

    cx_t, cy_t = iso(0.0, 0.0, z_top)
    ax.text(cx_t, cy_t, r"$T_p$", fontsize=7.6, color="#991B1B", fontweight="bold", ha="center", va="center", zorder=18)
    ax.text(cx_t - 0.92, cy_t + 0.56, r"$\sigma$", fontsize=7.5, color="#B91C1C", fontweight="bold", ha="right", va="bottom", zorder=18)
    ax.text(2.45, 2.38, r"$a\in A$", fontsize=6.8, style="italic", color="#0E7490", ha="right", va="bottom", zorder=18)

    add_panel_label(ax, "a", x=-0.04, y=0.98)


def draw_panel_b(ax):
    """Panel b: Modern jewel-tone layered landscape architecture."""
    ax.set_xlim(0.0, 10.0)
    ax.set_ylim(0.0, 10.0)
    ax.axis("off")

    # Tier 4 (outer mist): Generic non-Abelian
    ax.add_patch(FancyBboxPatch(
        (0.25, 0.25), 9.5, 9.5, boxstyle="round,pad=0.14,rounding_size=0.55",
        facecolor="#F1F5F9", edgecolor="#CBD5E1", linewidth=0.9, zorder=0,
    ))
    ax.text(5.0, 9.25, "Generic non-Abelian", fontsize=7.0, color="#475569", ha="center", va="center", fontweight="bold", zorder=1)
    ax.text(5.0, 8.60, r"Fibonacci, $\mathbb{Z}_2^3$ Type-III", fontsize=6.0, style="italic", color="#64748B", ha="center", va="center", zorder=1)

    # Tier 3 (luminous sky highlight): Sign-free TY(A, chi, eps)
    ax.add_patch(FancyBboxPatch(
        (0.75, 0.65), 8.5, 7.35, boxstyle="round,pad=0.12,rounding_size=0.52",
        facecolor="#E0F2FE", edgecolor="none", alpha=0.6, zorder=1,
    ))
    ax.add_patch(FancyBboxPatch(
        (0.75, 0.65), 8.5, 7.35, boxstyle="round,pad=0.12,rounding_size=0.52",
        facecolor="#CBE9FA", edgecolor="#38BDF8", linewidth=1.25, zorder=2,
    ))
    ax.text(5.0, 7.48, r"Sign-free $\mathrm{TY}(A,\chi,\epsilon)$", fontsize=7.2, color="#0B4F6C", ha="center", va="center", fontweight="bold", zorder=3)
    ax.text(5.0, 6.86, r"$d_\sigma=\sqrt{d}$, finite $K_v, T$", fontsize=6.0, style="italic", color="#0B6884", ha="center", va="center", zorder=3)

    # Two sleek stacked chips inside TY tier (completely non-overlapping!)
    for by, txt in [
        (5.78, r"$d=2\ (\sqrt{2})$"),
        (4.94, r"$d=3\ (\sqrt{3},\ \mathrm{non\text{-}TQD})$"),
    ]:
        ax.add_patch(FancyBboxPatch(
            (1.30, by), 7.40, 0.62, boxstyle="round,pad=0.04,rounding_size=0.22",
            facecolor="white", edgecolor="#38BDF8", linewidth=0.85, alpha=0.94, zorder=3,
        ))
        ax.text(5.0, by + 0.31, txt, fontsize=5.9, color="#0B4F6C", ha="center", va="center", fontweight="bold", zorder=4)

    # Tier 2 (jewel teal): Twisted QDs
    ax.add_patch(FancyBboxPatch(
        (1.30, 1.05), 7.4, 3.45, boxstyle="round,pad=0.10,rounding_size=0.45",
        facecolor="#BFE6D3", edgecolor="#34A877", linewidth=1.05, zorder=3,
    ))
    ax.text(5.0, 4.02, "Twisted QDs", fontsize=7.0, color="#0F5132", ha="center", va="center", fontweight="bold", zorder=4)
    ax.text(5.0, 3.42, r"$\sqrt{d}\in\mathbb{Z},\ \Phi_\omega\equiv+1$", fontsize=6.0, style="italic", color="#115E46", ha="center", va="center", zorder=4)

    # Tier 1 (warm amber core): FDLU
    ax.add_patch(FancyBboxPatch(
        (2.15, 1.40), 5.7, 1.48, boxstyle="round,pad=0.08,rounding_size=0.38",
        facecolor="#FDE5B4", edgecolor="#E69F38", linewidth=1.05, zorder=4,
    ))
    ax.text(5.0, 2.14, r"FDLU ($d=1$)", fontsize=6.9, color="#8A4B08", ha="center", va="center", fontweight="bold", zorder=5)

    add_panel_label(ax, "b", x=-0.06, y=0.98)


def draw_clock_rosette(ax, x0, y0):
    """Tiny aspect-true 6-petal rosette phase icon."""
    from matplotlib.patches import Ellipse
    for k in range(6):
        th = math.radians(30 + 60 * k)
        px, py = x0 + 0.042 * math.cos(th), y0 + 0.036 * math.sin(th)
        ax.add_patch(Ellipse((px, py), 0.024, 0.021, facecolor=PALETTE["amber"], edgecolor="none", alpha=0.88, zorder=4))
    ax.add_patch(Ellipse((x0, y0), 0.020, 0.017, facecolor="white", edgecolor="#92400E", lw=0.6, zorder=5))


def draw_panel_c(ax):
    """Panel c: Luminous projected ground-state diagram (K_v > |h|-J/2) with real QMC curves."""
    hc_plus, _ = load_hc_plus()
    hc_minus, _ = load_hc_minus()

    ax.set_xlim(-0.60, 0.40)
    ax.set_ylim(0.0, 1.0)
    ax.set_xticks([-0.6, -0.4, -0.2, 0.0, 0.2, 0.4])
    ax.set_yticks([0.11, 0.29])
    ax.set_yticklabels([r"$d=3$", r"$d=2$"], fontsize=7.6, fontweight="bold")
    ax.tick_params(axis="y", length=0, pad=4)
    ax.set_xlabel(r"$\sigma$-string tension $h/J$ ($K_v > |h|-J/2$)")

    y_split = 0.38
    # Soft layered vertical phase ribbons
    ax.axvspan(-0.60, hc_minus, ymin=y_split, ymax=1.0, color="#FEF2D8", alpha=0.90, zorder=0)
    ax.axvspan(hc_minus, hc_plus, ymin=y_split, ymax=1.0, color="#DCF2EB", alpha=0.90, zorder=0)
    ax.axvspan(hc_plus, 0.40, ymin=y_split, ymax=1.0, color="#DCEFF7", alpha=0.90, zorder=0)

    # Subtle glow halo behind exact transition boundaries
    ax.axvline(hc_minus, color="#FCD34D", lw=3.8, alpha=0.45, zorder=2)
    ax.axvline(hc_minus, color=PALETTE["amber"], lw=1.25, zorder=3)
    ax.axvline(hc_plus, color="#7DD3FC", lw=3.8, alpha=0.45, zorder=2)
    ax.axvline(hc_plus, color=PALETTE["blue"], lw=1.25, zorder=3)

    # Real converged L=12 QMC curves with translucent under-curve shading
    coarse = load_coarse_order_params()
    if coarse:
        y0, y_span = 0.395, 0.275
        left = [r for r in coarse if r["h"] <= 0.001]
        right = [r for r in coarse if r["h"] >= -0.001]
        hl = np.array([r["h"] for r in left])
        yl = y0 + y_span * 3.0 * np.array([r["mK2_w0"] for r in left])
        yel = y_span * 3.0 * np.array([r["mK2_w0_se"] for r in left])
        ax.fill_between(hl, y0, yl, color=PALETTE["amber"], alpha=0.14, zorder=2)
        ax.errorbar(
            hl, yl, yerr=yel, fmt="-o", ms=2.4, lw=1.15, elinewidth=0.65,
            color=PALETTE["amber"], mfc="white", mec=PALETTE["amber"], mew=0.8, zorder=4,
        )
        hr = np.array([r["h"] for r in right])
        yr = y0 + y_span * np.array([r["M2_w0"] for r in right])
        yer = y_span * np.array([r["M2_w0_se"] for r in right])
        ax.fill_between(hr, y0, yr, color=PALETTE["blue"], alpha=0.14, zorder=2)
        ax.errorbar(
            hr, yr, yerr=yer, fmt="-s", ms=2.3, lw=1.15, elinewidth=0.65,
            color=PALETTE["blue"], mfc="white", mec=PALETTE["blue"], mew=0.8, zorder=4,
        )

    ax.text(-0.49, 0.62, r"$3\langle |m_K|^2\rangle$", fontsize=6.4, color="#92400E", ha="center")
    ax.text(0.28, 0.72, r"$\langle m_{\mathrm{FM}}^2\rangle$", fontsize=6.4, color=PALETTE["blue"], ha="center")

    # Minimalist phase labels & tiny geometric icons
    ax.text(0.5 * (-0.60 + hc_minus), 0.94, r"$\sqrt{3}\!\times\!\sqrt{3}$ Clock" "\n" r"$+\,\mathcal{D}(A)$",
            fontsize=6.4, fontweight="bold", color="#92400E", ha="center", va="top", linespacing=1.14)
    ax.text(0.5 * (hc_minus + hc_plus), 0.94, r"Non-Abelian" "\n" r"$\mathcal{Z}(\mathrm{TY})$",
            fontsize=6.7, fontweight="bold", color=PALETTE["teal"], ha="center", va="top", linespacing=1.14)
    ax.text(0.5 * (hc_plus + 0.40), 0.94, r"Abelian" "\n" r"$\mathcal{D}(A)$",
            fontsize=6.5, fontweight="bold", color=PALETTE["blue"], ha="center", va="top", linespacing=1.14)

    draw_clock_rosette(ax, -0.49, 0.725)

    # Clean non-overlapping boundary labels inside the wide central teal band
    ax.text(hc_minus + 0.015, 0.75, r"$h_{c,-}$", fontsize=6.5, color="#92400E", ha="left", va="center", fontweight="bold")
    ax.text(hc_plus - 0.015, 0.75, r"$h_{c,+}$", fontsize=6.5, color=PALETTE["blue"], ha="right", va="center", fontweight="bold")

    ax.scatter([0.0], [0.43], marker="*", s=50, color=PALETTE["teal"], zorder=5, edgecolors="white", linewidths=0.4)
    ax.text(0.0, 0.47, r"$h=0$", fontsize=6.0, color=PALETTE["teal"], ha="center", va="bottom")

    # Bottom comparison strip
    ax.axhline(y_split, color="#334155", lw=0.85, zorder=4)
    ax.axhline(0.19, color="#CBD5E1", lw=0.7, zorder=2)
    ax.axhspan(0.19, y_split, color="#F8FAFC", zorder=0)
    ax.axhspan(0.00, 0.19, color="#F1F5F9", zorder=0)

    ax.text(0.5 * (-0.60 + hc_minus), 0.285, r"$\mathcal{D}(\mathbb{Z}_2)$ (4)", fontsize=5.8, color="#92400E", ha="center", va="center")
    ax.text(0.5 * (hc_minus + hc_plus), 0.285, r"$\mathcal{Z}(\mathrm{Ising})$ (9)", fontsize=5.9, color=PALETTE["teal"], ha="center", va="center", fontweight="bold")
    ax.text(0.5 * (hc_plus + 0.40), 0.285, r"TC $\mathcal{D}(\mathbb{Z}_2)$ (4)", fontsize=5.8, color=PALETTE["blue"], ha="center", va="center")

    ax.text(0.5 * (-0.60 + hc_minus), 0.095, r"$\mathcal{D}(\mathbb{Z}_3)$ (9)", fontsize=5.8, color="#92400E", ha="center", va="center")
    ax.text(0.5 * (hc_minus + hc_plus), 0.095, r"$\mathcal{Z}(\mathrm{TY}(\mathbb{Z}_3))$ (15)", fontsize=5.6, color=PALETTE["teal"], ha="center", va="center", fontweight="bold")
    ax.text(0.5 * (hc_plus + 0.40), 0.095, r"$\mathcal{D}(\mathbb{Z}_3)$ (9)", fontsize=5.8, color=PALETTE["blue"], ha="center", va="center")

    add_panel_label(ax, "c", x=-0.12, y=0.98)


def main():
    apply_prl_style()
    fig = plt.figure(figsize=(7.20, 3.25))
    gs = fig.add_gridspec(1, 3, width_ratios=[1.46, 0.96, 1.40], wspace=0.16)
    draw_panel_a(fig.add_subplot(gs[0, 0]))
    draw_panel_b(fig.add_subplot(gs[0, 1]))
    draw_panel_c(fig.add_subplot(gs[0, 2]))
    pdf_path, svg_path, png_path = save_figure(fig, "fig1_schematic")
    print(f"Wrote {pdf_path}, {svg_path}, and {png_path}")


if __name__ == "__main__":
    main()
