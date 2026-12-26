"""
Deney 1 ve Deney 2: Sentetik veri uzerinde DBSCAN mekanizmasi ve
parametre duyarliligi.

Calistirma (proje kok dizininden):
    python -m src.synthetic_experiments

Uretilenler:
    results/figures/*.pdf|png       (vektorel + 300 DPI)
    results/metrics/synthetic_*.json|csv
    report/generated/*.tex          (rapordaki tablolar ve sayilar)
"""

import json
import os
import re
import time

import numpy as np
import pandas as pd
from sklearn.cluster import DBSCAN, AgglomerativeClustering, KMeans
from sklearn.datasets import make_blobs, make_circles, make_moons
from sklearn.metrics import adjusted_rand_score

from src import plot_style as ps
from src.dbscan_from_scratch import (
    BORDER,
    CORE,
    NOISE_TYPE,
    DBSCANScratch,
    elbow_point,
    k_distances,
)


def _trdec_token(m):
    whole, frac = m.group(1), m.group(2)
    # Binlik ayraçlı tam sayılar olduğu gibi kalır.
    # Üç haneli kesir yalnızca tam kısım 0 iken ondalıktır.
    if len(frac) == 3 and whole != "0":
        return m.group(0)
    return f"{whole},{frac}"


def trdec(text):
    """Tek noktalı ondalık sayıları Türkçe virgüle çevirir.

    Binlik ayraçlar korunur.
    """
    return re.sub(r"(?<![\d.,])(\d+)\.(\d+)(?![\d.])", _trdec_token, str(text))


SEED = 42
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIG = os.path.join(ROOT, "results", "figures")
MET = os.path.join(ROOT, "results", "metrics")
GEN = os.path.join(ROOT, "report", "generated")

MIN_PTS = 4  # Sander vd. (1998) sezgisi: MinPts = 2 * boyut (d = 2)
N_POINTS = 500  # Yapisal (kume) nokta sayisi
N_NOISE = 50  # Eklenen uniform gurultu (%10)


# ----------------------------------------------------------------------
# Veri uretimi
# ----------------------------------------------------------------------
def make_noisy(kind, n=N_POINTS, n_noise=N_NOISE, seed=SEED):
    """Sentetik veri + kontrollu uniform gurultu (Bolum IV-A, Deney 1).

    Donus: X (n+n_noise, 2), y (kume no; eklenen gurultu = -1)
    """
    rng = np.random.default_rng(seed)
    if kind == "moons":
        X, y = make_moons(n_samples=n, noise=0.06, random_state=seed)
    elif kind == "circles":
        X, y = make_circles(
            n_samples=n, noise=0.05, factor=0.5, random_state=seed
        )
    else:
        raise ValueError(kind)
    lo, hi = X.min(axis=0) - 0.2, X.max(axis=0) + 0.2
    noise = rng.uniform(lo, hi, size=(n_noise, 2))
    return np.vstack([X, noise]), np.concatenate([y, -np.ones(n_noise, int)])


def noise_recovery(labels, y_true):
    """DBSCAN gurultu etiketi (Denk. 5) ile eklenen gurultunun ortusmesi."""
    pred = labels == -1
    true = y_true == -1
    tp = int((pred & true).sum())
    prec = tp / max(pred.sum(), 1)
    rec = tp / max(true.sum(), 1)
    return {
        "tp": tp,
        "pred_noise": int(pred.sum()),
        "true_noise": int(true.sum()),
        "precision": round(prec, 4),
        "recall": round(rec, 4),
        "structure_as_noise": int((pred & ~true).sum()),
    }


# ----------------------------------------------------------------------
# 1) k-mesafe grafigi ile eps secimi
# ----------------------------------------------------------------------
def choose_eps(X, min_pts=MIN_PTS):
    """k-mesafe (Denk. 8) ve dirsek (Denk. 9) ile eps secer (Deney 1)."""
    kd = np.sort(k_distances(X, min_pts - 1))
    idx, eps = elbow_point(kd)
    return kd, idx, float(eps)


