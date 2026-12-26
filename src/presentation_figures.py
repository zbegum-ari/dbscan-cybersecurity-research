"""
Seminer sunumu icin sade kavram gorselleri (buyuk yazi, eksen yok).

Calistirma:  python -m src.presentation_figures
Cikti:       results/figures/pres_*.png (200 DPI)

Not: pres_network.png KAVRAMSAL bir semadir (uretilmis noktalar);
gercek veri sonucu degildir ve sunumda boyle etiketlenir.
"""

import os

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.datasets import make_blobs

from src import plot_style as ps
from src.dbscan_from_scratch import DBSCANScratch
from src.synthetic_experiments import make_noisy

SEED = 42
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIG = os.path.join(ROOT, "results", "figures")
BG = "#F7F6F2"
INK = "#14213D"


def style():
    """Sunum gorselleri icin sade buyuk yazi matplotlib stilini uygular."""
    ps.apply_style()
    ps.plt.rcParams.update(
        {
            "font.family": "sans-serif",
            "font.sans-serif": ["DejaVu Sans"],
            "font.size": 15,
            "axes.titlesize": 17,
            "axes.grid": False,
            "figure.facecolor": BG,
            "axes.facecolor": BG,
            "savefig.facecolor": BG,
            "text.color": INK,
        }
    )


def bare(ax):
    """Eksen cizgilerini ve isaretlerini gizleyip esit olcek ayarlar."""
    ax.set_xticks([])
    ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.set_aspect("equal")


def save(fig, name):
    """Sunum gorselini 200 DPI PNG olarak results/figures altina yazar."""
    os.makedirs(FIG, exist_ok=True)
    fig.savefig(
        os.path.join(FIG, name + ".png"),
        dpi=200,
        bbox_inches="tight",
        pad_inches=0.15,
    )
    ps.plt.close(fig)


def fig_moons_raw(X):
    """Sunum: etiketlenmemis ham iki hilal verisini cizer."""
    fig, ax = ps.plt.subplots(figsize=(7, 3.6))
    ax.scatter(X[:, 0], X[:, 1], s=14, c="#8a8a8a", linewidths=0)
    bare(ax)
    save(fig, "pres_moons_raw")


def fig_kmeans_vs_dbscan(X):
    """Sunum: K-Means ve DBSCAN ciktilarini yan yana gosterir."""
    km = KMeans(2, n_init=10, random_state=SEED).fit_predict(X)
    db = DBSCANScratch(eps=0.102, min_pts=4).fit_predict(X)
    fig, axes = ps.plt.subplots(1, 2, figsize=(12.5, 3.9))
    for ax, lab, ttl in [
        (axes[0], km, "K-Means (k = 2): şekli kesiyor"),
        (axes[1], db, "DBSCAN: şekli izliyor (gri × = gürültü)"),
    ]:
        ps.scatter_clusters(ax, X, lab, s=14)
        ax.set_title(ttl, color=INK, pad=10)
        bare(ax)
    save(fig, "pres_kmeans_vs_dbscan")


def fig_clustering():
    """Sunum: kumeleme kavramini once/sonra semasiyla gosterir."""
    X, _ = make_blobs(
        n_samples=[90, 90, 90],
        centers=[(0, 0), (4, 1), (1.5, 4)],
        cluster_std=0.7,
        random_state=SEED,
    )
    lab = KMeans(3, n_init=10, random_state=SEED).fit_predict(X)
    fig, axes = ps.plt.subplots(1, 2, figsize=(11, 4.2))
    axes[0].scatter(X[:, 0], X[:, 1], s=16, c="#8a8a8a", linewidths=0)
    axes[0].set_title("Önce: etiketsiz veri")
    for c in range(3):
        m = lab == c
        axes[1].scatter(X[m, 0], X[m, 1], s=16, c=ps.SERIES[c], linewidths=0)
    axes[1].set_title("Sonra: algoritmanın bulduğu gruplar")
    for ax in axes:
        bare(ax)
    fig.text(0.5, 0.48, "→", ha="center", va="center", fontsize=44, color=INK)
    save(fig, "pres_clustering")


