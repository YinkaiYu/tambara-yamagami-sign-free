"""Generate Figure 1: Sleek 3-panel Nature/Science schematic of TY trace, regime architecture, and projected phases."""

import json
import math

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Ellipse, FancyArrowPatch, FancyBboxPatch, Polygon
import numpy as np

from style import PALETTE, REPO_ROOT, add_panel_label, apply_prl_style, save_figure


def load_hc_plus():
    pb = REPO_ROOT / "code" / "ty_hpc" / "results" / "pillar_b_summary.json"
    if pb.exists():
        data = json.loads(pb.read_text(encoding="utf-8"))
        for rec in data.get("fits", {}).get("d=2", []):
            if rec.get("min_L") == 6 and rec.get("correction") is True:
                return rec["hc"], rec["hc_se"]
    return 0.10478, 5.5e-5


def load_hc_minus():
    path = REPO_ROOT / "code" / "ty_hpc" / "results" / "pillar_a_xy_summary.json"
    if path.exists():
        data = json.loads(path.read_text(encoding="utf-8"))
        if "primary_fit" in data:
            return data["primary_fit"]["hc"], data["primary_fit"]["hc_se"]
    return -0.30287, 5.7e-4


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
    """Project 2D plane coordinates (x, y) into tilted 2.5D isometric view at elevation z."""
    X = 0.88 * x + 0.34 * y
    Y = -0.18 * x + 0.42 * y + z
    return X, Y


def draw_shaded_sphere(ax, cx, cy, r, base_col, hi_col, rim_col="#1E293B", zorder=10):
    """Glossy 3D-shaded sphere with soft drop shadow and specular highlight."""
    ax.add_patch(Circle((cx + 0.03, cy - 0.04), r * 1.05, facecolor="#0F172A", edgecolor="none", alpha=0.14, zorder=zorder))
    ax.add_patch(Circle((cx, cy), r, facecolor=base_col, edgecolor=rim_col, lw=0.55, zorder=zorder + 1))
    ax.add_patch(Circle((cx - 0.18 * r, cy + 0.18 * r), r * 0.58, facecolor=hi_col, edgecolor="none", alpha=0.55, zorder=zorder + 2))
    ax.add_patch(Circle((cx - 0.32 * r, cy + 0.34 * r), r * 0.22, facecolor="white", edgecolor="none", alpha=0.88, zorder=zorder + 3))


