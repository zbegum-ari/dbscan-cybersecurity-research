"""
Deney 3: CICIDS2017 uzerinde DBSCAN ile ag trafigi anomali tespiti.

Calistirma (proje kok dizininden, veri data/raw altindayken):
    python -m src.network_anomaly_detection            # tam deney
    python -m src.network_anomaly_detection --quick    # hizli kontrol

Deney kurgusu
-------------
3A  Gozetimsiz tespit: karisik orneklem (benign + %5 saldiri) uzerinde
    DBSCAN; "gurultu = saldiri" varsayimiyla ikili metrikler; saldiri
    ailelerinin gurultu/kume dagilimi; kume safligi.
3B  Parametre duyarliligi: eps carpani x MinPts izgarasi.
3C  Kontaminasyon taramasi: saldiri orani %1 -> %20 artarken saldirilar
    gurultu olmaktan cikip kendi yogun kumelerini olusturuyor mu?
3D  Olcekleme ablasyonu: robust / standard / log'suz.
3E  Yenilik (novelty) modu: DBSCAN yalnizca Pazartesi (tamamen benign
    gun) trafigiyle kurulur; test akisinin skoru = en yakin cekirdek
    noktaya uzaklik. Surekli skor oldugu icin ROC-AUC burada anlamlidir.
    Karsilastirma: LOF (Breunig vd., 2000).
Ayrica: sifirdan DBSCAN ile scikit-learn'in gercek veride uyumu.

Etiketler DBSCAN'e, olceklemeye veya eps secimine HICBIR asamada girmez.
Yalnizca (a) orneklem kompozisyonunu kurmak (kontaminasyon oranini
sabitlemek) ve (b) sonuclari degerlendirmek icin kullanilir.
"""

import argparse
import json
import os
import re
import time

import numpy as np
import pandas as pd
from sklearn.cluster import DBSCAN
from sklearn.decomposition import PCA
from sklearn.ensemble import IsolationForest
from sklearn.neighbors import LocalOutlierFactor, NearestNeighbors

from src import evaluation as ev
from src import plot_style as ps
from src.data_preprocessing import (
    FEATURES,
    FlowTransformer,
    clean,
    load_raw,
    outlier_summary,
)
from src.dbscan_from_scratch import DBSCANScratch, elbow_point

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "data", "raw")
FIG = os.path.join(ROOT, "results", "figures")
MET = os.path.join(ROOT, "results", "metrics")
GEN = os.path.join(ROOT, "report", "generated")

SEED = 42
SEEDS = [42, 43, 44, 45, 46]
N_SAMPLE = 20000
CONTAM = 0.05
CONTAM_GRID = [0.01, 0.05, 0.10, 0.20]
FAMILIES = ["DoS", "DDoS", "PortScan", "BruteForce", "Botnet", "WebAttack"]
D = len(FEATURES)
MIN_PTS = 2 * D  # Sander vd. (1998) / Schubert vd. (2017) sezgisi
EPS_MULT = [0.5, 0.75, 1.0, 1.5, 2.0]
MINPTS_GRID = [5, 10, D, 2 * D]


# ----------------------------------------------------------------------
# Orneklem kurma
# ----------------------------------------------------------------------
def build_sample(
    df, n, contam, seed, benign_days=None, attack_days=None, natural=False
):
    """n akislik orneklem: (1-contam) benign + contam saldiri.
    Saldiri payi aileler arasinda esit bolunur; bir ailede yeterli akis
    yoksa mevcudun tamami alinir ve eksik benign ile tamamlanir.
    natural=True: aileler veri setindeki dogal oranlariyla (rastgele
    cekilis) temsil edilir; contam yok sayilir."""
    rng = np.random.default_rng(seed)
    if natural:
        pool = df[df.Family.isin(FAMILIES + ["Benign"])]
        if benign_days:
            pool = pool[pool.Day.isin(benign_days)]
        idx = rng.choice(len(pool), min(n, len(pool)), replace=False)
        return pool.iloc[idx].reset_index(drop=True)
    ben = df[df.Family == "Benign"]
    att = df[df.Family.isin(FAMILIES)]
    if benign_days:
        ben = ben[ben.Day.isin(benign_days)]
    if attack_days:
        att = att[att.Day.isin(attack_days)]
    per_fam = int(round(n * contam / len(FAMILIES)))
    parts = []
    for fam in FAMILIES:
        g = att[att.Family == fam]
        k = min(per_fam, len(g))
        if k:
            parts.append(g.iloc[rng.choice(len(g), k, replace=False)])
    n_att = sum(len(p) for p in parts)
    nb = min(n - n_att, len(ben))
    parts.append(ben.iloc[rng.choice(len(ben), nb, replace=False)])
    out = pd.concat(parts, ignore_index=True)
    return out.iloc[rng.permutation(len(out))].reset_index(drop=True)


# ----------------------------------------------------------------------
# eps secimi (k-mesafe + dirsek)
# ----------------------------------------------------------------------
def kdist_curve(X, min_pts):
    """Denk. (8): k-mesafeler (k = MinPts - 1), artan sirali."""
    nn = NearestNeighbors(n_neighbors=min_pts).fit(X)
    d, _ = nn.kneighbors(X)  # d[:,0] = 0 (noktanin kendisi)
    return np.sort(d[:, min_pts - 1])  # kendisi haric (MinPts-1). komsu


Q_ANOMALY = 0.05  # eps kurali "q95": akislarin en fazla %5'i anomali varsayimi


def choose_eps(X, min_pts, rule="elbow"):
    """Akis verisinde k-mesafe birkac buyukluk mertebesine yayilir; birkac
    asiri uzak nokta dogrusal olcekte kirisi dikleştirip dirsegi saga
    (cok buyuk eps'e) iter. Bu nedenle dirsek log olcekte aranir ve eps
    o noktadaki gercek k-mesafe degeri olarak alinir.

    Denk. (8)-(9): dirsek kurali Denk. (9)'u, q95 kurali k-mesafelerin
    %95'lik dilimini (Denk. (8)) kullanir."""
    kd = kdist_curve(X, min_pts)
    if rule == "q95":
        # Etiketsiz alternatif: k-mesafenin (1 - Q_ANOMALY) yuzdeligi.
        # Denk. (8) geregi akislarin en az %95'i cekirdek olur; gurultu
        # orani en fazla ~%5 olur. Bu, tek tek akislarin etiketini degil,
        # yalnizca beklenen anomali oranini varsayar.
        idx = int(np.ceil((1 - Q_ANOMALY) * len(kd))) - 1
        return max(float(kd[idx]), 1e-6), kd, idx
    idx, _ = elbow_point(np.log(kd + 1e-9))
    return max(float(kd[idx]), 1e-6), kd, idx


