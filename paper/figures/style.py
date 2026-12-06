"""Shared PRL publication Matplotlib styling and helper utilities."""

from pathlib import Path
import matplotlib as mpl
import matplotlib.pyplot as plt

FIGURES_DIR = Path(__file__).resolve().parent
REPO_ROOT = FIGURES_DIR.parent.parent

# Okabe-Ito / colorblind-safe PRL palette
PALETTE = {
    "blue": "#1F5A8A",
    "light_blue": "#DCE8F2",
    "teal": "#008066",
    "light_teal": "#D8EFEA",
    "crimson": "#C83E2B",
    "light_crimson": "#FADBD8",
    "amber": "#C97A00",
    "light_amber": "#FDEBD0",
    "purple": "#7D3C98",
    "slate": "#334155",
    "gray": "#64748B",
    "light_gray": "#E2E8F0",
}


def apply_prl_style():
    """Apply clean APS Physical Review Letters publication figure defaults."""
    plt.rcParams.update(
        {
            "font.family": "sans-serif",
            "font.sans-serif": ["Arial", "DejaVu Sans", "Helvetica"],
            "mathtext.fontset": "stixsans",
            "font.size": 8.0,
            "axes.titlesize": 8.5,
            "axes.labelsize": 8.2,
            "xtick.labelsize": 7.4,
            "ytick.labelsize": 7.4,
            "legend.fontsize": 7.2,
            "axes.linewidth": 0.75,
            "xtick.major.width": 0.7,
            "ytick.major.width": 0.7,
            "xtick.minor.width": 0.5,
            "ytick.minor.width": 0.5,
            "xtick.major.size": 3.0,
            "ytick.major.size": 3.0,
            "xtick.minor.size": 1.8,
            "ytick.minor.size": 1.8,
            "xtick.direction": "in",
            "ytick.direction": "in",
            "lines.linewidth": 1.25,
            "lines.markersize": 4.2,
            "pdf.fonttype": 42,
            "ps.fonttype": 42,
            "savefig.bbox": "tight",
            "savefig.pad_inches": 0.03,
        }
    )


def save_figure(fig, stem):
    """Save both vector PDF and 300-dpi PNG preview inside paper/figures/."""
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    pdf_path = FIGURES_DIR / f"{stem}.pdf"
    png_path = FIGURES_DIR / f"{stem}.png"
    fig.savefig(pdf_path, format="pdf")
    fig.savefig(png_path, format="png", dpi=300)
    plt.close(fig)
    return pdf_path, png_path