def fig_kdistance(datasets):
    """Sekil 2 (sol): siralanan 3-mesafe egrileri (Denk. 8-9)."""
    fig, axes = ps.plt.subplots(1, 2, figsize=(ps.COL_W, 1.55))
    out = {}
    for ax, (name, (X, _)) in zip(axes, datasets.items()):
        kd, idx, eps = choose_eps(X)
        out[name] = eps
        ax.plot(np.arange(kd.size), kd, color=ps.SERIES[0])
        ax.scatter([idx], [eps], s=22, color=ps.NOISE_C, zorder=3)
        ax.axhline(eps, color="#888888", lw=0.6, ls="--")
        ax.annotate(
            f"dirsek: ε≈{eps:.3f}",
            (idx, eps),
            xytext=(-60, 14),
            textcoords="offset points",
            fontsize=7,
        )
        ax.set_title(
            {"moons": "İki hilal", "circles": "İç içe daireler"}[name]
        )
        ax.set_xlabel("Sıralı noktalar")
    axes[0].set_ylabel(f"{MIN_PTS - 1}-mesafe")
    ps.save(fig, "fig_kdistance", FIG)
    return out


# ----------------------------------------------------------------------
# 2) Cekirdek / sinir / gurultu
# ----------------------------------------------------------------------
def fig_point_types(datasets, eps_map):
    """Sekil 2 (sag): cekirdek/sinir/gurultu ayrimi (Denk. 3-5)."""
    fig, axes = ps.plt.subplots(1, 2, figsize=(ps.COL_W, 1.75))
    out = {}
    for ax, (name, (X, y)) in zip(axes, datasets.items()):
        m = DBSCANScratch(eps=eps_map[name], min_pts=MIN_PTS).fit(X)
        ps.scatter_types(ax, X, m.labels_, m.point_type_)
        label = {"moons": "İki hilal", "circles": "Daireler"}[name]
        ax.set_title(f"{label} (ε={eps_map[name]:.3f})")
        ax.set_xticks([])
        ax.set_yticks([])
        ari = adjusted_rand_score(y, m.labels_)
        out[name] = {
            "eps": round(eps_map[name], 4),
            "min_pts": MIN_PTS,
            "n_clusters": m.n_clusters_,
            "n_core": int((m.point_type_ == CORE).sum()),
            "n_border": int((m.point_type_ == BORDER).sum()),
            "n_noise": int((m.point_type_ == NOISE_TYPE).sum()),
            "ari": round(ari, 4),
            "region_queries": m.n_region_queries_,
            "noise_recovery": noise_recovery(m.labels_, y),
        }
    h, lbl = axes[0].get_legend_handles_labels()
    fig.legend(
        h,
        lbl,
        loc="lower center",
        ncol=3,
        frameon=False,
        bbox_to_anchor=(0.5, -0.06),
        handletextpad=0.2,
    )
    ps.save(fig, "fig_point_types", FIG)
    return out


# ----------------------------------------------------------------------
# 3) Region query surecinin adim adim izlenmesi
# ----------------------------------------------------------------------
def _state_at(trace, n, t):
    """trace'in ilk t olayini oynatarak etiket durumunu yeniden kurar.
    Donus: tip dizisi (-2: bakilmadi, CORE, BORDER, NOISE_TYPE), son sorgu."""
    st = np.full(n, -2)
    last_q = None
    for ev in trace[:t]:
        kind = ev[0]
        if kind == "query":
            last_q = ev
        elif kind in ("new_cluster", "core"):
            st[ev[1]] = CORE
        elif kind in ("border", "border_from_noise"):
            st[ev[1]] = BORDER
        elif kind == "noise":
            st[ev[1]] = NOISE_TYPE
    return st, last_q