def draw_panel_a(ax):
    """Panel a: 2.5D Isometric Partial-Trace Mechanism & Two-Branch Weight Block."""
    ax.set_xlim(-2.78, 2.78)
    ax.set_ylim(-4.08, 3.08)
    ax.set_aspect("equal")
    ax.axis("off")

    z_top = 1.72
    z_bot = -0.68

    r = 0.78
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

    # --- 1. Bottom Isometric Dual Triangular Lattice Plane ---
    tile_corners = [(-2.22, -1.92), (2.22, -1.92), (2.22, 1.92), (-2.22, 1.92)]
    bot_poly = Polygon([iso(px, py, z_bot) for px, py in tile_corners],
                       facecolor="#FBF8F3", edgecolor="#CBD5E1", lw=0.90, alpha=0.96, zorder=1)
    ax.add_patch(bot_poly)

    dual_edges = []
    for i in range(len(centers_2d)):
        for j in range(i + 1, len(centers_2d)):
            if math.hypot(centers_2d[i][0] - centers_2d[j][0], centers_2d[i][1] - centers_2d[j][1]) < 1.82 * r:
                dual_edges.append((i, j))

    # Subtle dotted slate footprint for projected T_p plaquette (no thick red stroke cutting star bonds)
    c_hex = hex_vertices(0.0, 0.0, r)
    c_hex_bot = [iso(vx, vy, z_bot) for vx, vy in c_hex]
    ax.add_patch(Polygon(c_hex_bot, facecolor="#DBEAFE", edgecolor="none", alpha=0.45, zorder=2))
    loop_bx = [p[0] for p in c_hex_bot] + [c_hex_bot[0][0]]
    loop_by = [p[1] for p in c_hex_bot] + [c_hex_bot[0][1]]
    ax.plot(loop_bx, loop_by, color="#94A3B8", lw=0.80, ls=":", zorder=2)

    # Outer triangular bonds vs crimson-highlighted flipped star bonds radiating from center spin
    for i, j in dual_edges:
        p1 = iso(*centers_2d[i], z_bot)
        p2 = iso(*centers_2d[j], z_bot)
        is_cut = (i == 0 or j == 0)
        if is_cut:
            ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color="#FCA5A5", lw=3.8, alpha=0.58, solid_capstyle="round", zorder=4)
            ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color=PALETTE["crimson"], lw=1.45, solid_capstyle="round", zorder=5)
        else:
            ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color="#94A3B8", lw=0.82, ls="-", alpha=0.75, zorder=3)

    for idx, (cx, cy) in enumerate(centers_2d):
        sx, sy = iso(cx, cy, z_bot)
        if idx == 0:
            draw_shaded_sphere(ax, sx, sy, 0.20, "#1D4E89", "#60A5FA", rim_col="#0F2D52", zorder=6)
        else:
            draw_shaded_sphere(ax, sx, sy, 0.16, "#D96B43", "#FDBA74", rim_col="#7C2D12", zorder=6)

    ax.text(0.0, -1.96, r"Dual SSE ($\mathcal{M} \geq 0$)", fontsize=6.9, color="#334155",
            ha="center", va="center", fontweight="bold")

    # --- 2. Translucent Projection Veil + Opaque Tr_A Badge ---
    for k in range(6):
        xt, yt = iso(c_hex[k][0], c_hex[k][1], z_top)
        xb, yb = iso(c_hex[k][0], c_hex[k][1], z_bot)
        k2 = (k + 1) % 6
        xt2, yt2 = iso(c_hex[k2][0], c_hex[k2][1], z_top)
        xb2, yb2 = iso(c_hex[k2][0], c_hex[k2][1], z_bot)
        if k in (3, 4, 5):
            ax.add_patch(Polygon([(xt, yt), (xt2, yt2), (xb2, yb2), (xb, yb)],
                                 facecolor="#BAE6FD", edgecolor="none", alpha=0.18, zorder=7))
        ax.plot([xt, xb], [yt, yb], color="#38BDF8", lw=0.70, ls=":", alpha=0.68, zorder=7)

    arr = FancyArrowPatch((0.0, 0.78), (0.0, -0.05), arrowstyle="-|>,head_width=2.8,head_length=4.0",
                          lw=1.35, color="#0B6884", zorder=20)
    ax.add_patch(arr)
    ax.text(0.30, 0.36, r"$\mathrm{Tr}_A$", fontsize=7.5, color="#0B4F6C", fontweight="bold",
            ha="left", va="center", zorder=22,
            bbox=dict(boxstyle="round,pad=0.20", fc="white", ec="#38BDF8", lw=0.80, alpha=1.0))

    # --- 3. Top Isometric Layer: Honeycomb String-Net ---
    top_poly = Polygon([iso(px, py, z_top) for px, py in tile_corners],
                       facecolor="#E8F6FC", edgecolor="#7DD3FC", lw=0.90, alpha=0.88, zorder=13)
    ax.add_patch(top_poly)

    def qpt(pt):
        return (round(pt[0], 3), round(pt[1], 3))

    edge_map = {}
    node_map = {}
    c_edge_keys = {tuple(sorted([qpt(c_hex[i]), qpt(c_hex[(i + 1) % 6])])) for i in range(6)}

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
            ax.plot([x1, x2], [y1, y2], color="#FCA5A5", lw=4.2, alpha=0.58, solid_capstyle="round", zorder=15)
            ax.plot([x1, x2], [y1, y2], color=PALETTE["crimson"], lw=1.85, solid_capstyle="round", zorder=16)
        else:
            ax.plot([x1, x2], [y1, y2], color="#0E7490", lw=1.00, alpha=0.48, solid_capstyle="round", zorder=14)

    c_node_keys = {qpt(v) for v in c_hex}
    for nk, (vx, vy) in node_map.items():
        px, py = iso(vx, vy, z_top)
        if nk in c_node_keys:
            ax.add_patch(Circle((px, py), 0.075, facecolor="#C43C24", edgecolor="white", lw=0.45, zorder=17))
        else:
            ax.add_patch(Circle((px, py), 0.048, facecolor="#0E7490", edgecolor="none", alpha=0.52, zorder=15))

    cx_t, cy_t = iso(0.0, 0.0, z_top)
    ax.text(cx_t, cy_t, r"$T_p$", fontsize=7.4, color="#991B1B", fontweight="bold", ha="center", va="center", zorder=18)
    sx_sig, sy_sig = iso(-1.42, 1.24, z_top)
    ax.text(sx_sig, sy_sig, r"$\sigma$", fontsize=7.8, color="#B91C1C", fontweight="bold", ha="center", va="center", zorder=18)
    ax.text(*iso(1.86, 0.85, z_top), r"$a\in A$", fontsize=6.6, style="italic", color="#0E7490",
            ha="center", va="center", zorder=18)

    # --- 4. Two-Row Positive Trace-Branch Summary Card (Baseline Parity with Panels b & c) ---
    ax.add_patch(FancyBboxPatch(
        (-2.46, -3.14), 4.92, 0.72, boxstyle="round,pad=0.04,rounding_size=0.16",
        facecolor="#EFF8FF", edgecolor="#38BDF8", linewidth=0.90, zorder=2,
    ))
    ax.text(0.0, -2.78, r"Even ($k_p=0$):  $m(x_0,\eta,q)\geq 0$  ($O(d^2N)$)",
            fontsize=5.8, color="#0B4F6C", ha="center", va="center", fontweight="bold", zorder=3)

    ax.add_patch(FancyBboxPatch(
        (-2.46, -4.00), 4.92, 0.72, boxstyle="round,pad=0.04,rounding_size=0.16",
        facecolor="#E6F6F0", edgecolor="#157F6B", linewidth=0.90, zorder=2,
    ))
    ax.text(0.0, -3.64, r"Odd ($k_p=1$):  $\mathrm{Tr}(W)=+d$  ($\forall\,w$)",
            fontsize=5.8, color="#0F5132", ha="center", va="center", fontweight="bold", zorder=3)

    add_panel_label(ax, "a", x=0.01, y=1.015, fontsize=9.0)


