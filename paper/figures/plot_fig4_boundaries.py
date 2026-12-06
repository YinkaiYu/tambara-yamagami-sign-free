"""Generate Figure 4: Single-column (3.40 in, 2x1) TQD torus holonomy and Fibonacci branching."""

import json
import math

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from style import PALETTE, REPO_ROOT, add_panel_label, apply_prl_single_col_style, save_figure


def load_holonomy_counts():
    """Load exact H^3(G, U(1)) holonomy audit counts from code/tqd_holonomy/results/holonomy_audit.json."""
    path = REPO_ROOT / "code" / "tqd_holonomy" / "results" / "holonomy_audit.json"
    audit = json.loads(path.read_text(encoding="utf-8"))
    order = [
        ("Z2", r"$\mathbb{Z}_2$ ($\mathbb{Z}_2$)"),
        ("Z3", r"$\mathbb{Z}_3$ ($\mathbb{Z}_3$)"),
        ("Z4", r"$\mathbb{Z}_4$ ($\mathbb{Z}_4$)"),
        ("S3", r"$S_3$ ($\mathbb{Z}_2\times\mathbb{Z}_3$)"),
        ("Q8", r"$Q_8$ ($\mathbb{Z}_8$)"),
        ("D4", r"$D_4$ ($\mathbb{Z}_4\times\mathbb{Z}_2^2$)"),
        ("Z2^3", r"$\mathbb{Z}_2^3$ ($\mathbb{Z}_2^7$)"),
    ]
    rows = []
    for key, label in order:
        g = audit["groups"][key]
        n_pos = sum(o["classes"] for o in g["outcomes"] if o["negative_triples"] == 0)
        n_neg = sum(o["classes"] for o in g["outcomes"] if o["negative_triples"] > 0)
        rows.append((label, n_pos, n_neg))
    return rows


def compute_fibonacci_sequential_tree(lengths=(4, 6, 8, 10, 12, 14)):
    """Exact sequential F-move operator nonzeros (1e-12 entry threshold)."""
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
        rows.append((L, dim, nnz, neg, 2 * dim))
    return rows


def compute_syndrome_dimensions(ks):
    """Exact 2x2 torus fixed-syndrome block dimensions dim H_b(k) from SM formulas."""
    # Lucas numbers L_0=2, L_1=1, L_k = L_{k-1} + L_{k-2}
    lucas = [2, 1]
    while len(lucas) <= int(max(ks)):
        lucas.append(lucas[-1] + lucas[-2])
    dim_tc = np.array([4 if int(k) % 2 == 0 else 0 for k in ks], dtype=float)
    dim_fib = np.array([lucas[int(k)] ** 2 for k in ks], dtype=float)
    dim_ising = np.array([2 * (3 ** int(k)) + 1 + 6 * ((-1) ** int(k)) for k in ks], dtype=float)
    return dim_tc, dim_fib, dim_ising