def fig_region_query_steps():
    """Sekil 1: bolge sorgusu (Denk. 2) ve BFS genislemesinin 4 ani."""
    X, _ = make_moons(n_samples=70, noise=0.07, random_state=SEED)
    rng = np.random.default_rng(SEED)
    X = np.vstack([X, rng.uniform(X.min(0) - 0.2, X.max(0) + 0.2, (8, 2))])
    eps = 0.25
    m = DBSCANScratch(eps=eps, min_pts=MIN_PTS, record_trace=True).fit(X)
    tr = m.trace_
    q_idx = [i for i, e in enumerate(tr) if e[0] == "query"]
    first_b2n = next(
        (i for i, e in enumerate(tr) if e[0] == "border_from_noise"), None
    )
    snaps = [q_idx[0] + 2, q_idx[min(12, len(q_idx) - 1)] + 2]
    snaps.append(
        first_b2n + 1 if first_b2n is not None else q_idx[len(q_idx) // 2] + 2
    )
    snaps.append(len(tr))
    titles = [
        "(a) İlk bölge sorgusu",
        "(b) Küme genişliyor",
        "(c) Gürültü → sınır" if first_b2n is not None else "(c) Ara adım",
        "(d) Sonuç",
    ]
    fig, axes = ps.plt.subplots(1, 4, figsize=(ps.FULL_W, 1.7))
    for ax, t, ttl in zip(axes, snaps, titles):
        st, last_q = _state_at(tr, len(X), t)
        if last_q is not None and t < len(tr):
            c = X[last_q[1]]
            ax.add_patch(
                ps.plt.Circle(
                    c, eps, fill=True, alpha=0.12, color=ps.SERIES[0], lw=0
                )
            )
            ax.add_patch(
                ps.plt.Circle(
                    c, eps, fill=False, ls="--", color=ps.SERIES[0], lw=0.7
                )
            )
            for j in last_q[2]:
                ax.plot(
                    [c[0], X[j, 0]],
                    [c[1], X[j, 1]],
                    color=ps.SERIES[0],
                    lw=0.3,
                    alpha=0.6,
                )
        un = st == -2
        ax.scatter(X[un, 0], X[un, 1], s=8, c="#bdbdbd", linewidths=0)
        ps.scatter_types(ax, X, None, st, s=9)
        ax.set_title(ttl)
        ax.set_aspect("equal")
        ax.set_xticks([])
        ax.set_yticks([])
    h, lbl = axes[0].get_legend_handles_labels()
    fig.legend(
        h,
        lbl,
        loc="lower center",
        ncol=3,
        frameon=False,
        bbox_to_anchor=(0.5, -0.08),
        handletextpad=0.2,
    )
    ps.save(fig, "fig_region_query_steps", FIG)
    return {
        "eps": eps,
        "min_pts": MIN_PTS,
        "n": len(X),
        "n_events": len(tr),
        "border_from_noise_events": sum(
            e[0] == "border_from_noise" for e in tr
        ),
        "n_clusters": m.n_clusters_,
    }


# ----------------------------------------------------------------------
# 4) Mesafe tabanli / hiyerarsik yontemlerle karsilastirma
# ----------------------------------------------------------------------
def fig_method_comparison(datasets, eps_map):
    """Deney 1: K-Means, Ward, tek baglanti ve DBSCAN (Bolum IV-B)."""
    X, y = datasets["moons"]
    models = {
        "K-Means (k=2)": KMeans(2, n_init=10, random_state=SEED).fit_predict(
            X
        ),
        "Ward (k=2)": AgglomerativeClustering(2, linkage="ward").fit_predict(
            X
        ),
        "Tek bağlantı (k=2)": AgglomerativeClustering(
            2, linkage="single"
        ).fit_predict(X),
        "DBSCAN": DBSCANScratch(
            eps=eps_map["moons"], min_pts=MIN_PTS
        ).fit_predict(X),
    }
    fig, axes = ps.plt.subplots(1, 4, figsize=(ps.FULL_W, 1.6))
    out = {}
    for ax, (name, lab) in zip(axes, models.items()):
        ps.scatter_clusters(ax, X, lab, s=4)
        ari = adjusted_rand_score(y, lab)
        ari_s = adjusted_rand_score(y[y >= 0], lab[y >= 0])
        out[name] = {
            "ari_all": round(ari, 4),
            "ari_structure": round(ari_s, 4),
        }
        ax.set_title(f"{name}\nARI={ari:.2f}")
        ax.set_xticks([])
        ax.set_yticks([])
    ps.save(fig, "fig_method_comparison", FIG)
    return out


# ----------------------------------------------------------------------
# 5) Parametre duyarliligi (Deney 2)
# ----------------------------------------------------------------------
EPS_GRID = np.round(np.arange(0.04, 0.42, 0.02), 2)
MINPTS_GRID = [3, 4, 5, 8, 12, 20]


def parameter_grid(X, y):
    """Deney 2: eps x MinPts parametre duyarlilik izgarasi (Bolum IV-C)."""
    rows = []
    for mp in MINPTS_GRID:
        for eps in EPS_GRID:
            lab = DBSCAN(eps=eps, min_samples=mp).fit_predict(X)
            sizes = np.bincount(lab[lab >= 0]) if (lab >= 0).any() else []
            rows.append(
                {
                    "eps": float(eps),
                    "min_pts": mp,
                    "n_clusters": len(sizes),
                    "n_noise": int((lab == -1).sum()),
                    "noise_ratio": round(float((lab == -1).mean()), 4),
                    "largest_cluster": int(max(sizes)) if len(sizes) else 0,
                    "ari": round(adjusted_rand_score(y, lab), 4),
                }
            )
    return pd.DataFrame(rows)


def fig_sensitivity(df, name):
    """Sekil 3: eps ve MinPts'in kume sayisi/gurultu/ARI etkisi."""
    fig, axes = ps.plt.subplots(1, 3, figsize=(ps.FULL_W, 1.75))
    for i, mp in enumerate(MINPTS_GRID):
        d = df[df.min_pts == mp]
        kw = {"color": ps.SERIES[i], "label": f"MinPts={mp}", "lw": 1.1}
        axes[0].plot(d.eps, d.n_clusters, **kw)
        axes[1].plot(d.eps, d.noise_ratio * 100, **kw)
        axes[2].plot(d.eps, d.ari, **kw)
    axes[0].set_ylabel("Küme sayısı")
    axes[1].set_ylabel("Gürültü oranı (%)")
    axes[1].axhline(
        N_NOISE / (N_POINTS + N_NOISE) * 100, color="#888888", ls="--", lw=0.6
    )
    axes[1].text(
        0.40,
        62,
        "--- eklenen gürültü oranı (%9,1)",
        ha="right",
        fontsize=6.5,
        color="#555555",
    )
    axes[2].set_ylabel("ARI")
    for ax in axes:
        ax.set_xlabel("ε")
    h, lbl = axes[0].get_legend_handles_labels()
    fig.legend(
        h,
        lbl,
        loc="upper center",
        ncol=6,
        frameon=False,
        bbox_to_anchor=(0.5, 1.10),
    )
    ps.save(fig, f"fig_sensitivity_{name}", FIG)


def fig_topology_grid(X):
    """Ayni veri, farkli (eps, MinPts): kume topolojisi nasil degisiyor?"""
    combos = [(0.06, 4), (0.12, 4), (0.30, 4), (0.12, 20)]
    fig, axes = ps.plt.subplots(1, 4, figsize=(ps.FULL_W, 1.55))
    for ax, (eps, mp) in zip(axes, combos):
        lab = DBSCAN(eps=eps, min_samples=mp).fit_predict(X)
        ps.scatter_clusters(ax, X, lab, s=4)
        k = len(set(lab) - {-1})
        ax.set_title(
            f"ε={eps}, MinPts={mp}\n{k} küme, "
            f"%{(lab == -1).mean() * 100:.0f} gürültü"
        )
        ax.set_xticks([])
        ax.set_yticks([])
    ps.save(fig, "fig_topology_grid", FIG)


# ----------------------------------------------------------------------
# 6) Basarisizlik senaryosu: farkli yogunluklu kumeler
# ----------------------------------------------------------------------
def fig_varying_density():
    """Iki yogun ve yakin kume + bir seyrek kume. Tek global eps ile
    ucunu birden dogru ayirmak mumkun degil: kucuk eps seyrek kumeyi
    parcalar/gurultuye atar, buyuk eps iki yogun kumeyi birlestirir.
    Karsilastirma icin HDBSCAN (Campello vd., 2013) eklenir."""
    from sklearn.cluster import HDBSCAN

    X, y = make_blobs(
        n_samples=[150, 150, 300],
        centers=[(0, 0), (0.8, 0), (4, 3)],
        cluster_std=[0.12, 0.12, 0.9],
        random_state=SEED,
    )
    kd = np.sort(k_distances(X, MIN_PTS - 1))
    _, eps_elbow = elbow_point(kd)
    out = {"eps_elbow": round(float(eps_elbow), 4), "eps_scan": []}
    for eps in np.round(np.arange(0.05, 1.01, 0.05), 2):
        lab = DBSCAN(eps=eps, min_samples=MIN_PTS).fit_predict(X)
        out["eps_scan"].append(
            {
                "eps": float(eps),
                "n_clusters": len(set(lab) - {-1}),
                "noise_ratio": round(float((lab == -1).mean()), 4),
                "ari": round(adjusted_rand_score(y, lab), 4),
            }
        )
    out["best_dbscan_ari"] = max(r["ari"] for r in out["eps_scan"])

    runs = [
        ("küçük ε", DBSCAN(eps=0.1, min_samples=MIN_PTS)),
        ("büyük ε", DBSCAN(eps=0.5, min_samples=MIN_PTS)),
        ("HDBSCAN", HDBSCAN(min_cluster_size=15, copy=False)),
    ]
    fig, axes = ps.plt.subplots(1, 4, figsize=(ps.FULL_W, 1.6))
    axes[0].plot(kd, color=ps.SERIES[0])
    axes[0].set_title("k-mesafe grafiği")
    axes[0].set_xlabel("Sıralı noktalar")
    axes[0].set_ylabel("3-mesafe")
    for ax, (ttl, model) in zip(axes[1:], runs):
        lab = model.fit_predict(X)
        if ttl != "HDBSCAN":
            axes[0].axhline(model.eps, color="#888888", lw=0.5, ls=":")
        ps.scatter_clusters(ax, X, lab, s=4)
        k = len(set(lab) - {-1})
        ari = adjusted_rand_score(y, lab)
        key = ttl if ttl == "HDBSCAN" else f"{ttl}={model.eps}"
        out[key] = {
            "n_clusters": k,
            "ari": round(ari, 4),
            "noise_ratio": round(float((lab == -1).mean()), 4),
        }
        ax.set_title(
            f"{key}: {k} küme\n"
            f"%{(lab == -1).mean() * 100:.0f} gürültü, ARI={ari:.2f}"
        )
        ax.set_xticks([])
        ax.set_yticks([])
    ps.save(fig, "fig_varying_density", FIG)
    return out


# ----------------------------------------------------------------------
# 7) Sifirdan uygulama vs scikit-learn
# ----------------------------------------------------------------------
def scratch_vs_sklearn():
    """Sifirdan DBSCAN ve scikit-learn uyumu/zamanlamasi (Bolum IV-C)."""
    agree = {"settings": 0, "core_equal": 0, "noise_equal": 0, "min_ari": 1.0}
    for kind in ("moons", "circles"):
        X, _ = make_noisy(kind)
        for mp in MINPTS_GRID:
            for eps in EPS_GRID[::2]:
                a = DBSCANScratch(eps=eps, min_pts=mp).fit(X)
                b = DBSCAN(eps=eps, min_samples=mp).fit(X)
                core_b = np.zeros(len(X), bool)
                core_b[b.core_sample_indices_] = True
                agree["settings"] += 1
                agree["core_equal"] += int(
                    np.array_equal(a.core_mask_, core_b)
                )
                agree["noise_equal"] += int(
                    np.array_equal(a.labels_ == -1, b.labels_ == -1)
                )
                agree["min_ari"] = min(
                    agree["min_ari"], adjusted_rand_score(b.labels_, a.labels_)
                )
    agree["min_ari"] = round(agree["min_ari"], 4)

    timing = []
    for n in (500, 1000, 2000, 4000):
        X, _ = make_moons(n_samples=n, noise=0.06, random_state=SEED)
        t0 = time.perf_counter()
        DBSCANScratch(eps=0.1, min_pts=MIN_PTS).fit(X)
        t1 = time.perf_counter()
        DBSCAN(eps=0.1, min_samples=MIN_PTS).fit(X)
        t2 = time.perf_counter()
        timing.append(
            {
                "n": n,
                "scratch_s": round(t1 - t0, 4),
                "sklearn_s": round(t2 - t1, 4),
            }
        )
    return agree, timing


# ----------------------------------------------------------------------
# LaTeX tablo uretimi
# ----------------------------------------------------------------------
def write_tex(point_types, comp, agree, timing, dens, steps):
    """Sentetik deney tablo ve makrolarini LaTeX'e yazar (Bolum IV)."""
    os.makedirs(GEN, exist_ok=True)
    names = {"moons": "İki hilal", "circles": "İç içe daireler"}
    lines = [
        r"\begin{tabular}{lrrrrrrr}",
        r"\toprule",
        (
            r"Veri & $\varepsilon$ & Küme & Çekirdek & Sınır & Gürültü & "
            r"G.-Kesinlik & G.-Duyarlılık \\"
        ),
        r"\midrule",
    ]
    for k, v in point_types.items():
        nr = v["noise_recovery"]
        lines.append(
            f"{names[k]} & {v['eps']:.3f} & {v['n_clusters']} & "
            f"{v['n_core']} & {v['n_border']} & {v['n_noise']} & "
            f"{nr['precision']:.2f} & {nr['recall']:.2f} \\\\"
        )
    lines += [r"\bottomrule", r"\end{tabular}"]
    with open(os.path.join(GEN, "tab_point_types.tex"), "w") as fh:
        fh.write(trdec("\n".join(lines)))

    lines = [
        r"\begin{tabular}{lrr}",
        r"\toprule",
        r"$n$ & Sıfırdan (s) & scikit-learn (s) \\",
        r"\midrule",
    ]
    for t in timing:
        lines.append(
            f"{t['n']} & {t['scratch_s']:.3f} & {t['sklearn_s']:.3f} \\\\"
        )
    lines += [r"\bottomrule", r"\end{tabular}"]
    with open(os.path.join(GEN, "tab_timing.tex"), "w") as fh:
        fh.write(trdec("\n".join(lines)))

    m = point_types["moons"]
    c = point_types["circles"]
    macros = {
        "EpsMoons": f"{m['eps']:.3f}",
        "EpsCircles": f"{c['eps']:.3f}",
        "NoiseRecMoons": f"{m['noise_recovery']['recall'] * 100:.0f}",
        "NoisePrecMoons": f"{m['noise_recovery']['precision'] * 100:.0f}",
        "NoiseRecCircles": f"{c['noise_recovery']['recall'] * 100:.0f}",
        "AriMoons": f"{m['ari']:.3f}",
        "AriCircles": f"{c['ari']:.3f}",
        "AriKmeans": f"{comp['K-Means (k=2)']['ari_all']:.2f}",
        "AriWard": f"{comp['Ward (k=2)']['ari_all']:.2f}",
        "AriSingle": f"{comp['Tek bağlantı (k=2)']['ari_all']:.2f}",
        "AriDbscan": f"{comp['DBSCAN']['ari_all']:.2f}",
        "AgreeSettings": str(agree["settings"]),
        "AgreeCore": str(agree["core_equal"]),
        "AgreeNoise": str(agree["noise_equal"]),
        "AgreeMinAri": f"{agree['min_ari']:.3f}".replace(".", ","),
        "DensEpsElbow": f"{dens['eps_elbow']:.2f}",
        "DensBestAri": f"{dens['best_dbscan_ari']:.2f}",
        "DensHdbAri": f"{dens['HDBSCAN']['ari']:.2f}",
        "StepEvents": str(steps["n_events"]),
        "StepBTN": str(steps["border_from_noise_events"]),
        "SpeedupMax": f"{
            timing[-1]['scratch_s'] / timing[-1]['sklearn_s']:.0f}",
    }
    with open(os.path.join(GEN, "synthetic_macros.tex"), "w") as f:
        for k, v in macros.items():
            f.write(f"\\newcommand{{\\{k}}}{{{trdec(v)}}}\n")


