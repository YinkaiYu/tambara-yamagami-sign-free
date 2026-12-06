"""Generate Figure 4: Global TQD torus holonomy audit and non-Abelian computational-cost wall."""

import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from style import PALETTE, REPO_ROOT, apply_prl_style, save_figure


def compute_fibonacci_sequential_tree(lengths=(4, 6, 8, 10, 12, 14)):
    """Exact sequential F-move operator data matching Table 3 of notes/02."""
    phi = (1.0 + 5.0**0.5) / 2.0
    u, v = phi**-0.5, phi**-1.0
    f_mat = np.array([[v, u], [u, -v]])
    rows = []
    for L in lengths:
        chains = []

        def dfs(c):
            if len(c) == L - 1:
                if c[-1] == 1:
                    chains.append(tuple(c))
                return
            if c[-1] == 0:
                dfs(c + [1])
            else:
                dfs(c + [0])
                dfs(c + [1])

        dfs([1])
        idx = {c: i for i, c in enumerate(chains)}
        dim = len(chains)
        u_seq = np.eye(dim)
        for k in range(1, L - 1):
            m = np.zeros((dim, dim))
            for i, c in enumerate(chains):
                left = c[k - 1]
                right = c[k + 1] if k + 1 < len(c) else 0
                if left == 1 and right == 1:
                    c0 = list(c)
                    c0[k] = 0
                    c1 = list(c)
                    c1[k] = 1
                    m[idx[tuple(c0)], i] = f_mat[0, c[k]]
                    m[idx[tuple(c1)], i] = f_mat[1, c[k]]
                else:
                    m[i, i] = 1.0
            u_seq = m @ u_seq
        p0 = np.diag([1.0 if c[1] == 0 else 0.0 for c in chains])
        p_tilde = u_seq @ p0 @ u_seq.T
        nnz = int(np.sum(np.abs(p_tilde) > 1e-12))
        neg = int(np.sum(p_tilde < -1e-12))
        rows.append((L, dim, nnz, neg))
    return rows