def fig_concept():
    """MinPts = 4, eps = 1: bir cekirdek, bir sinir, bir gurultu noktasi."""
    rng = np.random.default_rng(3)
    dense = rng.normal([0, 0], 0.32, size=(22, 2))
    noise = np.array([4.0, 0.4])
    # Cekirdek: yogun bulutun en sagindaki cekirdek nokta. Sinir: ondan
    # saga dogru, cekirdegin eps-komsulugunda kalan ama kendisi cekirdek
    # olmayan ilk konum (DBSCAN'in kendisine kontrol ettirilir).
    base = DBSCANScratch(eps=1.0, min_pts=4).fit(dense)
    core = dense[base.core_mask_][np.argmax(dense[base.core_mask_][:, 0])]
    for step in np.arange(0.98, 0.4, -0.02):
        border = core + np.array([step, 0.25])
        trial = DBSCANScratch(eps=1.0, min_pts=4).fit(
            np.vstack([dense, border, noise])
        )
        if trial.point_type_[-2] == 1 and np.linalg.norm(border - core) <= 1.0:
            break
    pts = np.vstack([dense, border, noise])
    m = DBSCANScratch(eps=1.0, min_pts=4).fit(pts)
    ci = int(np.where((dense == core).all(axis=1))[0][0])
    colors = {0: ps.CORE_C, 1: ps.BORDER_C, 2: ps.NOISE_C}
    fig, ax = ps.plt.subplots(figsize=(11, 5.2))
    for i, p in enumerate(pts[:-2]):
        ax.scatter(
            *p, s=60, c=colors[m.point_type_[i]], zorder=3, linewidths=0
        )
    specs = [
        (core, ci, "Çekirdek\nmenzilde ≥ 4 nokta"),
        (
            border,
            len(pts) - 2,
            "Sınır\nkendisi seyrek ama\nçekirdeğin menzilinde",
        ),
        (noise, len(pts) - 1, "Gürültü\nhiçbir çekirdeğe\nyakın değil"),
    ]
    offsets = [(-2.3, 1.6), (-0.2, 2.1), (0.2, -2.3)]
    for (p, i, txt), (dx, dy) in zip(specs, offsets):
        t = m.point_type_[i]
        ax.add_patch(
            ps.plt.Circle(p, 1.0, fill=True, alpha=0.10, color=colors[t], lw=0)
        )
        ax.add_patch(
            ps.plt.Circle(p, 1.0, fill=False, ls="--", color=colors[t], lw=1.8)
        )
        ax.scatter(
            *p, s=170, c=colors[t], zorder=4, edgecolors=INK, linewidths=1.2
        )
        ax.annotate(
            txt,
            p,
            xytext=(p[0] + dx, p[1] + dy),
            fontsize=15,
            color=INK,
            ha="center",
            arrowprops={"arrowstyle": "-", "color": "#777777", "lw": 1},
        )
    ax.annotate(
        "",
        xy=(core[0] + 1.0, core[1]),
        xytext=core,
        arrowprops={"arrowstyle": "<->", "color": INK, "lw": 1.4},
    )
    ax.text(
        core[0] + 0.5,
        core[1] - 1.45,
        "ε = menzil",
        fontsize=17,
        ha="center",
        color=INK,
    )
    ax.set_xlim(-3.8, 5.6)
    ax.set_ylim(-2.8, 3.6)
    bare(ax)
    save(fig, "pres_concept")