def draw_panel_a(ax):
    """Panel a: 167-class T^2 holonomy audit across 7 gauge groups + Z2^3 Type-III inset."""
    rows = load_holonomy_counts()
    groups = [r[0] for r in rows]
    pos_counts = np.array([r[1] for r in rows], dtype=float)
    neg_counts = np.array([r[2] for r in rows], dtype=float)
    y = np.arange(len(groups))[::-1]

    ax.barh(y, pos_counts, height=0.58, color=PALETTE["blue"], edgecolor="none", label=r"$\Phi_\omega \equiv +1$ (103)")
    ax.barh(
        y, neg_counts, left=pos_counts, height=0.58, color=PALETTE["crimson"], edgecolor="none",
        label=r"Some $\Phi_\omega = -1$ (64)",
    )

    for yi, p, n in zip(y, pos_counts, neg_counts):
        tot = int(p + n)
        if n == 0:
            ax.text(tot + 2.2, yi, f"{int(p)}", va="center", ha="left", fontsize=6.4, color="#1E293B")
        else:
            ax.text(p / 2.0, yi, f"{int(p)}", va="center", ha="center", fontsize=6.4, color="white", fontweight="bold")
            ax.text(p + n / 2.0, yi, f"{int(n)}", va="center", ha="center", fontsize=6.4, color="white", fontweight="bold")
            ax.text(tot + 2.2, yi, f"{tot}", va="center", ha="left", fontsize=6.4, color="#1E293B", fontweight="bold")

    ax.set_yticks(y)
    ax.set_yticklabels(groups, fontsize=6.9)
    ax.set_xlim(0, 144)
    ax.set_ylim(-0.62, 6.62)
    ax.set_xticks([0, 25, 50, 75, 100, 125])
    ax.set_xlabel(r"Classes in $H^3(G,U(1))$", labelpad=2.0)
    ax.legend(loc="center right", bbox_to_anchor=(0.98, 0.36), frameon=False, fontsize=6.1, handlelength=1.05)

    # Spacious inset for Z2^3 Type-III triples & spatial sectors
    ins = ax.inset_axes([0.37, 0.53, 0.59, 0.38])
    ins.barh([0.92], [344], height=0.42, color=PALETTE["blue"])
    ins.barh([0.92], [168], left=[344], height=0.42, color=PALETTE["crimson"])
    ins.barh([0.0], [22 * 8], height=0.42, color=PALETTE["blue"])
    ins.barh([0.0], [42 * 8], left=[22 * 8], height=0.42, color=PALETTE["crimson"])

    ins.text(172, 0.92, "344 (+1)", ha="center", va="center", color="white", fontsize=5.5, fontweight="bold")
    ins.text(344 + 84, 0.92, "168 (-1)", ha="center", va="center", color="white", fontsize=5.3, fontweight="bold")
    ins.text(88, 0.0, r"22 ($E_0$)", ha="center", va="center", color="white", fontsize=5.5, fontweight="bold")
    ins.text(176 + 168, 0.0, r"42 ($E_0\!+\!1$)", ha="center", va="center", color="white", fontsize=5.3, fontweight="bold")

    ins.set_yticks([0.0, 0.92])
    ins.set_yticklabels(["Sectors", "Triples"], fontsize=6.0)
    ins.set_xlim(0, 512)
    ins.set_ylim(-0.42, 1.50)
    ins.set_xticks([])
    ins.tick_params(length=0)
    ins.set_title(r"$\mathbb{Z}_2^3$ Type-III", fontsize=6.4, pad=2.5)
    for sp in ("top", "right", "bottom", "left"):
        ins.spines[sp].set_visible(False)

    add_panel_label(ax, "a", x=0.00, y=1.03, fontsize=8.8)


