"""Generate Figure 1: Tambara-Yamagami honeycomb overview and global phase diagram."""

import json
import math

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Polygon
import numpy as np

from style import PALETTE, REPO_ROOT, apply_prl_style, save_figure


def load_verified_hc_plus():
    """Load verified ferromagnetic critical tension h_{c,+}/J from scaling_analysis.json."""
    path = REPO_ROOT / "code" / "ising_ty" / "results" / "scaling_analysis.json"
    if path.exists():
        data = json.loads(path.read_text(encoding="utf-8"))
        return data["hc"]["value"], data["hc"]["se"]
    return 0.1048155, 4.78e-5


def load_hc_minus_if_available():
    """Load h_{c,-}/J from code/ty_hpc/results/ once Phase 2/3 SSE analysis exists."""
    for candidate in (
        REPO_ROOT / "code" / "ty_hpc" / "results" / "afm_scaling.json",
        REPO_ROOT / "code" / "ty_hpc" / "results" / "scaling_summary.json",
    ):
        if candidate.exists():
            data = json.loads(candidate.read_text(encoding="utf-8"))
            if "hc_minus" in data:
                return data["hc_minus"]["value"], data["hc_minus"]["se"]
    return None


def hex_vertices(cx, cy, r=1.0):
    """Return 6 vertices of a pointy-top hexagon centered at (cx, cy)."""
    angles = [math.radians(60 * k + 30) for k in range(6)]
    return [(cx + r * math.cos(a), cy + r * math.sin(a)) for a in angles]