def draw_panel_a(ax):
    """Panel (a): Exhaustive 167-class TQD Torus Holonomy Audit from holonomy_audit.json."""
    audit_path = REPO_ROOT / "code" / "tqd_holonomy" / "results" / "holonomy_audit.json"
    audit = json.loads(audit_path.read_text(encoding="utf-8"))

    order = [
        ("Z2^3", r"$\mathbb{Z}_2^3$ ($\mathbb{Z}_2^7$)"),
        ("D4", r"$D_4$ ($\mathbb{Z}_4\times\mathbb{Z}_2^2$)"),
        ("Q8", r"$Q_8$ ($\mathbb{Z}_8$)"),
        ("S3", r"$S_3$ ($\mathbb{Z}_2\times\mathbb{Z}_3$)"),
        ("Z4", r"$\mathbb{Z}_4$ ($\mathbb{Z}_4$)"),
        ("Z3", r"$\mathbb{Z}_3$ ($\mathbb{Z}_3$)"),
        ("Z2", r"$\mathbb{Z}_2$ ($\mathbb{Z}_2$)"),
    ]

    pos_counts = []
    neg_counts = []
    labels = []
    for key, label in order:
        g = audit["groups"][key]
        pos = sum(o["classes"] for o in g["outcomes"] if o["negative_triples"] == 0)
        neg = sum(o["classes"] for o in g["outcomes"] if o["negative_triples"] > 0)
        pos_counts.append(pos)
        neg_counts.append(neg)
        labels.append(label)

    y = np.arange(len(order))
    h = 0.62
    ax.barh(y, pos_counts, height=h, color=PALETTE["blue"], edgecolor="none", label=r"$\Phi_\omega \equiv +1$ (103 classes)")
    ax.barh(
        y,
        neg_counts,
        left=pos_counts,
        height=h,
        color=PALETTE["crimson"],
        edgecolor="none",
        label=r"$\Phi_\omega = -1$ (64 Type-III)",
    )

    for yi, p, n in zip(y, pos_counts, neg_counts):
        if n == 0:
            ax.text(p + 2.0, yi, f"{p}/{p}", va="center", ha="left", fontsize=6.9, color=PALETTE["blue"])
        else:
            ax.text(p * 0.5, yi, f"{p}", va="center", ha="center", fontsize=6.9, color="white", fontweight="bold")
            ax.text(p + n * 0.5, yi, f"{n}", va="center", ha="center", fontsize=6.9, color="white", fontweight="bold")
            ax.text(p + n + 2.0, yi, f"{p+n}", va="center", ha="left", fontsize=6.9, color="#111827", fontweight="bold")

    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=7.2)
    ax.set_xlim(0, 148)
    ax.set_xlabel(r"Cohomology classes in $H^3(G, U(1))$", labelpad=3)
    ax.set_title(
        r"$\mathbf{(a)}$  167-class $T^2$ holonomy audit",
        fontsize=8.4,
        loc="left",
        pad=6,
        color="#111827",
    )
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    # Rank <= 2 bracket cleanly positioned to the left of the inset
    ax.plot([30, 33, 33, 30], [0.85, 0.85, 6.15, 6.15], color=PALETTE["teal"], lw=0.95)
    ax.text(
        35.5,
        3.5,
        r"Rank $\leq 2$" "\n" "Abelian subgps.\n(Cor. 1)\n" r"$\Phi_\omega \equiv +1$" "\n(39/39)",
        fontsize=6.0,
        color=PALETTE["teal"],
        va="center",
        ha="left",
        linespacing=1.22,
    )

    # Inset shifted cleanly right to x_frac >= 0.53 with internal labels (zero overlap!)
    inset = ax.inset_axes([0.52, 0.55, 0.47, 0.42])
    inset.patch.set_facecolor("#F8FAFC")
    inset.patch.set_edgecolor("#CBD5E1")
    inset.patch.set_linewidth(0.7)

    z23_iii = [o for o in audit["groups"]["Z2^3"]["outcomes"] if o["negative_triples"] > 0][0]
    triples_tot = audit["groups"]["Z2^3"]["commuting_triples"]  # 512
    triples_neg = z23_iii["negative_triples"]  # 168
    triples_pos = triples_tot - triples_neg  # 344
    pairs_tot = audit["groups"]["Z2^3"]["commuting_pairs"]  # 64
    pairs_anom = z23_iii["anomalous_pairs"]  # 42
    pairs_reg = pairs_tot - pairs_anom  # 22

    iy = np.array([1.15, 0.15])
    ih = 0.44
    inset.barh(iy, [triples_pos / triples_tot, pairs_reg / pairs_tot], height=ih, color=PALETTE["blue"], alpha=0.88)
    inset.barh(
        iy,
        [triples_neg / triples_tot, pairs_anom / pairs_tot],
        left=[triples_pos / triples_tot, pairs_reg / pairs_tot],
        height=ih,
        color=PALETTE["crimson"],
        alpha=0.92,
    )
    inset.text(0.33, 1.15, f"{triples_pos} (+1)", va="center", ha="center", fontsize=5.8, color="white", fontweight="bold")
    inset.text(0.835, 1.15, f"{triples_neg} (−1)", va="center", ha="center", fontsize=5.8, color="white", fontweight="bold")
    inset.text(0.17, 0.15, f"{pairs_reg} $E_0$", va="center", ha="center", fontsize=5.8, color="white", fontweight="bold")
    inset.text(0.67, 0.15, rf"{pairs_anom} ($E_0\!+\!1$)", va="center", ha="center", fontsize=5.8, color="white", fontweight="bold")

    inset.text(0.01, 1.48, "512 commuting triples", fontsize=5.8, color="#475569", va="bottom", ha="left")
    inset.text(0.01, 0.48, "64 spatial $(a,b)$ sectors", fontsize=5.8, color="#475569", va="bottom", ha="left")

    inset.set_xlim(-0.02, 1.02)
    inset.set_ylim(-0.22, 1.82)
    inset.set_xticks([])
    inset.set_yticks([])
    inset.set_title(r"$\mathbb{Z}_2^3$ Type-III anomaly", fontsize=6.4, pad=2.5, color="#1E293B", fontweight="bold")
    for sp in ("top", "right", "bottom", "left"):
        inset.spines[sp].set_visible(False)

    ax.legend(loc="upper right", bbox_to_anchor=(1.0, 0.49), frameon=False, fontsize=6.5, handlelength=1.2)