MAX_PAIRS = 1.5e8  # ~1.2 GB komsuluk listesi ustu calistirilmaz


def expected_pairs(X, eps, n_probe=400, seed=SEED):
    """scikit-learn DBSCAN tum eps-komsuluklarini bellekte tutar:
    bellek ~ n * (ortalama komsu sayisi). Kucuk bir ornekle tahmin."""
    rng = np.random.default_rng(seed)
    q = X[rng.choice(len(X), min(n_probe, len(X)), replace=False)]
    cnt = (
        NearestNeighbors(radius=eps)
        .fit(X)
        .radius_neighbors(q, return_distance=False)
    )
    return len(X) * float(np.mean([len(c) for c in cnt]))


def run_dbscan(X, eps, min_pts):
    if expected_pairs(X, eps) > MAX_PAIRS:
        raise MemoryError(
            f"eps={eps:.3f}: komsuluk listesi bellek sinirini "
            "asiyor (neredeyse tum noktalar birbirinin "
            "komsusu); ayar atlandi."
        )
    t0 = time.perf_counter()
    m = DBSCAN(eps=eps, min_samples=min_pts, n_jobs=-1).fit(X)
    return m, time.perf_counter() - t0


# ----------------------------------------------------------------------
# 3A  Ana gozetimsiz deney
# ----------------------------------------------------------------------
def exp_main(
    df,
    seed=SEED,
    scaler="robust",
    log=True,
    n=None,
    contam=CONTAM,
    keep=False,
    rule="elbow",
    natural=False,
):
    s = build_sample(df, n or N_SAMPLE, contam, seed, natural=natural)
    X = FlowTransformer(scaler, log).fit_transform(s)  # etiket yok
    eps, kd, idx = choose_eps(X, MIN_PTS, rule)
    m, sec = run_dbscan(X, eps, MIN_PTS)
    lab = m.labels_
    y = s.IsAttack.to_numpy()
    sizes = np.bincount(lab[lab >= 0]) if (lab >= 0).any() else np.array([0])
    res = {
        "seed": seed,
        "rule": rule,
        "scaler": scaler,
        "log": log,
        "n": int(len(s)),
        "attack_rate": round(float(y.mean()), 4),
        "largest_cluster_pct": round(float(sizes.max() / len(s) * 100), 2),
        "n_attack": int(y.sum()),
        "eps": round(eps, 4),
        "min_pts": MIN_PTS,
        "runtime_s": round(sec, 2),
        "n_clusters": int(lab.max() + 1),
        "noise_pct": round(float((lab == -1).mean() * 100), 2),
        "binary": ev.binary_metrics(y, (lab == -1).astype(int)),
        "external": ev.external_indices(s.Family.to_numpy(), lab),
    }
    fam = ev.family_breakdown(s.Family.to_numpy(), lab)
    comp = ev.cluster_composition(s.Family.to_numpy(), lab)
    res["weighted_purity"] = ev.weighted_purity(comp)
    att_clusters = comp[(comp.majority != "Benign") & (comp.purity >= 0.9)]
    res["pure_attack_clusters"] = int(len(att_clusters))
    res["attack_in_pure_attack_clusters_pct"] = round(
        float(att_clusters["size"].sum() / max(y.sum(), 1) * 100), 2
    )
    if keep:
        return res, fam, comp, s, X, lab, kd, idx
    return res, fam, comp


# ----------------------------------------------------------------------
# 3B  Parametre duyarliligi
# ----------------------------------------------------------------------
def exp_sensitivity(s, X):
    y = s.IsAttack.to_numpy()
    rows = []
    for mp in MINPTS_GRID:
        eps0, _, _ = choose_eps(X, mp)
        for mult in EPS_MULT:
            try:
                m, _ = run_dbscan(X, eps0 * mult, mp)
            except MemoryError:
                rows.append(
                    {
                        "min_pts": mp,
                        "eps_mult": mult,
                        "eps": round(eps0 * mult, 4),
                        "skipped": "bellek",
                    }
                )
                continue
            lab = m.labels_
            b = ev.binary_metrics(y, (lab == -1).astype(int))
            rows.append(
                {
                    "min_pts": mp,
                    "eps_mult": mult,
                    "eps": round(eps0 * mult, 4),
                    "n_clusters": int(lab.max() + 1),
                    "noise_pct": round(float((lab == -1).mean() * 100), 2),
                    **{k: b[k] for k in ("precision", "recall", "f1", "fpr")},
                }
            )
    return pd.DataFrame(rows)


# ----------------------------------------------------------------------
# 3C  Kontaminasyon taramasi
# ----------------------------------------------------------------------
def exp_contamination(df, seeds):
    rows, fam_rows = [], []
    for c in CONTAM_GRID:
        for sd in seeds:
            r, fam, _ = exp_main(df, seed=sd, contam=c, rule="q95")
            rows.append(
                {
                    "contam": c,
                    "seed": sd,
                    **r["binary"],
                    "noise_pct": r["noise_pct"],
                    "n_clusters": r["n_clusters"],
                    "attack_in_pure_attack_clusters_pct": r[
                        "attack_in_pure_attack_clusters_pct"
                    ],
                }
            )
            for _, f in fam.iterrows():
                fam_rows.append({"contam": c, "seed": sd, **f.to_dict()})
    return pd.DataFrame(rows), pd.DataFrame(fam_rows)


