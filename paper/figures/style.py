"""Shared Nature/Science-style Matplotlib theme and helpers for PRL figures."""

from pathlib import Path
import matplotlib.pyplot as plt


FIGURES_DIR = Path(__file__).resolve().parent
REPO_ROOT = FIGURES_DIR.parent.parent

# Clean, refined Nature/Science palette inspired by 2610.31541 & 2410.18854
PALETTE = {
    "blue": "#0B6884",       # deep ocean teal-blue (SSE open circles / primary)
    "royal": "#1D6FA5",      # crisp cerulean
    "light_blue": "#DCEFF7",
    "teal": "#157F6B",       # emerald teal (non-Abelian Z(TY))
    "light_teal": "#D9EFE9",
    "crimson": "#C43C24",    # vermilion red (ED lines / Type-III / critical marker)
    "light_crimson": "#FBE3DC",
    "amber": "#D97706",      # warm amber/ochre (clock / order)
    "light_amber": "#FEF0D5",
    "purple": "#7C3AED",     # violet (FSS intermediate L)
    "coral": "#F97316",      # warm orange (smallest L)
    "magenta": "#EC4899",    # rose pink
    "slate": "#1E293B",      # ink charcoal
    "gray": "#64748B",
    "light_gray": "#CBD5E1",
}

# Size progression palette matching fig_2410_1-1.png (warm -> violet -> cool blue)
SIZE_COLORS = ["#F28E43", "#E366A5", "#8B43D6", "#2B6DE5", "#0B84A5", "#157F6B"]
SIZE_MARKERS = ["o", "s", "D", "^", "v", "P"]


def apply_prl_style():
    """Configure crisp Nature/Science figure typography, boxed axes, and inward ticks."""
    plt.rcParams.update(
        {
            "font.family": "sans-serif",
            "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"],
            "mathtext.fontset": "dejavusans",
            "font.size": 8.0,
            "axes.labelsize": 8.5,
            "axes.titlesize": 8.5,
            "xtick.labelsize": 7.5,
            "ytick.labelsize": 7.5,
            "legend.fontsize": 7.0,
            "axes.linewidth": 0.8,
            "axes.edgecolor": "#111827",
            "xtick.direction": "in",
            "ytick.direction": "in",
            "xtick.major.width": 0.75,
            "ytick.major.width": 0.75,
            "xtick.major.size": 3.2,
            "ytick.major.size": 3.2,
            "xtick.minor.size": 1.8,
            "ytick.minor.size": 1.8,
            "xtick.top": False,
            "ytick.right": False,
            "axes.spines.top": True,
            "axes.spines.right": True,
            "savefig.bbox": "tight",
            "savefig.pad_inches": 0.03,
            "pdf.fonttype": 42,
            "ps.fonttype": 42,
        }
    )


def add_panel_label(ax, label, x=-0.16, y=1.02, fontsize=10.5):
    """Place a single clean bold lowercase Nature/Science panel letter ('a', 'b', ...)."""
    ax.text(
        x,
        y,
        label,
        transform=ax.transAxes,
        fontsize=fontsize,
        fontweight="bold",
        va="bottom",
        ha="left",
        color="#111827",
    )


def save_figure(fig, stem):
    """Save vector PDF, vector SVG, and 300-DPI PNG under paper/figures/."""
    pdf_path = FIGURES_DIR / f"{stem}.pdf"
    svg_path = FIGURES_DIR / f"{stem}.svg"
    png_path = FIGURES_DIR / f"{stem}.png"
    fig.savefig(pdf_path)
    fig.savefig(svg_path)
    fig.savefig(png_path, dpi=300)
    plt.close(fig)
    return pdf_path, svg_path, png_path
