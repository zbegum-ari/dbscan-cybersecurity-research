"""
DBSCAN - sifirdan (from scratch) uygulama.

Kaynak: Ester, Kriegel, Sander, Xu (1996), "A Density-Based Algorithm for
Discovering Clusters in Large Spatial Databases with Noise", KDD-96.

Bu dosyada hazir DBSCAN sinifi KULLANILMAZ. Yalnizca NumPy kullanilir.
Denklem numaralari (Denk. (1), (2), ...) raporun III. bolumundeki
numaralarla birebir aynidir:

    (1)  Mesafe:            d_p(x, y) = (sum_j |x_j - y_j|^p)^(1/p)
    (2)  eps-komsulugu:     N_eps(p) = { q in D : d(p, q) <= eps }
    (3)  Cekirdek:          |N_eps(p)| >= MinPts        (p dahil)
    (4)  Sinir:             p not in C, exists c in C: p in N_eps(c)
    (5)  Gurultu:           p not in C, not exists c in C: p in N_eps(c)
    (6)  Cekirdek grafi:    G_eps = (C, E), E = { (p,q) in C^2 : d <= eps }
    (7)  Yogunluk kestirimi: f_hat = |N_eps| / (n V_d eps^d), esik lambda
    (8)  k-mesafe:          p in C  <=>  k-dist(p) <= eps,  k = MinPts - 1
    (9)  Dirsek:            i* = argmax (x~_i - y~_i) / sqrt(2)
    (10) Yenilik skoru:     s(x) = min_{c in C} d(x, c)
"""

import math
from collections import deque

import numpy as np

# Etiket sabitleri
NOISE = -1  # Gurultu (Denk. 5)
UNCLASSIFIED = -2  # Henuz ziyaret edilmemis

# Nokta tipi sabitleri (gorsellestirme icin)
CORE, BORDER, NOISE_TYPE = 0, 1, 2


def minkowski_distances(X, point, p=2.0):
    """Bir noktanin veri setindeki TUM noktalara uzakligini hesaplar.

    Denk. (1): p=2 Oklid, p=1 Manhattan, p=np.inf Chebyshev.

    Parametreler
    ------------
    X : ndarray, sekil (n, d)
        Veri matrisi: n nokta, d ozellik.
    point : ndarray, sekil (d,)
        Sorgu noktasi.
    p : float
        Minkowski mertebesi.

    Donus
    -----
    ndarray, sekil (n,) : her noktaya uzaklik.
    """
    diff = np.abs(X - point)  # (n, d) - broadcasting
    if np.isinf(p):
        return diff.max(axis=1)  # Chebyshev: en buyuk fark
    return (diff**p).sum(axis=1) ** (1.0 / p)