# ----------------------------------------------------------------------
# 3E  Yenilik modu (Pazartesi = normal profil)
# ----------------------------------------------------------------------
def exp_novelty(df, seed=SEED, natural=False):
    """Normal profil yalnizca Pazartesi benign trafiginden kurulur.
    Karsilastirilan skorlar (hepsi ayni egitim/test ayrimi ve olcekleme):
      dbscan : en yakin DBSCAN cekirdek noktasina uzaklik (asil yontem)
      knn1   : egitim orneklemindeki en yakin noktaya uzaklik (DBSCAN'siz
               ablasyon: cekirdek secimi bir sey katiyor mu?)
      kdist  : egitimdeki (MinPts-1). komsuya uzaklik (k-NN skoru)
      lof    : Local Outlier Factor, novelty modu [Breunig vd. 2000]
      iforest: Isolation Forest (agac tabanli, yogunluk tabanli olmayan)

    dbscan skoru Denk. (10) ile hesaplanir: s(x) = min_c d(x, c).
    """
    rng = np.random.default_rng(seed)
    mon = df[(df.Day == "Mon") & (df.Family == "Benign")]
    train = mon.iloc[
        rng.choice(len(mon), min(N_SAMPLE, len(mon)), replace=False)
    ]
    test = build_sample(
        df,
        N_SAMPLE,
        CONTAM,
        seed,
        benign_days=["Tue", "Wed", "Thu", "Fri"],
        attack_days=["Tue", "Wed", "Thu", "Fri"],
        natural=natural,
    )
    if natural:
        test = test[test.Day != "Mon"].reset_index(drop=True)
    tf = FlowTransformer("robust").fit(train)  # yalnizca egitim
    Xtr, Xte = tf.transform(train), tf.transform(test)
    eps, _, _ = choose_eps(Xtr, MIN_PTS)
    m, _ = run_dbscan(Xtr, eps, MIN_PTS)
    core = Xtr[m.core_sample_indices_]
    # Skor <= eps ise test noktasi bir cekirdegin eps-komsulugunda ->
    # DBSCAN tanimiyla bir kumeye (sinir nokta olarak) katilirdi.
    score = NearestNeighbors(n_neighbors=1).fit(core).kneighbors(Xte)[0][:, 0]
    nn = NearestNeighbors(n_neighbors=MIN_PTS - 1).fit(Xtr)
    dk, _ = nn.kneighbors(Xte)
    lof = LocalOutlierFactor(n_neighbors=MIN_PTS, novelty=True).fit(Xtr)
    ifo = IsolationForest(n_estimators=200, random_state=seed).fit(Xtr)
    scores = {
        "dbscan": score,
        "knn1": dk[:, 0],
        "kdist": dk[:, -1],
        "lof": -lof.score_samples(Xte),
        "iforest": -ifo.score_samples(Xte),
    }
    y = test.IsAttack.to_numpy()
    pred = (score > eps).astype(int)
    fam_det = (
        pd.DataFrame({"family": test.Family, "pred": pred})
        .groupby("family")
        .pred.mean()
        .mul(100)
        .round(2)
        .to_dict()
    )
    res = {
        "seed": seed,
        "natural": natural,
        "eps": round(eps, 4),
        "n_train": int(len(train)),
        "n_core": int(len(core)),
        "n_test": int(len(test)),
        "n_attack": int(y.sum()),
        "attack_rate": round(float(y.mean()), 4),
        "train_noise_pct": round(float((m.labels_ == -1).mean() * 100), 2),
        "train_clusters": int(m.labels_.max() + 1),
        "dbscan_threshold": ev.binary_metrics(y, pred),
        "detection_rate_by_family_pct": fam_det,
    }
    for k, v in scores.items():
        res[f"{k}_score"] = ev.score_metrics(y, v)
    curves = {k: ev.roc_points(y, v) for k, v in scores.items()}
    return res, curves, y, scores


def paired_bootstrap(ys, sa, sb, n_boot=1000, seed=SEED):
    """Tohumlar boyunca birlestirilmis test kumelerinde ROC-AUC farki
    (sa - sb) icin %95 guven araligi. Yeniden ornekleme her tohumun
    kendi test kumesi icinde yapilir (tabakali)."""
    from sklearn.metrics import roc_auc_score

    rng = np.random.default_rng(seed)
    diffs = []
    for _ in range(n_boot):
        d = []
        for y, a, b in zip(ys, sa, sb):
            i = rng.integers(0, len(y), len(y))
            d.append(roc_auc_score(y[i], a[i]) - roc_auc_score(y[i], b[i]))
        diffs.append(np.mean(d))
    obs = np.mean(
        [
            roc_auc_score(y, a) - roc_auc_score(y, b)
            for y, a, b in zip(ys, sa, sb)
        ]
    )
    lo, hi = np.percentile(diffs, [2.5, 97.5])
    return {
        "diff": round(float(obs), 4),
        "ci_low": round(float(lo), 4),
        "ci_high": round(float(hi), 4),
    }


def exp_realism(variants, seeds):
    """Iki gercekcilik kontrolu: (i) veri setinin dogal saldiri orani,
    (ii) birebir kopyalar silinmeden. Her biri esit paylı %5 kurguyla
    karsilastirilir."""
    rows = []
    for vname, d in variants.items():
        for comp, nat in [("esit %5", False), ("dogal oran", True)]:
            for rule in ("elbow", "q95"):
                for sd in seeds:
                    try:
                        r = exp_main(d, seed=sd, rule=rule, natural=nat)[0]
                    except MemoryError:
                        rows.append(
                            {
                                "data": vname,
                                "comp": comp,
                                "rule": rule,
                                "seed": sd,
                                "skipped": "bellek",
                            }
                        )
                        continue
                    rows.append(
                        {
                            "data": vname,
                            "comp": comp,
                            "rule": rule,
                            "seed": sd,
                            "attack_rate": r["attack_rate"],
                            "eps": r["eps"],
                            "n_clusters": r["n_clusters"],
                            "noise_pct": r["noise_pct"],
                            "largest_cluster_pct": r["largest_cluster_pct"],
                            **{
                                k: r["binary"][k]
                                for k in ("precision", "recall", "f1", "fpr")
                            },
                        }
                    )
    return pd.DataFrame(rows)