def draw_panel_a(ax):
    """Panel (a): Honeycomb TY lattice with A vs sigma loops, T_p flip, and trace reduction."""
    ax.set_xlim(-3.25, 3.25)
    ax.set_ylim(-4.65, 3.10)
    ax.set_aspect("equal")
    ax.axis("off")

    ax.text(
        -3.20,
        2.98,
        r"$\mathbf{(a)}$  Honeycomb $\mathrm{TY}(A,\chi,\epsilon)$ & $\sigma$-grade trace",
        fontsize=8.4,
        va="top",
        ha="left",
        color="#111827",
    )

    # Build 7-hexagon flower (pointy-top hexagons, radius r=0.84)
    r = 0.84
    dx = math.sqrt(3) * r
    dy = 1.5 * r
    y0 = 0.25
    centers = {
        "C": (0.0, y0),
        "R": (dx, y0),
        "L": (-dx, y0),
        "UR": (0.5 * dx, y0 + dy),
        "UL": (-0.5 * dx, y0 + dy),
        "DR": (0.5 * dx, y0 - dy),
        "DL": (-0.5 * dx, y0 - dy),
    }

    def quant(pt):
        return (round(pt[0], 4), round(pt[1], 4))

    edges = {}
    polys = {}
    for key, (cx, cy) in centers.items():
        verts = hex_vertices(cx, cy, r)
        polys[key] = verts
        for i in range(6):
            p1, p2 = verts[i], verts[(i + 1) % 6]
            ekey = tuple(sorted([quant(p1), quant(p2)]))
            edges[ekey] = (p1, p2)

    def boundary_edges(hex_keys):
        counts = {}
        geom = {}
        for hk in hex_keys:
            vs = polys[hk]
            for i in range(6):
                p1, p2 = vs[i], vs[(i + 1) % 6]
                ek = tuple(sorted([quant(p1), quant(p2)]))
                counts[ek] = counts.get(ek, 0) + 1
                geom[ek] = (p1, p2)
        return {ek: geom[ek] for ek, c in counts.items() if c % 2 == 1}

    for p1, p2 in edges.values():
        ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color="#CBD5E1", lw=1.0, zorder=1)

    # Highlight central plaquette C where T_p acts
    ax.add_patch(
        Polygon(
            polys["C"],
            closed=True,
            facecolor=PALETTE["light_crimson"],
            edgecolor="none",
            alpha=0.25,
            zorder=0,
        )
    )
    inner_c = hex_vertices(centers["C"][0], centers["C"][1], r * 0.72)
    ax.add_patch(
        Polygon(
            inner_c,
            closed=True,
            facecolor="none",
            edgecolor=PALETTE["crimson"],
            lw=1.1,
            ls=(0, (3, 2)),
            zorder=4,
        )
    )
    ax.text(
        centers["C"][0],
        centers["C"][1] + 0.13,
        r"$T_p$",
        fontsize=8.2,
        fontweight="bold",
        color=PALETTE["crimson"],
        ha="center",
        va="center",
        zorder=6,
    )
    ax.text(
        centers["C"][0],
        centers["C"][1] - 0.17,
        r"$x\to x\oplus\partial p$",
        fontsize=5.3,
        color=PALETTE["crimson"],
        ha="center",
        va="center",
        zorder=6,
    )

    # Thick red sigma loop around {R, DR}
    sigma_edges = boundary_edges(["R", "DR"])
    for p1, p2 in sigma_edges.values():
        ax.plot(
            [p1[0], p2[0]],
            [p1[1], p2[1]],
            color=PALETTE["crimson"],
            lw=2.55,
            solid_capstyle="round",
            zorder=3,
        )

    # Thin blue Abelian loop around {UL}
    abelian_edges = boundary_edges(["UL"])
    for p1, p2 in abelian_edges.values():
        ax.plot(
            [p1[0], p2[0]],
            [p1[1], p2[1]],
            color=PALETTE["blue"],
            lw=1.45,
            solid_capstyle="round",
            zorder=3,
        )

    ax.text(
        centers["UL"][0],
        centers["UL"][1],
        r"$a \in A$" "\n" r"$(x_e=0)$",
        fontsize=6.4,
        color=PALETTE["blue"],
        ha="center",
        va="center",
        fontweight="bold",
    )
    ax.text(
        centers["R"][0] + 0.10,
        centers["R"][1] + 0.10,
        r"$\sigma$" "\n" r"$(x_e=1)$",
        fontsize=6.6,
        color=PALETTE["crimson"],
        ha="center",
        va="center",
        fontweight="bold",
    )
    ax.text(
        centers["L"][0] - 0.12,
        centers["L"][1] - 0.04,
        r"$d_a=1$" "\n" r"$d_\sigma=\sqrt{d}$",
        fontsize=6.2,
        color=PALETTE["slate"],
        ha="center",
        va="center",
    )
    ax.text(
        0.0,
        -2.06,
        r"Fusion: $a\otimes b = a+b$,  $a\otimes\sigma=\sigma$,  $\sigma\otimes\sigma=\bigoplus_{a\in A} a$",
        fontsize=6.4,
        color=PALETTE["slate"],
        ha="center",
        va="center",
    )

    # Lower boxes: Sign-problem reduction summary
    box_y = -4.48
    box_h = 1.98
    box_w = 2.62
    left_box = FancyBboxPatch(
        (-3.16, box_y),
        box_w,
        box_h,
        boxstyle="round,pad=0.06,rounding_size=0.14",
        facecolor="#FFF5F5",
        edgecolor=PALETTE["crimson"],
        linewidth=0.9,
    )
    right_box = FancyBboxPatch(
        (0.54, box_y),
        box_w,
        box_h,
        boxstyle="round,pad=0.06,rounding_size=0.14",
        facecolor="#F0FDF9",
        edgecolor=PALETTE["teal"],
        linewidth=0.9,
    )
    ax.add_patch(left_box)
    ax.add_patch(right_box)

    # Connecting arrow in gap [-0.48, +0.48]
    ax.annotate(
        "",
        xy=(0.43, box_y + box_h * 0.42),
        xytext=(-0.43, box_y + box_h * 0.42),
        arrowprops=dict(arrowstyle="-|>,head_width=0.20,head_length=0.25", lw=1.35, color=PALETTE["slate"]),
    )
    ax.text(
        0.0,
        box_y + box_h * 0.54,
        "Trace\n" r"$A$-fibers",
        fontsize=5.7,
        color=PALETTE["slate"],
        ha="center",
        va="bottom",
        fontweight="bold",
        linespacing=1.1,
    )

    ax.text(
        -3.16 + box_w / 2,
        box_y + box_h - 0.22,
        "Native edge basis",
        fontsize=6.9,
        fontweight="bold",
        color=PALETTE["crimson"],
        ha="center",
        va="top",
    )
    ax.text(
        -3.16 + box_w / 2,
        box_y + 0.84,
        "4-step closed loops:\n"
        r"Ising: $-2^{-10} < 0$" "\n"
        r"$\mathrm{TY}(\mathbb{Z}_3)$: $\omega/11664 \in \mathbb{C}$",
        fontsize=5.95,
        color="#374151",
        ha="center",
        va="center",
        linespacing=1.36,
    )

    ax.text(
        0.54 + box_w / 2,
        box_y + box_h - 0.22,
        r"$\sigma$-grade history $x(t)$",
        fontsize=6.9,
        fontweight="bold",
        color=PALETTE["teal"],
        ha="center",
        va="top",
    )
    ax.text(
        0.54 + box_w / 2,
        box_y + 0.84,
        r"$m(x,\eta,q)\geq 0$, $O(d^2 N)$" "\n"
        r"$\mathrm{Tr}(W)=+d$ ($\forall\,w\in H_1$)" "\n"
        r"Full-space $\langle\mathrm{sign}\rangle = +1$",
        fontsize=5.95,
        color="#1F2937",
        ha="center",
        va="center",
        linespacing=1.36,
    )


