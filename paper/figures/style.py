"""Shared Nature/Science-style Matplotlib theme and native-scale helpers for PRL figures."""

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

# Size progression palette (warm -> violet -> cool blue -> emerald)
SIZE_COLORS = ["#F28E43", "#E366A5", "#8B43D6", "#2B6DE5", "#0B84A5", "#157F6B"]
SIZE_MARKERS = ["o", "s", "D", "^", "v", "P"]


def apply_prl_style():
    """Configure two-column Nature/Science typography at native print scale (no tight bbox)."""
    plt.rcParams.update(
        {
            "font.family": "sans-serif",
            "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"],
            "mathtext.fontset": "dejavusans",
            "font.size": 7.8,
            "axes.labelsize": 8.0,
            "axes.titlesize": 8.0,
            "xtick.labelsize": 7.0,
            "ytick.labelsize": 7.0,
            "legend.fontsize": 6.8,
            "axes.linewidth": 0.75,
            "axes.edgecolor": "#111827",
            "xtick.direction": "in",
            "ytick.direction": "in",
            "xtick.major.width": 0.70,
            "ytick.major.width": 0.70,
            "xtick.minor.width": 0.55,
            "ytick.minor.width": 0.55,
            "xtick.major.size": 3.0,
            "ytick.major.size": 3.0,
            "xtick.minor.size": 1.6,
            "ytick.minor.size": 1.6,
            "xtick.top": False,
            "ytick.right": False,
            "axes.spines.top": True,
            "axes.spines.right": True,
            "savefig.bbox": None,
            "pdf.fonttype": 42,
            "ps.fonttype": 42,
        }
    )


def apply_prl_single_col_style():
    """Configure 3.40 in single-column typography at native 1.00x print scale."""
    apply_prl_style()
    plt.rcParams.update(
        {
            "font.size": 7.4,
            "axes.labelsize": 7.6,
            "axes.titlesize": 7.8,
            "xtick.labelsize": 6.6,
            "ytick.labelsize": 6.6,
            "legend.fontsize": 5.8,
            "axes.linewidth": 0.70,
            "xtick.major.size": 2.6,
            "ytick.major.size": 2.6,
            "xtick.minor.size": 1.4,
            "ytick.minor.size": 1.4,
            "savefig.bbox": None,
        }
    )


def add_panel_label(ax, label, x=0.00, y=1.03, fontsize=8.8):
    """Place a tight bold lowercase panel letter flush above the top-left frame."""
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
        clip_on=False,
    )


def save_figure(fig, stem, png_dpi=320):
    """Save native-scale vector PDF, vector SVG, and 320-DPI PNG under paper/figures/."""
    pdf_path = FIGURES_DIR / f"{stem}.pdf"
    svg_path = FIGURES_DIR / f"{stem}.svg"
    png_path = FIGURES_DIR / f"{stem}.png"
    fig.savefig(pdf_path, bbox_inches=None)
    fig.savefig(svg_path, bbox_inches=None)
    fig.savefig(png_path, dpi=png_dpi, bbox_inches=None)
    plt.close(fig)
    return pdf_path, svg_path, png_path