# ----------------------------------------------------------------------
# Sifirdan uygulama gercek veride de ayni mi?
# ----------------------------------------------------------------------
def exp_scratch_agreement(X, eps, n=3000, seed=SEED):
    rng = np.random.default_rng(seed)
    idx = rng.choice(len(X), min(n, len(X)), replace=False)
    Xs = X[idx]
    a = DBSCANScratch(eps=eps, min_pts=MIN_PTS).fit(Xs)
    b = DBSCAN(eps=eps, min_samples=MIN_PTS).fit(Xs)
    cb = np.zeros(len(Xs), bool)
    cb[b.core_sample_indices_] = True
    return {
        "n": int(len(Xs)),
        "core_equal": bool(np.array_equal(a.core_mask_, cb)),
        "noise_equal": bool(np.array_equal(a.labels_ == -1, b.labels_ == -1)),
    }


# ----------------------------------------------------------------------
# Sekiller
# ----------------------------------------------------------------------
def fig_kdist(kd, idx, eps, eps_q):
    fig, ax = ps.plt.subplots(figsize=(ps.COL_W, 1.5))
    ax.plot(kd, color=ps.SERIES[0])
    ax.scatter([idx], [eps], s=20, color=ps.NOISE_C, zorder=3)
    ax.axhline(eps, color=ps.NOISE_C, lw=0.6, ls="--")
    ax.axhline(eps_q, color=ps.SERIES[1], lw=0.8, ls=":")
    ax.set_yscale("log")
    ax.set_xlabel("Sıralı akışlar")
    ax.set_ylabel(f"{MIN_PTS - 1}-mesafe (log)")
    ax.text(
        0.97,
        0.06,
        f"dirsek ε={eps:.2f} (kesikli)\nq95 ε={eps_q:.2f} (noktalı)",
        transform=ax.transAxes,
        fontsize=6.5,
        va="bottom",
        ha="right",
    )
    ax.xaxis.set_major_formatter(
        ps.plt.FuncFormatter(lambda v, _: f"{v / 1000:.0f}k" if v else "0")
    )
    ps.save(fig, "fig_cic_kdistance", FIG)


def fig_family(fam):
    fam = fam[fam.family != "Other"].sort_values("noise_pct")
    fig, ax = ps.plt.subplots(figsize=(ps.COL_W, 1.45))
    yy = np.arange(len(fam))
    ax.barh(
        yy,
        fam.clustered_pct,
        color=ps.SERIES[0],
        height=0.6,
        label="Bir kümede",
        edgecolor="white",
        linewidth=1,
    )
    ax.barh(
        yy,
        fam.noise_pct,
        left=fam.clustered_pct,
        color=ps.NOISE_C,
        height=0.6,
        label="Gürültü",
        edgecolor="white",
        linewidth=1,
    )
    ax.set_yticks(yy, [f"{f} (n={n})" for f, n in zip(fam.family, fam.n)])
    ax.set_xlim(0, 100)
    ax.set_xlabel("Akışların yüzdesi")
    ax.grid(axis="y", visible=False)
    ax.legend(
        loc="upper center", bbox_to_anchor=(0.5, 1.2), ncol=2, frameon=False
    )
    ps.save(fig, "fig_cic_family", FIG)


def fig_contamination(fam_df):
    g = (
        fam_df[fam_df.family != "Benign"]
        .groupby(["contam", "family"])
        .noise_pct.mean()
        .reset_index()
    )
    fig, ax = ps.plt.subplots(figsize=(ps.COL_W, 1.5))
    for i, f in enumerate(FAMILIES):
        d = g[g.family == f]
        if len(d):
            ax.plot(
                d.contam * 100,
                d.noise_pct,
                marker="o",
                ms=3,
                color=ps.SERIES[i],
                label=f,
            )
    ax.set_xlabel("Örneklemdeki saldırı oranı (%)")
    ax.set_ylabel("Gürültüye düşen (%)\n= tespit oranı")
    ax.set_xticks([c * 100 for c in CONTAM_GRID])
    ax.set_ylim(-3, 103)
    ax.legend(
        ncol=3,
        frameon=False,
        fontsize=6,
        loc="upper center",
        bbox_to_anchor=(0.5, 1.32),
    )
    ps.save(fig, "fig_cic_contamination", FIG)


NOV_METHODS = [
    ("dbscan", "DBSCAN-çekirdek"),
    ("knn1", "1-NN uzaklığı"),
    ("kdist", f"{MIN_PTS - 1}-NN uzaklığı"),
    ("lof", "LOF"),
    ("iforest", "Isolation Forest"),
]


def fig_roc(curves, res):
    fig, ax = ps.plt.subplots(figsize=(ps.COL_W * 0.62, 1.7))
    for i, (k, name) in enumerate(NOV_METHODS):
        fpr, tpr = curves[k]
        ax.plot(
            fpr,
            tpr,
            color=ps.SERIES[i],
            lw=1.4 if k == "dbscan" else 0.9,
            label=name,
        )
    ax.plot([0, 1], [0, 1], color="#aaaaaa", lw=0.6, ls=":")
    b = res["dbscan_threshold"]
    ax.scatter(
        [b["fpr"]],
        [b["recall"]],
        color=ps.NOISE_C,
        s=16,
        zorder=3,
        label="eşik = ε",
    )
    ax.set_xlabel("FPR")
    ax.set_ylabel("TPR")
    ax.legend(frameon=False, fontsize=5.5, loc="lower right")
    ps.save(fig, "fig_cic_roc", FIG)


def fig_pca(s, X, lab):
    Z = PCA(2, random_state=SEED).fit_transform(X)
    fig, axes = ps.plt.subplots(
        1, 2, figsize=(ps.FULL_W * 0.75, 2.0), sharex=True, sharey=True
    )
    ps.scatter_clusters(axes[0], Z, lab, s=2)
    axes[0].set_title("DBSCAN çıktısı (gri × = gürültü)")
    fams = ["Benign"] + FAMILIES
    for i, f in enumerate(fams):
        mk = (s.Family == f).to_numpy()
        col = "#c8c8c8" if f == "Benign" else ps.SERIES[(i - 1) % 8]
        axes[1].scatter(
            Z[mk, 0],
            Z[mk, 1],
            s=2 if f == "Benign" else 4,
            c=col,
            linewidths=0,
            label=f,
        )
    axes[1].set_title("Gerçek etiketler (yalnızca değerlendirme)")
    axes[1].legend(
        markerscale=3,
        fontsize=6,
        frameon=False,
        loc="center left",
        bbox_to_anchor=(1, 0.5),
    )
    for ax in axes:
        ax.set_xlabel("PC1")
    axes[0].set_ylabel("PC2")
    ps.save(fig, "fig_cic_pca", FIG)