def draw_clock_inset(ax, x0, y0, scale=0.042):
    """Draw a tiny schematic sqrt(3) x sqrt(3) 3-sublattice clock triangle."""
    pts = [
        (x0, y0 + scale * 0.9),
        (x0 - scale * 0.85, y0 - scale * 0.65),
        (x0 + scale * 0.85, y0 - scale * 0.65),
    ]
    for i in range(3):
        p1, p2 = pts[i], pts[(i + 1) % 3]
        ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color="#92400E", lw=0.8, zorder=3)
    angles = [90, 210, 330]
    cols = [PALETTE["amber"], PALETTE["crimson"], PALETTE["blue"]]
    for (px, py), ang, c in zip(pts, angles, cols):
        ax.scatter([px], [py], s=17, color=c, zorder=4, edgecolors="white", linewidths=0.4)
        rad = math.radians(ang)
        ax.annotate(
            "",
            xy=(px + 0.042 * math.cos(rad), py + 0.042 * math.sin(rad)),
            xytext=(px, py),
            arrowprops=dict(arrowstyle="-|>,head_width=0.12,head_length=0.14", lw=0.9, color=c),
            zorder=5,
        )


def draw_panel_b(ax):
    """Panel (b): Full sigma-string-tension phase diagram h/J in [-0.6, +0.4] and d=2 vs d=3."""
    hc_plus, _ = load_verified_hc_plus()
    hc_minus_info = load_hc_minus_if_available()
    has_hc_minus = hc_minus_info is not None
    hc_minus = hc_minus_info[0] if has_hc_minus else -0.302

    ax.set_xlim(-0.60, 0.40)
    ax.set_ylim(0.0, 1.0)
    ax.set_xticks([-0.6, -0.4, -0.2, 0.0, 0.2, 0.4])
    ax.set_yticks([0.10, 0.29])
    ax.set_yticklabels([r"$d=3$", r"$d=2$"], fontsize=7.2, fontweight="bold")
    ax.tick_params(axis="y", length=0, pad=3)
    ax.set_xlabel(r"$\sigma$-string tension  $h/J$  ($V = -h\sum_e (-1)^{x_e}$)", labelpad=3)

    ax.set_title(
        r"$\mathbf{(b)}$  Global $\sigma$-string-tension phase diagram",
        fontsize=8.4,
        loc="left",
        pad=6,
        color="#111827",
    )

    y_split = 0.38
    ax.axvspan(-0.60, hc_minus, ymin=y_split, ymax=1.0, color=PALETTE["light_amber"], alpha=0.55, zorder=0)
    ax.axvspan(hc_minus, hc_plus, ymin=y_split, ymax=1.0, color=PALETTE["light_teal"], alpha=0.55, zorder=0)
    ax.axvspan(hc_plus, 0.40, ymin=y_split, ymax=1.0, color=PALETTE["light_blue"], alpha=0.55, zorder=0)

    ax.plot(
        [hc_minus, hc_minus],
        [0.0, 1.0],
        color=PALETTE["amber"],
        lw=1.25,
        ls="-" if has_hc_minus else "--",
        zorder=3,
    )
    ax.plot(
        [hc_plus, hc_plus],
        [0.0, 1.0],
        color=PALETTE["blue"],
        lw=1.35,
        ls="-",
        zorder=3,
    )

    # Fixed point marker at h = 0
    ax.scatter([0.0], [0.43], marker="*", s=65, color=PALETTE["teal"], zorder=5, edgecolors="white", linewidths=0.4)
    ax.text(
        0.0,
        0.475,
        "Fixed\npoint",
        fontsize=6.1,
        color=PALETTE["teal"],
        ha="center",
        va="bottom",
        fontweight="bold",
    )

    # Order-parameter schematic envelopes
    hs_left = np.linspace(-0.60, hc_minus, 120)
    m_clock = 0.40 + 0.25 * np.clip((hc_minus - hs_left) / (hc_minus + 0.60), 0, 1) ** 0.7
    ax.plot(hs_left, m_clock, color=PALETTE["amber"], lw=1.4, ls="-." if not has_hc_minus else "-", zorder=4)
    ax.text(-0.56, 0.67, r"$\langle m_{\sqrt{3}}^2\rangle$", fontsize=6.7, color=PALETTE["amber"], ha="left")

    hs_right = np.linspace(hc_plus, 0.40, 120)
    m_fm = 0.40 + 0.25 * np.clip((hs_right - hc_plus) / (0.40 - hc_plus), 0, 1) ** 0.65
    ax.plot(hs_right, m_fm, color=PALETTE["blue"], lw=1.4, ls="-", zorder=4)
    ax.text(0.36, 0.67, r"$\langle m_{\mathrm{FM}}^2\rangle$", fontsize=6.7, color=PALETTE["blue"], ha="right")

    # Phase labels
    ax.text(
        0.5 * (-0.60 + hc_minus),
        0.94,
        r"$\sqrt{3}\times\sqrt{3}$ Clock" "\n" r"$+\,\mathcal{D}(A)$ SET",
        fontsize=7.0,
        fontweight="bold",
        color="#92400E",
        ha="center",
        va="top",
        linespacing=1.18,
    )
    ax.text(
        0.5 * (hc_minus + hc_plus),
        0.94,
        r"Non-Abelian" "\n" r"$\mathcal{Z}(\mathrm{TY})$",
        fontsize=7.3,
        fontweight="bold",
        color=PALETTE["teal"],
        ha="center",
        va="top",
        linespacing=1.18,
    )
    ax.text(
        0.5 * (hc_plus + 0.40),
        0.94,
        r"Abelian $\mathcal{D}(A)$" "\n" r"(Toric Code)",
        fontsize=7.0,
        fontweight="bold",
        color=PALETTE["blue"],
        ha="center",
        va="top",
        linespacing=1.18,
    )

    draw_clock_inset(ax, -0.455, 0.545, scale=0.041)

    hc_minus_txt = f"$h_{{c,-}}/J = {hc_minus:.4f}$" if has_hc_minus else r"$h_{c,-}/J$"
    ax.text(
        hc_minus + 0.015,
        0.73,
        hc_minus_txt + "\n" r"3D XY ($U(1)\!\to\!\mathbb{Z}_6$)",
        fontsize=6.0,
        color="#92400E",
        ha="left",
        va="center",
        bbox=dict(boxstyle="round,pad=0.14", fc="white", ec="none", alpha=0.82),
    )
    ax.text(
        hc_plus + 0.014,
        0.73,
        f"$h_{{c,+}}/J = {hc_plus:.5f}(5)$\n3D Ising",
        fontsize=6.0,
        color=PALETTE["blue"],
        ha="left",
        va="center",
        bbox=dict(boxstyle="round,pad=0.14", fc="white", ec="none", alpha=0.82),
    )

    # Lower d=2 vs d=3 strips cleanly aligned inside each phase column
    ax.axhline(y_split, color="#475569", lw=0.85, zorder=4)
    ax.axhline(0.19, color="#CBD5E1", lw=0.7, zorder=2)
    ax.axhspan(0.19, y_split, color="#F8FAFC", zorder=0)
    ax.axhspan(0.00, 0.19, color="#F1F5F9", zorder=0)

    # Row d=2 (Ising)
    ax.text(
        0.5 * (-0.60 + hc_minus),
        0.285,
        r"$\mathcal{D}(\mathbb{Z}_2)$ SET" "\n" r"$\mathrm{GSD}=4$",
        fontsize=5.9,
        color="#92400E",
        ha="center",
        va="center",
        linespacing=1.22,
    )
    ax.text(
        0.5 * (hc_minus + hc_plus),
        0.285,
        r"$\mathcal{Z}(\mathrm{Ising})$ ($d_\sigma=\sqrt{2}$)" "\n" r"$\mathrm{GSD}=9$ (non-TQD)",
        fontsize=6.0,
        color=PALETTE["teal"],
        ha="center",
        va="center",
        fontweight="bold",
        linespacing=1.22,
    )
    ax.text(
        0.5 * (hc_plus + 0.40),
        0.285,
        r"$\mathcal{D}(\mathbb{Z}_2)$ TC" "\n" r"$\mathrm{GSD}=4$",
        fontsize=5.9,
        color=PALETTE["blue"],
        ha="center",
        va="center",
        linespacing=1.22,
    )

    # Row d=3 (TY(Z_3))
    ax.text(
        0.5 * (-0.60 + hc_minus),
        0.095,
        r"$\mathcal{D}(\mathbb{Z}_3)$ SET" "\n" r"$\mathrm{GSD}=9$",
        fontsize=5.9,
        color="#92400E",
        ha="center",
        va="center",
        linespacing=1.22,
    )
    ax.text(
        0.5 * (hc_minus + hc_plus),
        0.095,
        r"$\mathcal{Z}(\mathrm{TY}(\mathbb{Z}_3))$ ($d_\sigma=\sqrt{3}$)" "\n" r"$\mathrm{GSD}=15$ (non-TQD)",
        fontsize=6.0,
        color=PALETTE["teal"],
        ha="center",
        va="center",
        fontweight="bold",
        linespacing=1.22,
    )
    ax.text(
        0.5 * (hc_plus + 0.40),
        0.095,
        r"$\mathcal{D}(\mathbb{Z}_3)$" "\n" r"$\mathrm{GSD}=9$",
        fontsize=5.9,
        color=PALETTE["blue"],
        ha="center",
        va="center",
        linespacing=1.22,
    )

    for spine in ("top", "right"):
        ax.spines[spine].set_visible(False)


def main():
    apply_prl_style()
    fig = plt.figure(figsize=(7.05, 3.40))
    gs = fig.add_gridspec(1, 2, width_ratios=[0.96, 1.18], wspace=0.16)
    ax_a = fig.add_subplot(gs[0, 0])
    ax_b = fig.add_subplot(gs[0, 1])
    draw_panel_a(ax_a)
    draw_panel_b(ax_b)
    pdf_path, png_path = save_figure(fig, "fig1_overview")
    print(f"Wrote {pdf_path} and {png_path}")


if __name__ == "__main__":
    main()