def draw_panel_b(ax):
    """Panel b: Non-Abelian operator growth O((1+sqrt(2))^L) vs Ising tree & exact syndrome inset."""
    fib_rows = compute_fibonacci_sequential_tree()
    Ls = np.array([r[0] for r in fib_rows], dtype=float)
    fib_nnz = np.array([r[2] for r in fib_rows], dtype=float)
    fib_neg = np.array([r[3] for r in fib_rows], dtype=float)
    ising_ops = np.array([2 ** (L // 2) for L in Ls], dtype=float)

    base_r = 1.0 + math.sqrt(2.0)
    l_fine = np.linspace(6.0, 14.2, 80)
    ref_line = (1.38 * fib_nnz[-1]) * (base_r ** (l_fine - 14.0))

    ax.plot(l_fine, ref_line, ls="--", lw=0.95, color="#94A3B8", label=r"Guide $\propto (1+\sqrt{2})^L$", zorder=1)
    ax.plot(Ls, fib_nnz, "-s", ms=3.5, lw=1.15, color=PALETTE["crimson"], label=r"Fib $\mathrm{nnz}(\tilde{P}_0)$ ($>10^{-12}$)", zorder=3)
    mask_neg = fib_neg > 0
    ax.plot(
        Ls[mask_neg], fib_neg[mask_neg], ":^", ms=3.5, lw=1.05, color=PALETTE["amber"], mfc="white", mew=0.90,
        label=r"Fib negative", zorder=2,
    )
    ax.plot(Ls, ising_ops, "-o", ms=3.4, lw=1.15, color=PALETTE["blue"], label=r"Ising ($2\cdot\mathrm{dim}$, 0 neg)", zorder=3)

    ax.set_yscale("log")
    ax.set_xlim(3.5, 14.6)
    ax.set_ylim(0.26, 6.0e5)
    ax.set_xticks([4, 6, 8, 10, 12, 14])
    ax.set_yticks([1e0, 1e1, 1e2, 1e3, 1e4, 1e5])
    ax.set_xlabel(r"Fusion-tree anyon count $L$", labelpad=2.0)
    ax.set_ylabel(r"Operator nonzeros $\mathrm{nnz}(\tilde{P}_0)$", labelpad=2.0)
    ax.legend(loc="lower right", bbox_to_anchor=(0.99, 0.01), frameon=False, fontsize=5.3, handlelength=1.10, labelspacing=0.15, borderpad=0.1)

    # Exact syndrome block inset on symlog scale so Toric Code odd-k zeros (4,0,4,0,4) plot honestly inside the frame
    ins = ax.inset_axes([0.17, 0.56, 0.45, 0.39])
    ks = np.array([0, 1, 2, 3, 4], dtype=float)
    dim_tc, dim_fib, dim_ising = compute_syndrome_dimensions(ks)

    ins.plot(ks, dim_tc, "--D", ms=2.2, lw=0.80, color=PALETTE["teal"], mfc="white", mew=0.75, label="Toric code", zorder=3)
    ins.plot(ks, dim_fib, "-s", ms=2.1, lw=0.85, color=PALETTE["crimson"], label=r"Fib $L_k^2$", zorder=3)
    ins.plot(ks, dim_ising, "-o", ms=2.1, lw=0.85, color=PALETTE["blue"], label=r"Ising $2\cdot 3^k\!+\!1\!+\!6(-1)^k$", zorder=3)
    ins.set_yscale("symlog", linthresh=1.0, linscale=0.55)
    ins.set_xlim(-0.35, 4.35)
    ins.set_ylim(-0.35, 55000)
    ins.set_xticks([0, 1, 2, 3, 4])
    ins.set_yticks([0, 1, 10, 100, 1000])
    ins.set_yticklabels(["0", "1", r"$10^1$", r"$10^2$", r"$10^3$"])
    ins.set_xlabel(r"Excited $k$", fontsize=5.4, labelpad=0.8)
    ins.set_ylabel(r"$\dim\mathcal{H}_{\mathbf{b}}$", fontsize=5.7, labelpad=1.0)
    ins.tick_params(labelsize=5.2, length=2.0, pad=1.2)
    ins.legend(loc="upper left", bbox_to_anchor=(0.01, 1.03), frameon=False, fontsize=4.8, handlelength=0.88, borderpad=0.05, labelspacing=0.10)
    for sp in ("top", "right"):
        ins.spines[sp].set_visible(False)

    add_panel_label(ax, "b", x=0.00, y=1.03, fontsize=8.8)


def main():
    apply_prl_single_col_style()
    fig, (ax_a, ax_b) = plt.subplots(
        2, 1, figsize=(3.40, 4.20), gridspec_kw={"height_ratios": [1.05, 1.00], "hspace": 0.34}
    )
    fig.subplots_adjust(left=0.225, right=0.975, top=0.945, bottom=0.095)
    draw_panel_a(ax_a)
    draw_panel_b(ax_b)
    pdf_path, svg_path, png_path = save_figure(fig, "fig4_boundaries")
    print(f"Wrote {pdf_path}, {svg_path}, and {png_path}")


if __name__ == "__main__":
    main()