def fig_confusion(b):
    cm = np.array([[b["tn"], b["fp"]], [b["fn"], b["tp"]]])
    fig, ax = ps.plt.subplots(figsize=(1.6, 1.4))
    ax.imshow(cm, cmap="Blues")
    for i in range(2):
        for j in range(2):
            ax.text(
                j,
                i,
                f"{cm[i, j]}",
                ha="center",
                va="center",
                color="white" if cm[i, j] > cm.max() / 2 else "black",
                fontsize=7,
            )
    ax.set_xticks([0, 1], ["Küme", "Gürültü"])
    ax.set_yticks([0, 1], ["Benign", "Saldırı"])
    ax.set_xlabel("DBSCAN")
    ax.set_ylabel("Gerçek")
    ax.grid(False)
    ps.save(fig, "fig_cic_confusion", FIG)


# ----------------------------------------------------------------------
# LaTeX ciktilari
# ----------------------------------------------------------------------
def _trdec_token(m):
    whole, frac = m.group(1), m.group(2)
    # binlik ayraçlı tam sayılar (20.000, 1.955 adet) olduğu gibi kalır:
    # üç haneli kesir ancak tam kısım 0 iken ondalık sayılır (0.780)
    if len(frac) == 3 and whole != "0":
        return m.group(0)
    return f"{whole},{frac}"


def trdec(text):
    """Tek noktalı ondalık sayıları Türkçe virgüle çevirir.

    Binlik ayraçlar korunur.
    """
    return re.sub(r"(?<![\d.,])(\d+)\.(\d+)(?![\d.])", _trdec_token, str(text))


def tex_table(path, header, rows, align):
    lines = [
        rf"\begin{{tabular}}{{{align}}}",
        r"\toprule",
        " & ".join(header) + r" \\",
        r"\midrule",
    ]
    lines += [" & ".join(trdec(c) for c in r) + r" \\" for r in rows]
    lines += [r"\bottomrule", r"\end{tabular}"]
    with open(path, "w") as f:
        f.write("\n".join(lines))


def pm(d, c, f=3, scale=1.0):
    v = d[c].astype(float) * scale
    return f"{v.mean():.{f}f}$\\pm${v.std():.{f}f}"


