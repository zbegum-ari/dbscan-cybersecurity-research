"""
Sifirdan DBSCAN ile scikit-learn DBSCAN'in karsilastirilmasi.

Beklenti (teori): Cekirdek kumesi ve gurultu kumesi parametrelerle TEK
TURLU belirlenir; dolayisiyla iki uygulamada birebir ayni olmali.
Yalnizca birden fazla kumeye komsu SINIR noktalarin hangi kumeye
gittigi isleme sirasina bagli olabilir.

Çalıştırma: python -m pytest tests -q
veya: python tests/test_against_sklearn.py
"""

import os
import sys

import numpy as np
from sklearn.cluster import DBSCAN
from sklearn.datasets import make_circles, make_moons
from sklearn.metrics import adjusted_rand_score
from sklearn.neighbors import NearestNeighbors

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from src.dbscan_from_scratch import DBSCANScratch, k_distances  # noqa: E402

SEED = 42


def make_noisy(kind, n=500, n_noise=50, seed=SEED):
    """Sentetik veri + kontrollu uniform arka plan gurultusu."""
    rng = np.random.default_rng(seed)
    if kind == "moons":
        X, _ = make_moons(n_samples=n, noise=0.06, random_state=seed)
    else:
        X, _ = make_circles(
            n_samples=n, noise=0.05, factor=0.5, random_state=seed
        )
    lo, hi = X.min(axis=0) - 0.2, X.max(axis=0) + 0.2
    noise = rng.uniform(lo, hi, size=(n_noise, 2))
    return np.vstack([X, noise])


def compare(X, eps, min_pts, p=2.0, metric="euclidean"):
    ours = DBSCANScratch(eps=eps, min_pts=min_pts, p=p).fit(X)
    ref = DBSCAN(eps=eps, min_samples=min_pts, metric=metric).fit(X)

    ref_core = np.zeros(len(X), dtype=bool)
    ref_core[ref.core_sample_indices_] = True

    same_core = np.array_equal(ours.core_mask_, ref_core)
    same_noise = np.array_equal(ours.labels_ == -1, ref.labels_ == -1)
    ari = adjusted_rand_score(ref.labels_, ours.labels_)
    return same_core, same_noise, ari, ours, ref


def test_moons_euclid():
    X = make_noisy("moons")
    same_core, same_noise, ari, ours, _ = compare(X, 0.15, 5)
    assert same_core and same_noise
    assert ari > 0.99
    assert ours.n_clusters_ == 2


def test_circles_euclid():
    X = make_noisy("circles")
    same_core, same_noise, ari, _, _ = compare(X, 0.12, 5)
    assert same_core and same_noise and ari > 0.99


def test_manhattan_and_chebyshev():
    X = make_noisy("moons")
    for p, metric in [(1.0, "manhattan"), (np.inf, "chebyshev")]:
        same_core, same_noise, _, _, _ = compare(X, 0.15, 5, p, metric)
        assert same_core and same_noise


def test_parameter_grid():
    X = make_noisy("moons")
    for eps in [0.05, 0.1, 0.15, 0.3]:
        for m in [3, 5, 10, 20]:
            same_core, same_noise, _, _, _ = compare(X, eps, m)
            assert same_core and same_noise, (eps, m)


def test_k_distance_matches_sklearn():
    X = make_noisy("moons")
    k = 4  # MinPts = 5
    ours = k_distances(X, k)
    nn = NearestNeighbors(n_neighbors=k + 1).fit(X)
    ref = nn.kneighbors(X)[0][:, k]
    assert np.allclose(ours, ref)


if __name__ == "__main__":
    for kind, eps in [("moons", 0.15), ("circles", 0.12)]:
        X = make_noisy(kind)
        sc, sn, ari, ours, ref = compare(X, eps, 5)
        n_noise = int((ours.labels_ == -1).sum())
        n_border = int((ours.point_type_ == 1).sum())
        print(
            f"{kind:8s} eps={eps} MinPts=5 | kume={ours.n_clusters_} "
            f"cekirdek={int(ours.core_mask_.sum())} sinir={n_border} "
            f"gurultu={n_noise} | ayni_cekirdek={sc} ayni_gurultu={sn} "
            f"ARI={ari:.4f} | region_query={ours.n_region_queries_}"
        )