def fig_network():
    """Kavramsal: normal trafik bulutu, seyrek supheli akislar ve yogun
    bir saldiri patlamasi (DDoS gibi)."""
    rng = np.random.default_rng(7)
    normal = np.vstack(
        [
            rng.normal([0, 0], [1.1, 0.8], (420, 2)),
            rng.normal([2.6, 1.4], [0.6, 0.5], (160, 2)),
        ]
    )
    odd = np.array(
        [[2.6, -3.6], [-3.6, 2.6], [4.6, 3.6], [-3.2, -2.4], [6.0, 1.0]]
    )
    burst = rng.normal([6.6, -3.2], 0.12, (90, 2))
    fig, ax = ps.plt.subplots(figsize=(11, 5.0))
    ax.scatter(
        normal[:, 0], normal[:, 1], s=10, c=ps.CORE_C, alpha=0.7, linewidths=0
    )
    ax.scatter(
        odd[:, 0], odd[:, 1], s=90, c=ps.NOISE_C, marker="x", linewidths=2.5
    )
    ax.scatter(burst[:, 0], burst[:, 1], s=10, c=ps.SERIES[1], linewidths=0)
    ax.text(
        0.2,
        -2.6,
        "Normal trafik:\nkalabalık ve yoğun",
        fontsize=15,
        ha="center",
        color=INK,
    )
    ax.text(
        -3.6,
        3.3,
        "Tek tük, alışılmadık akışlar\n→ DBSCAN'e göre gürültü",
        fontsize=15,
        ha="left",
        color="#A12C2C",
    )
    ax.text(
        6.6,
        -2.2,
        "Saldırı patlaması (DDoS):\n"
        "çok sayıda benzer akış\n"
        "→ kendi yoğun kümesi!",
        fontsize=15,
        ha="center",
        color="#A4470F",
    )
    ax.set_xlim(-4.5, 8.6)
    ax.set_ylim(-4.0, 4.4)
    bare(ax)
    ax.set_aspect("auto")
    save(fig, "pres_network")


def fig_novelty_family():
    """Sunum: Pazartesi profiline gore aile bazinda tespit cubuk grafigi."""
    nv = pd.read_csv(
        os.path.join(ROOT, "results", "metrics", "cic_novelty_seeds.csv")
    )
    cols_ = [c for c in nv if c.startswith("det_")]
    det = {c[4:]: nv[c].mean() for c in cols_}
    sd = {c[4:]: nv[c].std() for c in cols_}
    order = sorted([k for k in det if k != "Benign"], key=lambda k: det[k])
    names = order + ["Benign\n(yanlış alarm)"]
    keys = order + ["Benign"]
    vals = [det[k] for k in keys]
    errs = [sd[k] for k in keys]
    cols = [ps.SERIES[0]] * len(order) + ["#9a9a9a"]
    fig, ax = ps.plt.subplots(figsize=(8, 5.2))
    y = np.arange(len(names))
    ax.barh(
        y,
        vals,
        color=cols,
        height=0.62,
        xerr=errs,
        error_kw={"ecolor": "#555555", "elinewidth": 1.2, "capsize": 3},
    )
    for yi, v, e in zip(y, vals, errs):
        ax.text(
            v + e + 2,
            yi,
            f"%{v:.1f}".replace(".", ","),
            va="center",
            fontsize=15,
            color=INK,
        )
    ax.set_yticks(y, names, fontsize=15)
    ax.set_xlim(0, 118)
    ax.set_xticks([])
    for sp in ("top", "right", "bottom"):
        ax.spines[sp].set_visible(False)
    ax.set_title(
        f"Pazartesi profiline göre anomali sayılan akışlar ({len(nv)} tekrar)"
    )
    save(fig, "pres_novelty_family")