def write_tex(
    clean_rep,
    el,
    q,
    fam_all,
    seeds_e,
    seeds_q,
    nov_df,
    boot,
    agree,
    abl_df,
    sens,
    real,
    ex_rep,
):
    """Butun sayilar tohum ortalamasi (+- standart sapma) olarak yazilir;
    tek tohum degerleri yalnizca 'ornek' olarak adlandirilan sekillerde."""
    os.makedirs(GEN, exist_ok=True)

    def dot(v):
        return f"{v:,}".replace(",", ".")

    fg = fam_all[fam_all.family.isin(["Benign"] + FAMILIES)]
    fams = (
        fg.groupby("family")
        .agg(
            n=("n", "mean"),
            m=("noise_pct", "mean"),
            sd=("noise_pct", "std"),
            k=("n_clusters_spanned", "mean"),
        )
        .reindex(["Benign"] + FAMILIES)
    )
    tex_table(
        os.path.join(GEN, "tab_cic_family.tex"),
        ["Aile", "$n$", "Gürültü (\\%)", "Kümede (\\%)", "Ort. küme sayısı"],
        [
            [
                f,
                int(r.n),
                f"{r.m:.1f}$\\pm${r.sd:.1f}",
                f"{100 - r.m:.1f}",
                f"{r.k:.1f}",
            ]
            for f, r in fams.iterrows()
        ],
        "lrrrr",
    )
    tex_table(
        os.path.join(GEN, "tab_cic_main.tex"),
        ["Kural", "$\\varepsilon$", "Kesinlik", "Duyarlılık", "F1", "FPR"],
        [
            [
                "Dirsek",
                pm(el, "eps", 2),
                pm(seeds_e, "precision"),
                pm(seeds_e, "recall"),
                pm(seeds_e, "f1"),
                pm(seeds_e, "fpr"),
            ],
            [
                "q95",
                pm(q, "eps", 2),
                pm(seeds_q, "precision"),
                pm(seeds_q, "recall"),
                pm(seeds_q, "f1"),
                pm(seeds_q, "fpr"),
            ],
        ],
        "lrrrrr",
    )
    tex_table(
        os.path.join(GEN, "tab_cic_novelty.tex"),
        ["Skor (Pazartesi profili)", "ROC-AUC", "PR-AUC"],
        [
            [name, pm(nov_df, f"{k}_roc"), pm(nov_df, f"{k}_pr")]
            for k, name in NOV_METHODS
        ],
        "lrr",
    )
    rr = real.dropna(subset=["f1"])
    g = rr.groupby(["data", "comp", "rule"])
    rows = []
    for dname in ["kopyasız", "kopyalar korunmuş"]:
        for comp in ["esit %5", "dogal oran"]:
            try:
                qd = g.get_group((dname, comp, "q95"))
                ed = g.get_group((dname, comp, "elbow"))
            except KeyError:
                continue
            rows.append(
                [
                    {"kopyasız": "silindi"}.get(dname, "korundu"),
                    "eşit" if comp == "esit %5" else "doğal",
                    f"{qd.attack_rate.mean() * 100:.1f}",
                    pm(qd, "recall"),
                    pm(qd, "f1"),
                    pm(ed, "f1"),
                    f"{ed.largest_cluster_pct.mean():.0f}",
                ]
            )
    tex_table(
        os.path.join(GEN, "tab_cic_realism.tex"),
        [
            "Kopyalar",
            "Oran",
            "Saldırı \\%",
            "q95 duyarlılık",
            "q95 F1",
            "Dirsek F1",
            "Tek küme \\%",
        ],
        rows,
        "llrrrrr",
    )
    ab = abl_df.groupby("name", sort=False)
    arows = []
    for name, d in ab:
        d2 = d.dropna(subset=["f1"]) if "f1" in d else d
        if len(d2) == 0:
            arows.append([name, "\\multicolumn{3}{c}{bellek sınırı: atlandı}"])
        else:
            arows.append(
                [
                    name,
                    pm(d2, "eps", 2),
                    pm(d2, "noise_pct", 1, 1),
                    pm(d2, "f1"),
                ]
            )
    tex_table(
        os.path.join(GEN, "tab_cic_ablation.tex"),
        ["Ön işleme (q95)", "$\\varepsilon$", "Gürültü (\\%)", "F1"],
        arows,
        "lrrr",
    )
    sv = sens.dropna(subset=["f1"]) if "f1" in sens else sens
    best = sv.loc[sv.f1.idxmax()]

    def mean(d, c, f=3):
        return f"{d[c].astype(float).mean():.{f}f}"

    def sdv(d, c, f=3):
        return f"{d[c].astype(float).std():.{f}f}"

    def nm(c, f=3):
        return f"{nov_df[c].mean():.{f}f}"

    def ns(c, f=3):
        return f"{nov_df[c].std():.{f}f}"

    nat_q = rr[
        (rr.data == "kopyasız")
        & (rr.comp == "dogal oran")
        & (rr.rule == "q95")
    ]
    dup_q = rr[
        (rr.data == "kopyalar korunmuş")
        & (rr.comp == "esit %5")
        & (rr.rule == "q95")
    ]
    macros = {
        "CicRowsRaw": dot(clean_rep["rows_raw"]),
        "CicRowsClean": dot(clean_rep["rows_clean"]),
        "CicInf": dot(clean_rep["rows_with_nan_or_inf"]),
        "CicDup": dot(clean_rep["exact_duplicates_removed"]),
        "CicNeg": dot(clean_rep["rows_with_negative_values_removed"]),
        "CicPortScanClean": dot(clean_rep["family_counts"].get("PortScan", 0)),
        "CicInfiltration": dot(
            clean_rep["family_counts"].get("Infiltration", 0)
        ),
        "CicAttackRateClean": f"{
            (
                1
                - clean_rep['family_counts']['Benign']
                / clean_rep['rows_clean']
            )
            * 100:.1f}",
        "CicMinPts": str(MIN_PTS),
        "CicD": str(D),
        "CicN": dot(N_SAMPLE),
        "CicSeeds": str(len(seeds_q)),
        "CicEps": mean(el, "eps", 2),
        "CicEpsSd": sdv(el, "eps", 2),
        "CicLargest": mean(el, "largest_cluster_pct", 1),
        "CicR": mean(seeds_e, "recall"),
        "CicF": mean(seeds_e, "f1"),
        "CicEpsQ": mean(q, "eps", 2),
        "CicEpsQSd": sdv(q, "eps", 2),
        "CicClustersQ": mean(q, "n_clusters", 1),
        "CicNoisePctQ": mean(q, "noise_pct", 1),
        "CicLargestQ": mean(q, "largest_cluster_pct", 1),
        "CicPQ": mean(seeds_q, "precision"),
        "CicRQ": mean(seeds_q, "recall"),
        "CicRQSd": sdv(seeds_q, "recall"),
        "CicFQ": mean(seeds_q, "f1"),
        "CicFQSd": sdv(seeds_q, "f1"),
        "CicFPRQ": mean(seeds_q, "fpr"),
        "CicRQpct": f"{seeds_q.recall.mean() * 100:.1f}",
        "SensBestF": f"{best['f1']:.3f}",
        "SensBestR": f"{best['recall']:.3f}",
        "SensBestFPR": f"{best['fpr']:.3f}",
        "SensBestMinPts": str(int(best["min_pts"])),
        "SensBestMult": f"{best['eps_mult']:.2f}",
        "NovSeeds": str(len(nov_df)),
        "NovEps": nm("eps", 2),
        "NovCore": nm("core_pct", 1),
        "NovAuc": nm("dbscan_roc"),
        "NovAucSd": ns("dbscan_roc"),
        "NovPrAuc": nm("dbscan_pr"),
        "NovLofAuc": nm("lof_roc"),
        "NovLofPrAuc": nm("lof_pr"),
        "NovKnnAuc": nm("knn1_roc"),
        "NovKnnPrAuc": nm("knn1_pr"),
        "NovKdAuc": nm("kdist_roc"),
        "NovIfAuc": nm("iforest_roc"),
        "NovR": nm("thr_recall"),
        "NovP": nm("thr_precision"),
        "NovFPR": nm("thr_fpr"),
        "NovFPRpct": f"{nov_df.thr_fpr.mean() * 100:.1f}",
        "NovNatPrAuc": f"{ex_rep['nat_pr']:.3f}",
        "NovNatRate": f"{ex_rep['nat_rate'] * 100:.1f}",
        "ScratchAgree": "aynı"
        if agree["core_equal"] and agree["noise_equal"]
        else "farklı",
        "ScratchN": dot(agree["n"]),
        "NatRate": f"{nat_q.attack_rate.mean() * 100:.1f}",
        "NatRQ": mean(nat_q, "recall"),
        "NatFQ": mean(nat_q, "f1"),
        "DupRQ": mean(dup_q, "recall"),
        "DupFQ": mean(dup_q, "f1"),
    }
    af = abl_df.dropna(subset=["f1"]).groupby("name").f1.mean()
    for name, tag in [
        ("log + RobustScaler", "Rob"),
        ("log + StandardScaler", "Std"),
        ("StandardScaler (log yok)", "StdNoLog"),
    ]:
        if name in af:
            macros[f"Abl{tag}F"] = f"{af[name]:.3f}"
    for k, v in boot.items():
        tag = {"lof": "Lof", "knn1": "Knn", "kdist": "Kd", "iforest": "If"}[k]
        macros[f"Boot{tag}"] = f"{v['diff']:+.3f}"
        macros[f"Boot{tag}Lo"] = f"{v['ci_low']:+.3f}"
        macros[f"Boot{tag}Hi"] = f"{v['ci_high']:+.3f}"
    for fam_name in ["Benign"] + FAMILIES:
        c = f"det_{fam_name}"
        if c in nov_df:
            macros[f"NovDet{fam_name}"] = nm(c, 1)
            macros[f"NovDet{fam_name}Sd"] = ns(c, 1)
    for f, r in fams.iterrows():
        macros[f"QNoise{f}"] = f"{r.m:.1f}"
        macros[f"QNoise{f}Sd"] = f"{r.sd:.1f}"
    with open(os.path.join(GEN, "cic_macros.tex"), "w") as fh:
        fh.write("\\def\\CicAvailable{1}\n")
        for k, v in macros.items():
            fh.write(f"\\newcommand{{\\{k}}}{{{trdec(v)}}}\n")