class DBSCANScratch:
    """Ester vd. (1996) DBSCAN algoritmasinin egitim amacli uygulamasi.

    Parametreler
    ------------
    eps : float
        Komsuluk yaricapi (Denk. 2).
    min_pts : int
        Cekirdek esigi (Denk. 3). Noktanin KENDISI de sayilir;
        scikit-learn'deki ``min_samples`` ile ayni anlam.
    p : float
        Minkowski mesafe mertebesi (varsayilan 2 = Oklid).
    record_trace : bool
        True ise her region query ve etiket atamasi ``trace_`` listesine
        kaydedilir. Adim adim gorsellestirme (Deney 1) bunu kullanir.

    Ogrenilen nitelikler (fit sonrasi)
    -----------------------------------
    labels_ : ndarray (n,)      Kume numarasi, gurultu icin -1.
    core_mask_ : ndarray (n,)   True ise cekirdek nokta.
    point_type_ : ndarray (n,)  CORE=0, BORDER=1, NOISE_TYPE=2.
    n_region_queries_ : int     Yapilan region query sayisi.
    trace_ : list               Olay kaydi (record_trace=True ise).
    """

    def __init__(self, eps=0.2, min_pts=5, p=2.0, record_trace=False):
        if eps <= 0:
            raise ValueError("eps pozitif olmali.")
        if min_pts < 1:
            raise ValueError("min_pts en az 1 olmali.")
        self.eps = eps
        self.min_pts = min_pts
        self.p = p
        self.record_trace = record_trace

    # ------------------------------------------------------------------
    # Region Query - Denk. (2)
    # ------------------------------------------------------------------
    def _region_query(self, X, idx):
        """N_eps(x_idx) kumesini dondurur (noktanin kendisi dahil).

        Denk. (2).

        Maliyet: O(n * d) - indeks yapisi (KD-tree vb.) kullanilmadigi
        icin her sorgu tum veriyi tarar. Toplam maliyet bu yuzden O(n^2).
        """
        self.n_region_queries_ += 1
        dist = minkowski_distances(X, X[idx], self.p)
        neighbors = np.flatnonzero(dist <= self.eps)
        if self.record_trace:
            self.trace_.append(("query", idx, neighbors.copy()))
        return neighbors

    def _log(self, *event):
        if self.record_trace:
            self.trace_.append(event)

    # ------------------------------------------------------------------
    # Ana algoritma
    # ------------------------------------------------------------------
    def fit(self, X):
        """DBSCAN'i X uzerinde calistirir.

        Fikir: Etiketsiz her nokta icin region query yapilir.
          * |N_eps| < MinPts  -> simdilik GURULTU (sonradan sinira donebilir)
          * |N_eps| >= MinPts -> CEKIRDEK: yeni kume acilir ve kume,
            yogunluk-erisilebilir tum noktalara genisletilir (Denk. (3), (6)).
        """
        X = np.asarray(X, dtype=float)
        n = X.shape[0]
        self.labels_ = np.full(n, UNCLASSIFIED, dtype=int)
        self.core_mask_ = np.zeros(n, dtype=bool)
        self.n_region_queries_ = 0
        self.trace_ = []

        cluster_id = -1
        for i in range(n):
            if self.labels_[i] != UNCLASSIFIED:
                continue  # Daha once bir kumeye ya da gurultuye atanmis

            neighbors = self._region_query(X, i)
            if neighbors.size < self.min_pts:
                # Denk. (3) saglanmadi: cekirdek degil. Gecici gurultu.
                self.labels_[i] = NOISE
                self._log("noise", i)
                continue

            # i bir cekirdek nokta -> yeni kume
            cluster_id += 1
            self._expand_cluster(X, i, neighbors, cluster_id)

        self.point_type_ = self._classify_points()
        return self

    def _expand_cluster(self, X, seed_idx, seed_neighbors, cluster_id):
        """Bir cekirdek noktadan baslayip kumeyi genisletir.

        Bu, cekirdek noktalarin olusturdugu eps-grafinda bir genislik-once
        arama (BFS) islemidir. Kuyruga yalnizca cekirdek noktalarin
        komsulari eklenir; boylece cekirdek grafinin baglı bilesenleri
        (Denk. (6)) elde edilir. Sinir noktalar Denk. (4) ile eklenir.
        """
        self.labels_[seed_idx] = cluster_id
        self.core_mask_[seed_idx] = True
        self._log("new_cluster", seed_idx, cluster_id)

        queue = deque(seed_neighbors)
        while queue:
            q = queue.popleft()

            if self.labels_[q] == NOISE:
                # Daha once gurultu sanilmisti. Kendi komsulugu kucuk oldugu
                # icin cekirdek DEGIL, ama bir cekirdegin komsulugunda.
                # Denk. (4): SINIR nokta olarak kumeye katilir.
                # Tekrar sorgu gerekmez: cekirdek olmadigini zaten biliyoruz.
                self.labels_[q] = cluster_id
                self._log("border_from_noise", q, cluster_id)
                continue

            if self.labels_[q] != UNCLASSIFIED:
                continue  # Zaten bir kumede (bu kume ya da baskasi)

            self.labels_[q] = cluster_id
            q_neighbors = self._region_query(X, q)
            if q_neighbors.size >= self.min_pts:
                # q de cekirdek: onun komsulari da erisilebilir.
                self.core_mask_[q] = True
                self._log("core", q, cluster_id)
                for r in q_neighbors:
                    if self.labels_[r] in (UNCLASSIFIED, NOISE):
                        queue.append(r)
            else:
                # q cekirdek degil: sinir nokta, genisleme burada durur.
                self._log("border", q, cluster_id)

    def _classify_points(self):
        """Her noktayi CORE / BORDER / NOISE_TYPE olarak isaretler.

        Denk. (3), (4) ve (5).
        """
        types = np.full(self.labels_.shape, BORDER, dtype=int)
        types[self.core_mask_] = CORE
        types[self.labels_ == NOISE] = NOISE_TYPE
        return types

    def fit_predict(self, X):
        """DBSCAN'i calistirip kume etiketlerini dondurur (Denk. (1)-(6))."""
        return self.fit(X).labels_

    @property
    def n_clusters_(self):
        """Bulunan kume sayisini dondurur (Denk. (6) bilesen sayisi)."""
        return int(self.labels_.max() + 1) if self.labels_.size else 0