# ----------------------------------------------------------------------
# Gurultu orani ve tohum taramasi: Tablo 1'deki tek ornegin genellemesi
# ----------------------------------------------------------------------
NOISE_LEVELS = [10, 25, 50, 100, 200]
SWEEP_SEEDS = list(range(42, 52))


def noise_sweep():
    """Deney 1: gurultu orani %2-29 ve 10 tohum taramasi (Bolum IV-B)."""
    rows = []
    for kind in ("moons", "circles"):
        for nn in NOISE_LEVELS:
            for sd in SWEEP_SEEDS:
                X, y = make_noisy(kind, n_noise=nn, seed=sd)
                _, _, eps = choose_eps(X)
                lab = DBSCAN(eps=eps, min_samples=MIN_PTS).fit(X).labels_
                r = noise_recovery(lab, y)
                st = y >= 0
                rows.append(
                    {
                        "kind": kind,
                        "n_noise": nn,
                        "seed": sd,
                        "noise_pct": round(nn / (N_POINTS + nn) * 100, 1),
                        "eps": eps,
                        "precision": r["precision"],
                        "recall": r["recall"],
                        "ari_structure": adjusted_rand_score(y[st], lab[st]),
                    }
                )
    return pd.DataFrame(rows)


def write_noise_sweep(df):
    """Gurultu taramasi tablosu ve makrolarini LaTeX'e yazar (Deney 1)."""
    g = df.groupby(["kind", "n_noise"])

    def f(d, c):
        return f"{d[c].mean():.2f}$\\pm${d[c].std():.2f}"

    lines = [
        r"\begin{tabular}{rrrrr}",
        r"\toprule",
        (
            r"Gürültü (\%) & Hilal kesinlik & Hilal duyarlılık & "
            r"Daire kesinlik & Daire duyarlılık \\"
        ),
        r"\midrule",
    ]
    for nn in NOISE_LEVELS:
        m, c = g.get_group(("moons", nn)), g.get_group(("circles", nn))
        lines.append(
            f"{m.noise_pct.iloc[0]:.0f} & {f(m, 'precision')} & "
            f"{f(m, 'recall')} & {f(c, 'precision')} & "
            f"{f(c, 'recall')} \\\\"
        )
    lines += [r"\bottomrule", r"\end{tabular}"]
    with open(os.path.join(GEN, "tab_noise_sweep.tex"), "w") as fh:
        fh.write(trdec("\n".join(lines)))
    mo = df[df.kind == "moons"].groupby("n_noise")
    rec = mo.recall.mean()
    mac = {
        "SweepSeeds": str(len(SWEEP_SEEDS)),
        "SweepRecLow": f"{rec.min() * 100:.0f}",
        "SweepRecHigh": f"{rec.max() * 100:.0f}",
        "SweepRecNine": f"{rec.loc[50] * 100:.0f}",
        "SweepRecNineSd": f"{mo.recall.std().loc[50] * 100:.0f}",
        "SweepPrecNine": f"{mo.precision.mean().loc[50] * 100:.0f}",
        "SweepPrecHigh": f"{mo.precision.mean().iloc[-1] * 100:.0f}",
    }
    with open(os.path.join(GEN, "synthetic_macros.tex"), "a") as fh:
        fh.writelines(
            f"\\newcommand{{\\{k}}}{{{trdec(v)}}}\n" for k, v in mac.items()
        )