def append_contam_macros(met=None, gen=None):
    """Kontaminasyon taramasinin rapordaki sayilari (CSV'lerden)."""
    met, gen = met or MET, gen or GEN
    cf = pd.read_csv(os.path.join(met, "cic_contamination_family.csv"))
    cc = pd.read_csv(os.path.join(met, "cic_contamination.csv"))
    g = cf.groupby(["contam", "family"]).noise_pct.mean()
    gs = cf.groupby(["contam", "family"]).noise_pct.agg(["min", "max"])
    pure = cc.groupby("contam").attack_in_pure_attack_clusters_pct.mean()
    m = {}
    for c, tag in [(0.01, "One"), (0.05, "Five"), (0.20, "Twenty")]:
        for fam in FAMILIES:
            if (c, fam) in g.index:
                m[f"Cont{fam}{tag}"] = f"{g[(c, fam)]:.1f}"
                m[f"Cont{fam}{tag}Min"] = f"{gs.loc[(c, fam), 'min']:.1f}"
                m[f"Cont{fam}{tag}Max"] = f"{gs.loc[(c, fam), 'max']:.1f}"
        m[f"ContPure{tag}"] = f"{pure[c]:.1f}"
    with open(os.path.join(gen, "cic_macros.tex"), "a") as fh:
        for k, v in m.items():
            fh.write(f"\\newcommand{{\\{k}}}{{{trdec(v)}}}\n")


# ----------------------------------------------------------------------
def rebuild_tex():
    """Deneyleri yeniden calistirmadan, kaydedilmis CSV/JSON ciktilarindan
    LaTeX tablolarini ve makrolarini yeniden uretir."""

    def rd(f):
        return pd.read_csv(os.path.join(MET, f))

    with open(os.path.join(MET, "cic_summary.json")) as f:
        sm = json.load(f)
    el, q = rd("cic_main_elbow_seeds.csv"), rd("cic_main_q95_seeds.csv")
    write_tex(
        sm["cleaning"],
        el,
        q,
        rd("cic_family.csv"),
        el,
        q,
        rd("cic_novelty_seeds.csv"),
        sm["novelty_bootstrap_dbscan_minus"],
        sm["scratch_agreement"],
        rd("cic_ablation.csv"),
        rd("cic_sensitivity.csv"),
        rd("cic_realism.csv"),
        {
            "nat_pr": sm["novelty_natural"]["dbscan_score"]["pr_auc"],
            "nat_rate": sm["novelty_natural"]["attack_rate"],
        },
    )
    append_contam_macros()