# ----------------------------------------------------------------------
# k-mesafe grafigi ve dirsek (elbow) - Denk. (8)-(9)
# ----------------------------------------------------------------------
def k_distances(X, k, p=2.0):
    """Her noktanin k. en yakin komsusuna uzakligini (kendisi HARIC) verir.

    Baglanti: Bir noktanin cekirdek olmasi icin, kendisi dahil MinPts
    nokta gerekir; yani kendisi haric (MinPts - 1) komsu. Bu yuzden
    eps secimi icin k = MinPts - 1 kullanilir:
        p cekirdektir  <=>  k-dist(p) <= eps.
    Denk. (8).
    Maliyet: O(n^2 * d) zaman, O(n) ek bellek (satir satir hesap).
    """
    X = np.asarray(X, dtype=float)
    n = X.shape[0]
    if not 1 <= k < n:
        raise ValueError("k, 1 ile n-1 arasinda olmali.")
    kd = np.empty(n)
    for i in range(n):
        dist = minkowski_distances(X, X[i], p)
        # Sirali dizide indeks 0 noktanin kendisi (mesafe 0);
        # indeks k, kendisi haric k. komsu.
        kd[i] = np.partition(dist, k)[k]
    return kd


def elbow_point(sorted_values):
    """Artan sirali bir egride dirsek noktasini bulur (Denk. (9)).

    Yontem: Egrinin ilk ve son noktasini birlestiren dogruya en uzak
    nokta (Kneedle yaklasiminin geometrik ozu). Eksenler [0, 1]'e
    olceklenir ki sonuc birimlerden bagimsiz olsun.

    Donus: (indeks, deger)
    """
    y = np.asarray(sorted_values, dtype=float)
    x = np.linspace(0.0, 1.0, y.size)
    y_n = (y - y.min()) / (y.max() - y.min() + 1e-12)
    # Dogru: (0, 0) -> (1, 1). Noktanin y = x dogrusuna dik uzakligi
    # |x - y| / sqrt(2); egri dogrunun altinda kaldigi icin x - y > 0.
    dist = (x - y_n) / np.sqrt(2.0)
    idx = int(np.argmax(dist))
    return idx, y[idx]


# ----------------------------------------------------------------------
# Denk. (7): yogunluk kestirimi ve esik (raporun III. bolumu)
def ball_volume(d):
    """Denk. (7): d boyutlu birim kure hacmi V_d = pi^(d/2)/Gamma(d/2+1)."""
    return math.pi ** (d / 2) / math.gamma(d / 2 + 1)


def density_estimate(n_neighbors, n, d, eps):
    """Denk. (7): f_hat(x) = |N_eps(x)| / (n V_d eps^d).

    n_neighbors bir sayi ya da numpy dizisi olabilir.
    """
    return n_neighbors / (n * ball_volume(d) * eps**d)


def density_threshold(n, d, eps, min_pts):
    """Denk. (7): lambda = MinPts / (n V_d eps^d).

    Denklem geregi f_hat(x) >= lambda, |N_eps(x)| >= MinPts ile
    ayni kosuldur (cekirdek tanimi, Denk. (3)).
    """
    return min_pts / (n * ball_volume(d) * eps**d)