def fig_baselines():
    """Yenilik modunda DBSCAN skoru ve karsilastirma skorlari (ROC-AUC)."""
    nv = pd.read_csv(
        os.path.join(ROOT, "results", "metrics", "cic_novelty_seeds.csv")
    )
    meth = [
        ("lof", "LOF"),
        ("knn1", "En yakın nokta (1-NN)"),
        ("dbscan", "DBSCAN çekirdeği"),
        ("kdist", "43. komşu (k-NN)"),
        ("iforest", "Isolation Forest"),
    ]
    m = [nv[f"{k}_roc"].mean() for k, _ in meth]
    e = [nv[f"{k}_roc"].std() for k, _ in meth]
    cols = [ps.SERIES[0] if k == "dbscan" else "#B9BCC2" for k, _ in meth]
    fig, ax = ps.plt.subplots(figsize=(8, 4.6))
    y = np.arange(len(meth))
    ax.barh(
        y,
        m,
        color=cols,
        height=0.6,
        xerr=e,
        error_kw={"ecolor": "#555555", "elinewidth": 1.2, "capsize": 3},
    )
    for yi, v, er in zip(y, m, e):
        ax.text(
            v + er + 0.006,
            yi,
            f"{v:.3f}".replace(".", ","),
            va="center",
            fontsize=15,
            color=INK,
        )
    ax.set_yticks(y, [n for _, n in meth], fontsize=15)
    ax.set_xlim(0.5, 0.92)
    ax.axvline(0.5, color="#999999", lw=0.8)
    ax.set_xlabel("ROC-AUC (0,5 = rastgele)", fontsize=14)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    save(fig, "pres_baselines")


def fig_contamination_annotated():
    """Saldiri orani grafigi, sunum icin buyuk yazi ve tek bir isaretle."""
    cf = pd.read_csv(
        os.path.join(
            ROOT, "results", "metrics", "cic_contamination_family.csv"
        )
    )
    g = cf.groupby(["contam", "family"]).noise_pct.mean().reset_index()
    fams = ["DoS", "DDoS", "PortScan", "BruteForce", "Botnet", "WebAttack"]
    fig, ax = ps.plt.subplots(figsize=(10, 5.6))
    for i, f in enumerate(fams):
        d = g[g.family == f]
        lw = 3.2 if f in ("DDoS", "DoS") else 1.8
        ax.plot(
            d.contam * 100,
            d.noise_pct,
            marker="o",
            ms=7,
            lw=lw,
            color=ps.SERIES[i],
            label=f,
        )
    dd = g[(g.family == "DDoS")]
    y1 = float(dd[dd.contam == 0.01].noise_pct.iloc[0])
    ax.annotate(
        f"DDoS: %{y1:.0f} gürültü\n(saldırı az, yalnız kalıyor)",
        xy=(1, y1),
        xytext=(4.5, 88),
        fontsize=15,
        color=INK,
        arrowprops={"arrowstyle": "->", "color": INK, "lw": 1.4},
    )
    ax.annotate(
        "%5'te sıfıra iniyor\n(kendi kalabalığını kurdu)",
        xy=(5, 0.5),
        xytext=(9, 38),
        fontsize=15,
        color=INK,
        arrowprops={"arrowstyle": "->", "color": INK, "lw": 1.4},
    )
    ax.set_xticks([1, 5, 10, 20], ["%1", "%5", "%10", "%20"])
    ax.set_xlabel("Örneklemdeki saldırı oranı", fontsize=16)
    ax.set_ylabel("Gürültü sayılan saldırı (%)", fontsize=16)
    ax.set_ylim(-3, 103)
    ax.tick_params(labelsize=14)
    ax.grid(True, color="#E3DFD6", lw=0.8)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax.legend(
        ncol=3,
        frameon=False,
        fontsize=14,
        loc="upper center",
        bbox_to_anchor=(0.5, 1.2),
    )
    save(fig, "pres_contamination")


def main():
    """Tum sunum gorsellerini results/figures altina uretir."""
    style()
    X, _ = make_noisy("moons")
    fig_moons_raw(X)
    fig_kmeans_vs_dbscan(X)
    fig_clustering()
    fig_concept()
    fig_network()
    fig_novelty_family()
    fig_contamination_annotated()
    fig_baselines()
    print("sunum gorselleri:", FIG)


if __name__ == "__main__":
    main()