def draw_panel_b(ax):
    """Panel (b): Ising Clifford vs Fibonacci branching & fixed-syndrome block scaling."""
    fib_rows = compute_fibonacci_sequential_tree()
    Ls = np.array([r[0] for r in fib_rows])
    fib_nnz = np.array([r[2] for r in fib_rows])
    fib_neg = np.array([r[3] for r in fib_rows])
    ising_nnz = 2 ** (Ls // 2)

    phi = (1.0 + 5.0**0.5) / 2.0
    l_fine = np.linspace(4, 14, 100)
    guide = fib_nnz[-1] * (phi ** (2 * (l_fine - 14)))

    ax.plot(l_fine, guide, ls="--", lw=0.95, color="#94A3B8", zorder=1, label=r"$\propto \varphi^{2L}$")
    ax.plot(
        Ls,
        fib_nnz,
        marker="s",
        color=PALETTE["crimson"],
        lw=1.4,
        markersize=4.3,
        zorder=4,
        label=r"Fib $\mathrm{nnz}(\tilde{P}_0)$",
    )
    ax.plot(
        Ls[1:],
        fib_neg[1:],
        marker="^",
        color=PALETTE["amber"],
        lw=1.1,
        ls=":",
        markersize=4.1,
        markerfacecolor="white",
        markeredgewidth=1.1,
        zorder=3,
        label=r"Fib negative entries",
    )
    ax.plot(
        Ls,
        ising_nnz,
        marker="o",
        color=PALETTE["blue"],
        lw=1.4,
        markersize=4.2,
        zorder=4,
        label=r"Ising tree ($2\cdot\dim$, 0 neg)",
    )

    ax.set_yscale("log")
    ax.set_xticks(Ls)
    ax.set_xlim(3.5, 14.6)
    ax.set_ylim(2.0, 9.5e4)
    ax.set_xlabel(r"Fusion-tree anyon count $L$", labelpad=3)
    ax.set_ylabel(r"Operator nonzeros $\mathrm{nnz}(\tilde{P}_0)$", labelpad=2)
    ax.set_title(
        r"$\mathbf{(b)}$  Non-Abelian cost separation",
        fontsize=8.4,
        loc="left",
        pad=6,
        color="#111827",
    )
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", alpha=0.22, lw=0.6)

    # Non-overlapping endpoint annotations
    ax.text(
        13.9,
        fib_nnz[-1] * 1.28,
        r"$19{,}833$",
        fontsize=6.4,
        color=PALETTE["crimson"],
        ha="right",
        va="bottom",
        fontweight="bold",
    )
    ax.annotate(
        r"$9{,}436$ neg ($47.6\%$)",
        xy=(14.0, fib_neg[-1] * 0.85),
        xytext=(14.15, 620),
        fontsize=6.1,
        color="#B45309",
        ha="right",
        va="center",
        arrowprops=dict(arrowstyle="-|>,head_width=0.14,head_length=0.22", lw=0.75, color="#B45309", shrinkA=2, shrinkB=2),
    )
    ax.text(
        14.10,
        ising_nnz[-1] * 1.45,
        r"$128$ (Clifford, $0$ neg)",
        fontsize=6.1,
        color=PALETTE["blue"],
        ha="right",
        va="bottom",
    )

    # Inset raised to [0.16, 0.58, 0.43, 0.39] so bottom clears L=10 (610)!
    inset = ax.inset_axes([0.16, 0.58, 0.43, 0.39])
    inset.patch.set_facecolor("#F8FAFC")
    inset.patch.set_edgecolor("#CBD5E1")
    inset.patch.set_linewidth(0.7)

    ks = np.array([0, 1, 2, 3, 4])
    fib_blocks = np.array([4, 1, 9, 16, 49])      # L_k^2
    ising_blocks = np.array([9, 1, 25, 49, 169])  # 2*3^k + 1 + 6(-1)^k
    tc_k = np.array([0, 2, 4])
    tc_blocks = np.array([4, 4, 4])

    inset.axhline(4, color=PALETTE["teal"], lw=0.9, ls="--", alpha=0.8)
    inset.plot(tc_k, tc_blocks, marker="D", color=PALETTE["teal"], lw=0.0, markersize=3.0, label=r"$\mathcal{D}^\omega(G)$ ($O(1)$)")
    inset.plot(ks, fib_blocks, marker="s", color=PALETTE["crimson"], lw=1.0, markersize=3.0, label=r"Fib $L_k^2$")
    inset.plot(ks, ising_blocks, marker="o", color=PALETTE["blue"], lw=1.0, markersize=3.0, label=r"Ising $2\!\cdot\!3^k$")

    inset.set_yscale("log")
    inset.set_xticks(ks)
    inset.set_xlim(-0.35, 4.35)
    inset.set_ylim(0.7, 360)
    inset.tick_params(labelsize=5.5, length=1.8, pad=1.5)
    inset.set_xlabel(r"Excited $k$ ($2\times 2$)", fontsize=5.8, labelpad=1.0)
    inset.set_ylabel(r"$\dim\,\mathcal{H}_{\mathbf{b}}$", fontsize=5.8, labelpad=1.0)
    inset.set_title("Syndrome block scaling", fontsize=6.2, pad=2.0, color="#1E293B", fontweight="bold")
    inset.spines["top"].set_visible(False)
    inset.spines["right"].set_visible(False)
    inset.legend(loc="upper left", frameon=False, fontsize=5.3, handlelength=0.9, labelspacing=0.12)

    ax.legend(loc="lower right", bbox_to_anchor=(1.0, 0.01), frameon=False, fontsize=6.2, handlelength=1.4, labelspacing=0.22)


def main():
    apply_prl_style()
    fig = plt.figure(figsize=(7.05, 3.42))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.05, 1.15], wspace=0.28)
    ax_a = fig.add_subplot(gs[0, 0])
    ax_b = fig.add_subplot(gs[0, 1])
    draw_panel_a(ax_a)
    draw_panel_b(ax_b)
    pdf_path, png_path = save_figure(fig, "fig4_landscape")
    print(f"Wrote {pdf_path} and {png_path}")


if __name__ == "__main__":
    main()
