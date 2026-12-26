"""
Degerlendirme metrikleri. Etiketler YALNIZCA burada kullanilir.

Ikili gorev: pozitif sinif = saldiri (IsAttack = 1).
    Precision = TP / (TP + FP)
    Recall    = TP / (TP + FN)           (Tespit orani, TPR)
    F1        = 2PR / (P + R)
    FPR       = FP / (FP + TN)           (Yanlis alarm orani)
"""

import pandas as pd
from sklearn.metrics import (
    adjusted_rand_score,
    average_precision_score,
    confusion_matrix,
    normalized_mutual_info_score,
    roc_auc_score,
    roc_curve,
)


def binary_metrics(y_true, y_pred):
    """Ikili tespit metrikleri (Precision/Recall/F1/FPR; Bolum IV-D)."""
    tn, fp, fn, tp = confusion_matrix(y_true, y_pred, labels=[0, 1]).ravel()
    p = tp / (tp + fp) if tp + fp else 0.0
    r = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * p * r / (p + r) if p + r else 0.0
    fpr = fp / (fp + tn) if fp + tn else 0.0
    return {
        "tp": int(tp),
        "fp": int(fp),
        "fn": int(fn),
        "tn": int(tn),
        "precision": round(p, 4),
        "recall": round(r, 4),
        "f1": round(f1, 4),
        "fpr": round(fpr, 4),
    }


def score_metrics(y_true, score):
    """Surekli anomali skoru icin ROC-AUC ve ortalama kesinlik (PR-AUC)."""
    return {
        "roc_auc": round(float(roc_auc_score(y_true, score)), 4),
        "pr_auc": round(float(average_precision_score(y_true, score)), 4),
    }


def roc_points(y_true, score):
    """ROC egrisi (FPR, TPR) noktalarini dondurur (Deney 3E)."""
    fpr, tpr, _ = roc_curve(y_true, score)
    return fpr, tpr


def family_breakdown(families, labels):
    """Saldiri ailelerinin gurultu/kume dagilimi (Deney 3A/3C)."""
    df = pd.DataFrame({"family": families, "cluster": labels})
    rows = []
    for fam, g in df.groupby("family"):
        in_cl = g[g.cluster >= 0]
        rows.append(
            {
                "family": fam,
                "n": len(g),
                "noise_pct": round(float((g.cluster == -1).mean() * 100), 2),
                "clustered_pct": round(
                    float((g.cluster >= 0).mean() * 100), 2
                ),
                "n_clusters_spanned": int(in_cl.cluster.nunique()),
            }
        )
    return pd.DataFrame(rows).sort_values("family").reset_index(drop=True)


def cluster_composition(families, labels):
    """Her kumenin baskin ailesi ve safligi (purity).
    Saf saldiri kumesi = DBSCAN'in saldiriyi 'gurultu' degil 'yogun
    davranis' olarak gordugu durum."""
    df = pd.DataFrame({"family": families, "cluster": labels})
    df = df[df.cluster >= 0]
    rows = []
    for c, g in df.groupby("cluster"):
        vc = g.family.value_counts()
        rows.append(
            {
                "cluster": int(c),
                "size": len(g),
                "majority": vc.index[0],
                "purity": round(float(vc.iloc[0] / len(g)), 4),
            }
        )
    return pd.DataFrame(rows).sort_values("size", ascending=False)


def external_indices(families, labels):
    """ARI ve NMI: gurultu tek bir grup sayilir."""
    return {
        "ari": round(float(adjusted_rand_score(families, labels)), 4),
        "nmi": round(float(normalized_mutual_info_score(families, labels)), 4),
    }


def weighted_purity(comp):
    """Kume buyuklugune gore agirlikli ortalama saflik (Deney 3A)."""
    if comp.empty:
        return 0.0
    return round(
        float((comp["purity"] * comp["size"]).sum() / comp["size"].sum()), 4
    )