def draw_panel_b(ax):
    """Panel b: Truthful overlapping regime architecture (replacing false FDLU c TQD c TY)."""
    ax.set_xlim(0.0, 5.80)
    ax.set_ylim(0.0, 10.0)
    ax.set_aspect("equal")
    ax.axis("off")

    # Outer slate frame: Generic non-Abelian (Fibonacci, Z2^3 Type-III)
    ax.add_patch(FancyBboxPatch(
        (0.16, 0.08), 5.48, 9.78, boxstyle="round,pad=0.08,rounding_size=0.34",
        facecolor="#F1F5F9", edgecolor="#CBD5E1", linewidth=0.90, zorder=0,
    ))
    ax.text(2.90, 9.42, "Generic non-Abelian", fontsize=6.9, color="#475569", ha="center", va="center", fontweight="bold", zorder=1)
    ax.text(2.90, 8.80, r"Fibonacci, $\mathbb{Z}_2^3$ Type-III", fontsize=5.8, color="#64748B", ha="center", va="center", zorder=1)

    # Upper intersecting sapphire card: Sign-free TY partial trace (extends to irrational d=2,3 and finite Kv, T)
    ax.add_patch(FancyBboxPatch(
        (0.46, 3.85), 4.88, 4.45, boxstyle="round,pad=0.08,rounding_size=0.30",
        facecolor="#CBE9FA", edgecolor="#38BDF8", linewidth=1.20, alpha=0.82, zorder=2,
    ))
    ax.text(2.90, 7.82, r"Sign-free $\mathrm{TY}$ ($d_\sigma=\sqrt{d}$)", fontsize=6.9, color="#0B4F6C",
            ha="center", va="center", fontweight="bold", zorder=4)
    ax.text(2.90, 7.20, r"Finite $K_v,T$ ($3^E, 4^E$)", fontsize=5.7, color="#0369A1",
            ha="center", va="center", zorder=4)

    for bx, bw, txt in [
        (0.72, 2.04, r"$d=2\ (\sqrt{2})$"),
        (3.04, 2.04, r"$d=3\ (\sqrt{3})$"),
    ]:
        ax.add_patch(FancyBboxPatch(
            (bx, 5.75), bw, 0.90, boxstyle="round,pad=0.04,rounding_size=0.22",
            facecolor="white", edgecolor="#38BDF8", linewidth=0.85, alpha=0.96, zorder=4,
        ))
        ax.text(bx + 0.5 * bw, 6.20, txt, fontsize=5.7, color="#0B4F6C", ha="center", va="center", fontweight="bold", zorder=5)

    # Lower intersecting emerald card: Twisted QDs (covers FDLU + D(Z3), D(S3) outside TY, overlaps TY on Rep(D4)/Z2^2)
    ax.add_patch(FancyBboxPatch(
        (0.46, 0.44), 4.88, 4.92, boxstyle="round,pad=0.08,rounding_size=0.30",
        facecolor="#BFE6D3", edgecolor="#34A877", linewidth=1.10, alpha=0.66, zorder=3,
    ))

    # Clear intersection lens band (y in [3.85, 5.36])
    ax.add_patch(FancyBboxPatch(
        (0.74, 4.02), 4.32, 1.18, boxstyle="round,pad=0.04,rounding_size=0.22",
        facecolor="#E0F7EE", edgecolor="#0F766E", linewidth=0.80, linestyle="--", alpha=0.92, zorder=4,
    ))
    ax.text(2.90, 4.78, r"$\mathrm{TY}\cap\mathrm{TQD}$ ($\sqrt{d}\in\mathbb{Z}$)", fontsize=5.8,
            color="#0F5132", ha="center", va="center", fontweight="bold", zorder=5)
    ax.text(2.90, 4.28, r"$\mathrm{Rep}(D_4),\ \mathcal{D}(\mathbb{Z}_2^2)$", fontsize=5.5,
            color="#115E46", ha="center", va="center", zorder=5)

    # Non-TY Twisted QDs & FDLU / D(G) tier strictly below intersection
    ax.text(2.90, 3.30, r"Twisted QDs ($\Phi_\omega \equiv +1$)", fontsize=6.5, color="#0F5132",
            ha="center", va="center", fontweight="bold", zorder=4)
    ax.text(2.90, 2.72, r"$Q_v=1$, gauge $\mathcal{D}^\omega(G)$", fontsize=5.6, color="#115E46",
            ha="center", va="center", zorder=4)

    ax.add_patch(FancyBboxPatch(
        (0.84, 0.72), 4.12, 1.56, boxstyle="round,pad=0.06,rounding_size=0.24",
        facecolor="#FDE5B4", edgecolor="#E69F38", linewidth=1.00, zorder=4,
    ))
    ax.text(2.90, 1.72, r"FDLU, $\mathcal{D}(G)$ ($d_{\alpha}\in\mathbb{Z}$)", fontsize=6.1,
            color="#8A4B08", ha="center", va="center", fontweight="bold", zorder=5)
    ax.text(2.90, 1.12, r"$\mathcal{D}(\mathbb{Z}_3),\ \mathcal{D}(S_3) \notin \mathrm{TY}$", fontsize=5.6,
            color="#92400E", ha="center", va="center", zorder=5)

    add_panel_label(ax, "b", x=0.01, y=1.015, fontsize=9.0)


