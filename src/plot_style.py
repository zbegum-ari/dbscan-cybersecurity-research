"""Ortak grafik ayarlari: IEEE tek sutun genisligi.

Vektorel PDF ve 300 DPI PNG uretir.
"""

import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

# Kategorik renk sirasi (sabit sira, dongu yok)
SERIES = [
    "#257de0",
    "#f47230",
    "#00b894",
    "#f2a600",
    "#ee7fac",
    "#008a17",
    "#7f77dd",
    "#5f5e5a",
]
# Nokta tipleri: renk + sekil (renk korlugu ve siyah-beyaz baski icin)
CORE_C, BORDER_C, NOISE_C = "#257de0", "#f2a600", "#d03b3b"
GRID_C = "#d9d9d9"
TEXT_C = "#2b2b2b"

COL_W = 3.5  # IEEE tek sutun (inc)
FULL_W = 7.16  # IEEE cift sutun (inc)


def apply_style():
    """IEEE tek/cift sutun uyumlu ortak matplotlib stilini uygular."""
    plt.rcParams.update(
        {
            "font.family": "serif",
            "font.serif": ["DejaVu Serif"],
            "font.size": 8,
            "axes.titlesize": 8,
            "axes.labelsize": 8,
            "legend.fontsize": 7,
            "xtick.labelsize": 7,
            "ytick.labelsize": 7,
            "axes.edgecolor": "#888888",
            "axes.linewidth": 0.6,
            "axes.grid": True,
            "grid.color": GRID_C,
            "grid.linewidth": 0.4,
            "axes.axisbelow": True,
            "lines.linewidth": 1.4,
            "savefig.bbox": "tight",
            "savefig.pad_inches": 0.02,
            "pdf.fonttype": 42,
        }
    )


def save(fig, name, outdir):
    """Sekli hem vektorel PDF hem 300 DPI PNG olarak kaydeder."""
    os.makedirs(outdir, exist_ok=True)
    fig.savefig(
        os.path.join(outdir, name + ".pdf"),
        metadata={"CreationDate": None, "ModDate": None},
    )
    fig.savefig(os.path.join(outdir, name + ".png"), dpi=300)
    plt.close(fig)


def scatter_types(ax, X, labels, types, s=7):
    """Cekirdek (daire), sinir (ucgen), gurultu (carpi) noktalarini cizer."""
    from src.dbscan_from_scratch import BORDER, CORE, NOISE_TYPE

    m = types == CORE
    ax.scatter(
        X[m, 0],
        X[m, 1],
        s=s,
        c=CORE_C,
        marker="o",
        linewidths=0,
        label="Çekirdek",
    )
    m = types == BORDER
    ax.scatter(
        X[m, 0],
        X[m, 1],
        s=s + 6,
        c=BORDER_C,
        marker="^",
        edgecolors="#7a5600",
        linewidths=0.3,
        label="Sınır",
    )
    m = types == NOISE_TYPE
    ax.scatter(
        X[m, 0],
        X[m, 1],
        s=s + 6,
        c=NOISE_C,
        marker="x",
        linewidths=0.8,
        label="Gürültü",
    )


def scatter_clusters(ax, X, labels, s=6):
    """Kume renkleri (sabit sira); gurultu gri carpi."""
    for c in sorted(set(labels) - {-1}):
        m = labels == c
        ax.scatter(
            X[m, 0], X[m, 1], s=s, c=SERIES[c % len(SERIES)], linewidths=0
        )
    m = labels == -1
    ax.scatter(
        X[m, 0], X[m, 1], s=s + 4, c="#888888", marker="x", linewidths=0.6
    )