def main():
    """Deney 1-2'yi calistirip sekil, metrik ve LaTeX ciktilarini uretir."""
    np.random.seed(SEED)
    ps.apply_style()
    os.makedirs(MET, exist_ok=True)
    datasets = {k: make_noisy(k) for k in ("moons", "circles")}

    eps_map = fig_kdistance(datasets)
    point_types = fig_point_types(datasets, eps_map)
    steps = fig_region_query_steps()
    comp = fig_method_comparison(datasets, eps_map)

    grids = {}
    for name, (X, y) in datasets.items():
        df = parameter_grid(X, y)
        df.to_csv(os.path.join(MET, f"synthetic_grid_{name}.csv"), index=False)
        fig_sensitivity(df, name)
        grids[name] = df
    fig_topology_grid(datasets["moons"][0])
    dens = fig_varying_density()
    agree, timing = scratch_vs_sklearn()

    summary = {
        "seed": SEED,
        "min_pts": MIN_PTS,
        "eps_from_elbow": eps_map,
        "point_types": point_types,
        "region_query_steps": steps,
        "method_comparison": comp,
        "varying_density": dens,
        "scratch_vs_sklearn": agree,
        "timing": timing,
    }
    with open(os.path.join(MET, "synthetic_summary.json"), "w") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)
    write_tex(point_types, comp, agree, timing, dens, steps)
    sweep = noise_sweep()
    sweep.to_csv(os.path.join(MET, "synthetic_noise_sweep.csv"), index=False)
    write_noise_sweep(sweep)
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