# ----------------------------------------------------------------------
def main(quick=False, raw_dir=RAW, outdir=None):
    global N_SAMPLE, FIG, MET, GEN
    if quick:
        N_SAMPLE = 4000
    if outdir:  # test amacli: gercek sonuc klasorlerine dokunma
        FIG, MET, GEN = (
            os.path.join(outdir, x)
            for x in ("figures", "metrics", "generated")
        )
    ps.apply_style()
    os.makedirs(MET, exist_ok=True)
    seeds = SEEDS[:2] if quick else SEEDS

    print("[1/8] Yukleme ve temizlik...")
    df_dup, rep_dup = clean(load_raw(raw_dir), dedup=False)
    # Kopya silme ile negatif deger filtresi satir degerlerine bagli
    # oldugundan sirasi sonucu degistirmez; kopyasiz veri buradan turetilir.
    df = df_dup.drop_duplicates(subset=FEATURES + ["Label"]).reset_index(
        drop=True
    )
    rep = dict(rep_dup)
    rep["exact_duplicates_removed"] = int(len(df_dup) - len(df))
    rep["rows_clean"] = int(len(df))
    rep["family_counts"] = df["Family"].value_counts().to_dict()
    rep["label_counts"] = df["Label"].value_counts().to_dict()
    print("[1b/8] Gercekcilik: dogal oran ve kopyalar (3F)...")
    real = exp_realism({"kopyasız": df, "kopyalar korunmuş": df_dup}, seeds)
    real.to_csv(os.path.join(MET, "cic_realism.csv"), index=False)
    del df_dup
    import gc

    gc.collect()
    outlier_summary(df).to_csv(
        os.path.join(MET, "cic_outliers.csv"), index=False
    )

    print("[2/8] Ana deney (3A): dirsek ve q95, tum tohumlar...")
    main_r, fam_e, comp_e, s, X, lab_e, kd, idx = exp_main(df, keep=True)
    q_r, fam, comp, _, _, lab, _, _ = exp_main(df, keep=True, rule="q95")
    comp.to_csv(os.path.join(MET, "cic_clusters.csv"), index=False)
    fig_kdist(kd, idx, main_r["eps"], q_r["eps"])
    fig_pca(s, X, lab)
    runs_e, runs_q, fam_rows = [], [], []
    for sd in seeds:
        re_ = exp_main(df, seed=sd)[0]
        rq, fq, _ = exp_main(df, seed=sd, rule="q95")
        runs_e.append(re_)
        runs_q.append(rq)
        fam_rows += [{"seed": sd, **r} for r in fq.to_dict("records")]

    def flat(rs):
        return pd.DataFrame(
            [
                {
                    **{
                        k: r[k]
                        for k in (
                            "seed",
                            "eps",
                            "n_clusters",
                            "noise_pct",
                            "largest_cluster_pct",
                        )
                    },
                    **r["binary"],
                }
                for r in rs
            ]
        )

    el_df, q_df = flat(runs_e), flat(runs_q)
    fam_all = pd.DataFrame(fam_rows)
    el_df.to_csv(os.path.join(MET, "cic_main_elbow_seeds.csv"), index=False)
    q_df.to_csv(os.path.join(MET, "cic_main_q95_seeds.csv"), index=False)
    fam_all.to_csv(os.path.join(MET, "cic_family.csv"), index=False)
    fig_family(
        fam_all.groupby("family", as_index=False).agg(
            n=("n", "mean"),
            noise_pct=("noise_pct", "mean"),
            clustered_pct=("clustered_pct", "mean"),
        )
    )

    print("[3/8] Duyarlilik (3B, ornek tohum)...")
    sens = exp_sensitivity(s, X)
    sens.to_csv(os.path.join(MET, "cic_sensitivity.csv"), index=False)

    print("[4/8] Kontaminasyon taramasi (3C)...")
    cont, cont_fam = exp_contamination(df, seeds)
    cont.to_csv(os.path.join(MET, "cic_contamination.csv"), index=False)
    cont_fam.to_csv(
        os.path.join(MET, "cic_contamination_family.csv"), index=False
    )
    fig_contamination(cont_fam)

    print("[5/8] Olcekleme ablasyonu (3D)...")
    abl = []
    for name, sc, lg in [
        ("log + RobustScaler", "robust", True),
        ("log + StandardScaler", "standard", True),
        ("RobustScaler (log yok)", "robust", False),
        ("StandardScaler (log yok)", "standard", False),
    ]:
        for sd in seeds:
            try:
                r = exp_main(df, seed=sd, scaler=sc, log=lg, rule="q95")[0]
                abl.append(
                    {
                        "name": name,
                        "seed": sd,
                        "eps": r["eps"],
                        "noise_pct": r["noise_pct"],
                        **r["binary"],
                    }
                )
            except MemoryError:
                abl.append({"name": name, "seed": sd, "skipped": "bellek"})
    abl_df = pd.DataFrame(abl)
    abl_df.to_csv(os.path.join(MET, "cic_ablation.csv"), index=False)

    print("[7/8] Yenilik modu (3E), tum tohumlar + temel yontemler...")
    nov_rows, ys, sc_all = [], [], []
    for sd in seeds:
        r, curves, y, scs = exp_novelty(df, seed=sd)
        if sd == SEED:
            nov_ex, curves_ex = r, curves
        row = {
            "seed": sd,
            "eps": r["eps"],
            "core_pct": r["n_core"] / r["n_train"] * 100,
            "thr_recall": r["dbscan_threshold"]["recall"],
            "thr_precision": r["dbscan_threshold"]["precision"],
            "thr_fpr": r["dbscan_threshold"]["fpr"],
        }
        for k, _ in NOV_METHODS:
            row[f"{k}_roc"] = r[f"{k}_score"]["roc_auc"]
            row[f"{k}_pr"] = r[f"{k}_score"]["pr_auc"]
        for f_, v in r["detection_rate_by_family_pct"].items():
            row[f"det_{f_}"] = v
        nov_rows.append(row)
        ys.append(y)
        sc_all.append(scs)
    nov_df = pd.DataFrame(nov_rows)
    nov_df.to_csv(os.path.join(MET, "cic_novelty_seeds.csv"), index=False)
    boot = {
        k: paired_bootstrap(
            ys,
            [s_["dbscan"] for s_ in sc_all],
            [s_[k] for s_ in sc_all],
            n_boot=200 if quick else 1000,
        )
        for k in ("lof", "knn1", "kdist", "iforest")
    }
    fig_roc(curves_ex, nov_ex)
    nat, _, _, _ = exp_novelty(df, seed=SEED, natural=True)
    ex_rep = {
        "nat_pr": nat["dbscan_score"]["pr_auc"],
        "nat_roc": nat["dbscan_score"]["roc_auc"],
        "nat_rate": nat["attack_rate"],
    }

    print("[8/8] Sifirdan uygulama uyumu...")
    agree = exp_scratch_agreement(X, main_r["eps"], n=1500 if quick else 3000)

    summary = {
        "quick": quick,
        "n_sample": N_SAMPLE,
        "seeds": seeds,
        "features": FEATURES,
        "cleaning": rep,
        "cleaning_no_dedup": rep_dup,
        "example_seed": SEED,
        "example_elbow": main_r,
        "example_q95": q_r,
        "elbow_seeds_mean": el_df.mean().round(4).to_dict(),
        "elbow_seeds_std": el_df.std().round(4).to_dict(),
        "q95_seeds_mean": q_df.mean().round(4).to_dict(),
        "q95_seeds_std": q_df.std().round(4).to_dict(),
        "novelty_seeds_mean": nov_df.mean().round(4).to_dict(),
        "novelty_seeds_std": nov_df.std().round(4).to_dict(),
        "novelty_bootstrap_dbscan_minus": boot,
        "novelty_example": nov_ex,
        "novelty_natural": nat,
        "scratch_agreement": agree,
    }
    with open(os.path.join(MET, "cic_summary.json"), "w") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False, default=str)
    write_tex(
        rep,
        el_df,
        q_df,
        fam_all,
        el_df,
        q_df,
        nov_df,
        boot,
        agree,
        abl_df,
        sens,
        real,
        ex_rep,
    )
    append_contam_macros()
    print(
        json.dumps(
            {
                k: summary[k]
                for k in (
                    "q95_seeds_mean",
                    "novelty_seeds_mean",
                    "novelty_bootstrap_dbscan_minus",
                )
            },
            indent=2,
            ensure_ascii=False,
            default=str,
        )
    )
    print(
        real.groupby(["data", "comp", "rule"])[
            ["attack_rate", "recall", "f1", "largest_cluster_pct"]
        ]
        .mean()
        .round(3)
    )


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--raw-dir", default=RAW)
    ap.add_argument("--outdir", default=None)
    ap.add_argument(
        "--tex-only",
        action="store_true",
        help="yalnizca kayitli sonuclardan LaTeX ciktilarini uret",
    )
    a = ap.parse_args()
    if a.tex_only:
        rebuild_tex()
        raise SystemExit
    main(quick=a.quick, raw_dir=a.raw_dir, outdir=a.outdir)