def draw_clock_rosette(ax, x0, y0):
    """Tiny 6-petal rosette phase icon."""
    for k in range(6):
        th = math.radians(30 + 60 * k)
        px, py = x0 + 0.036 * math.cos(th), y0 + 0.032 * math.sin(th)
        ax.add_patch(Ellipse((px, py), 0.020, 0.018, facecolor=PALETTE["amber"], edgecolor="none", alpha=0.88, zorder=4))
    ax.add_patch(Ellipse((x0, y0), 0.016, 0.015, facecolor="white", edgecolor="#92400E", lw=0.55, zorder=5))


def draw_panel_c(ax):
    """Panel c: Projected all-active-sector phase diagram with converged transitions and GSD."""
    hc_plus, _ = load_hc_plus()
    hc_minus, _ = load_hc_minus()

    ax.set_xlim(-0.60, 0.40)
    ax.set_ylim(0.0, 1.0)
    ax.set_xticks([-0.6, -0.4, -0.2, 0.0, 0.2, 0.4])
    ax.set_yticks([0.0925, 0.2775])
    ax.set_yticklabels([r"$d=3$", r"$d=2$"], fontsize=7.4, fontweight="bold")
    ax.tick_params(axis="y", length=0, pad=4)
    ax.set_xlabel(r"$\sigma$-string tension $h/J$", fontsize=7.8)

    y_split = 0.37
    ax.axvspan(-0.60, hc_minus, ymin=y_split, ymax=1.0, color="#FEF2D8", alpha=0.90, zorder=0)
    ax.axvspan(hc_minus, hc_plus, ymin=y_split, ymax=1.0, color="#DCF2EB", alpha=0.90, zorder=0)
    ax.axvspan(hc_plus, 0.40, ymin=y_split, ymax=1.0, color="#DCEFF7", alpha=0.90, zorder=0)

    # Clip vertical glow & critical markers strictly above y_split (clean GSD table below)
    ax.plot([hc_minus, hc_minus], [y_split, 1.0], color="#FCD34D", lw=3.4, alpha=0.45, solid_capstyle="butt", zorder=2)
    ax.plot([hc_minus, hc_minus], [y_split, 1.0], color=PALETTE["amber"], lw=1.15, solid_capstyle="butt", zorder=3)
    ax.plot([hc_plus, hc_plus], [y_split, 1.0], color="#7DD3FC", lw=3.4, alpha=0.45, solid_capstyle="butt", zorder=2)
    ax.plot([hc_plus, hc_plus], [y_split, 1.0], color=PALETTE["blue"], lw=1.15, solid_capstyle="butt", zorder=3)

    coarse = load_coarse_order_params()
    y0, y_span = 0.385, 0.275
    if coarse:
        left = [r for r in coarse if r["h"] < -0.001]
        right = [r for r in coarse if r["h"] > 0.001]
        hl = np.array([r["h"] for r in left])
        yl = y0 + y_span * 3.0 * np.array([r["mK2_w0"] for r in left])
        yel = y_span * 3.0 * np.array([r["mK2_w0_se"] for r in left])
        ax.fill_between(hl, y0, yl, color=PALETTE["amber"], alpha=0.14, zorder=2)
        ax.errorbar(
            hl, yl, yerr=yel, fmt="-o", ms=2.2, lw=1.10, elinewidth=0.60,
            color=PALETTE["amber"], mfc="white", mec=PALETTE["amber"], mew=0.75, zorder=4,
        )
        hr = np.array([r["h"] for r in right])
        yr = y0 + y_span * np.array([r["M2_w0"] for r in right])
        yer = y_span * np.array([r["M2_w0_se"] for r in right])
        ax.fill_between(hr, y0, yr, color=PALETTE["blue"], alpha=0.14, zorder=2)
        ax.errorbar(
            hr, yr, yerr=yer, fmt="-s", ms=2.1, lw=1.10, elinewidth=0.60,
            color=PALETTE["blue"], mfc="white", mec=PALETTE["blue"], mew=0.75, zorder=4,
        )

    ax.text(-0.588, 0.805, "Rescaled\norder param.", fontsize=5.0, color="#475569", ha="left", va="top", linespacing=1.05)
    ax.text(-0.445, 0.610, r"$3\langle |m_K|^2\rangle$", fontsize=6.2, color="#92400E", ha="center")
    ax.text(0.255, 0.720, r"$\langle m_{\mathrm{FM}}^2\rangle$", fontsize=6.2, color=PALETTE["blue"], ha="center")

    ax.text(0.5 * (-0.60 + hc_minus), 0.935, "Clock\n" r"$+\,\mathcal{D}(A)$",
            fontsize=6.4, fontweight="bold", color="#92400E", ha="center", va="top", linespacing=1.15)
    ax.text(0.5 * (hc_minus + hc_plus), 0.935, "Non-Abelian\n" r"$\mathcal{Z}(\mathrm{TY})$",
            fontsize=6.5, fontweight="bold", color=PALETTE["teal"], ha="center", va="top", linespacing=1.15)
    ax.text(0.5 * (hc_plus + 0.40), 0.935, "Abelian\n" r"$\mathcal{D}(A)$",
            fontsize=6.4, fontweight="bold", color=PALETTE["blue"], ha="center", va="top", linespacing=1.15)

    draw_clock_rosette(ax, -0.375, 0.725)

    ax.text(-0.275, 0.76, r"$h_{c,-}$", fontsize=6.4, color="#92400E", ha="left", va="center", fontweight="bold")
    ax.text(0.075, 0.76, r"$h_{c,+}$", fontsize=6.4, color=PALETTE["blue"], ha="right", va="center", fontweight="bold")

    ax.scatter([0.0], [y0], marker="*", s=52, color=PALETTE["teal"], zorder=6, edgecolors="white", linewidths=0.4)
    ax.text(0.0, 0.435, r"$h=0$", fontsize=5.9, color=PALETTE["teal"], ha="center", va="bottom", fontweight="bold")

    # Bottom d=2 vs d=3 GSD cells strictly snapped to yticks [0.2775, 0.0925]
    ax.axhline(y_split, color="#334155", lw=0.80, zorder=4)
    ax.axhline(0.185, color="#CBD5E1", lw=0.65, zorder=2)
    ax.axhspan(0.185, y_split, color="#F8FAFC", zorder=0)
    ax.axhspan(0.00, 0.185, color="#F1F5F9", zorder=0)

    ax.text(0.5 * (-0.60 + hc_minus), 0.2775, r"$\mathcal{D}(\mathbb{Z}_2)\ (4)$", fontsize=5.7, color="#92400E", ha="center", va="center")
    ax.text(0.5 * (hc_minus + hc_plus), 0.2775, r"$\mathcal{Z}(\mathrm{Ising})\ (9)$", fontsize=5.8, color=PALETTE["teal"], ha="center", va="center", fontweight="bold")
    ax.text(0.5 * (hc_plus + 0.40), 0.2775, r"$\mathcal{D}(\mathbb{Z}_2)\ (4)$", fontsize=5.7, color=PALETTE["blue"], ha="center", va="center")

    ax.text(0.5 * (-0.60 + hc_minus), 0.0925, r"$\mathcal{D}(\mathbb{Z}_3)\ (9)$", fontsize=5.7, color="#92400E", ha="center", va="center")
    ax.text(0.5 * (hc_minus + hc_plus), 0.0925, r"$\mathcal{Z}(\mathrm{TY}_3)\ (15)$", fontsize=5.7, color=PALETTE["teal"], ha="center", va="center", fontweight="bold")
    ax.text(0.5 * (hc_plus + 0.40), 0.0925, r"$\mathcal{D}(\mathbb{Z}_3)\ (9)$", fontsize=5.7, color=PALETTE["blue"], ha="center", va="center")

    add_panel_label(ax, "c", x=0.00, y=1.015, fontsize=9.0)


def main():
    apply_prl_style()
    fig = plt.figure(figsize=(7.06, 3.30))
    fig.subplots_adjust(left=0.012, right=0.988, top=0.905, bottom=0.125)
    gs = fig.add_gridspec(1, 3, width_ratios=[1.22, 0.84, 1.54], wspace=0.19)
    draw_panel_a(fig.add_subplot(gs[0, 0]))
    draw_panel_b(fig.add_subplot(gs[0, 1]))
    draw_panel_c(fig.add_subplot(gs[0, 2]))
    pdf_path, svg_path, png_path = save_figure(fig, "fig1_schematic")
    print(f"Wrote {pdf_path}, {svg_path}, and {png_path}")


if __name__ == "__main__":
    main()
