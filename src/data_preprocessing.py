"""
CICIDS2017 (MachineLearningCSV) yukleme, temizleme ve ozellik donusumu.

Ilkeler
-------
* Etiket (Label) yalnizca DEGERLENDIRME icin tutulur; ozellik matrisine
  asla girmez ve olcekleyici etiket gormez.
* DBSCAN mesafe tabanli oldugu icin olcekleme zorunludur: aksi halde
  bayt/saniye gibi milyonlarla olculen bir ozellik, bayrak sayilari gibi
  kucuk ozellikleri mesafede tamamen ezer.
* Akis ozellikleri agir kuyrukludur (birkac akis cok buyuk degerler
  uretir). Bu yuzden once isaretli log donusumu, sonra olcekleme.
"""

import glob
import os
import re

import numpy as np
import pandas as pd
from sklearn.preprocessing import RobustScaler, StandardScaler

# Mesafede kullanilacak ozellikler. Destination Port bilerek DISARIDA:
# port numarasi kategoriktir, Oklid mesafesinde 80 ile 443'un "yakin"
# sayilmasi anlamsizdir.
FEATURES = [
    # Zaman
    "Flow Duration",
    "Flow IAT Mean",
    "Flow IAT Std",
    "Flow IAT Max",
    "Fwd IAT Mean",
    "Bwd IAT Mean",
    # Hacim
    "Total Fwd Packets",
    "Total Backward Packets",
    "Total Length of Fwd Packets",
    "Total Length of Bwd Packets",
    # Oran
    "Flow Bytes/s",
    "Flow Packets/s",
    # Paket boyutu
    "Packet Length Mean",
    "Packet Length Std",
    "Average Packet Size",
    # TCP bayraklari
    "FIN Flag Count",
    "SYN Flag Count",
    "RST Flag Count",
    "PSH Flag Count",
    "ACK Flag Count",
    # TCP pencere
    "Init_Win_bytes_forward",
    "Init_Win_bytes_backward",
]

# Ham etiket -> saldiri ailesi
FAMILY_RULES = [
    (r"^benign$", "Benign"),
    (r"^ddos", "DDoS"),
    (r"^dos ", "DoS"),
    (r"heartbleed", "DoS"),
    (r"portscan", "PortScan"),
    (r"patator", "BruteForce"),
    (r"^bot", "Botnet"),
    (r"^web attack", "WebAttack"),
    (r"infilt", "Infiltration"),
]

DAY_RULES = [
    ("monday", "Mon"),
    ("tuesday", "Tue"),
    ("wednesday", "Wed"),
    ("thursday", "Thu"),
    ("friday", "Fri"),
]


def _norm(col):
    """Sutun adindaki fazla bosluklari normalize eder (Bolum IV-D)."""
    return re.sub(r"\s+", " ", str(col)).strip()


def label_family(raw):
    """Ham CICIDS2017 etiketini saldiri ailesine esler (Bolum IV-D)."""
    s = str(raw).strip().lower()
    for pat, fam in FAMILY_RULES:
        if re.search(pat, s):
            return fam
    return "Other"


def load_raw(raw_dir):
    """data/raw altindaki tum CSV dosyalarini okur (Bolum IV-D, Deney 3)."""
    files = sorted(glob.glob(os.path.join(raw_dir, "*.csv")))
    if not files:
        raise FileNotFoundError(
            f"{raw_dir} icinde CSV yok. MachineLearningCSV.zip dosyasini "
            "buraya acin (README'ye bakin)."
        )
    parts = []
    for f in files:
        df = pd.read_csv(f, low_memory=False, encoding="latin-1")
        df.columns = [_norm(c) for c in df.columns]
        base = os.path.basename(f).lower()
        df["Day"] = next((d for k, d in DAY_RULES if k in base), "Unknown")
        df["SourceFile"] = os.path.basename(f)
        parts.append(df)
    return pd.concat(parts, ignore_index=True)


def clean(df, dedup=True):
    """Temizlik adimlari ve kayit sayisi raporu (Bolum IV-D, Deney 3).

    1) Tekrarlanan kolonlar (orn. 'Fwd Header Length.1') atilir.
    2) +/-Inf -> NaN; ozelliklerinde NaN olan satirlar atilir.
    3) Fiziksel olarak negatif olamayacak sure/hacim ozelliklerinde
       negatif deger iceren satirlar atilir.
    4) Birebir yinelenen kayitlar atilir (ayni akis vektoru + etiket).
    """
    report = {"rows_raw": len(df)}
    dup_cols = [c for c in df.columns if re.search(r"\.\d+$", c)]
    df = df.drop(columns=dup_cols)
    report["dropped_duplicate_columns"] = dup_cols

    missing = [f for f in FEATURES if f not in df.columns]
    if missing:
        raise KeyError(f"Beklenen ozellikler bulunamadi: {missing}")
    if "Label" not in df.columns:
        raise KeyError("Label kolonu bulunamadi.")

    raw_lbl = df["Label"].astype(str).str.strip().str.lower()
    report["raw_portscan_count"] = int(
        raw_lbl.str.contains("portscan", na=False).sum()
    )

    feats = df[FEATURES].apply(pd.to_numeric, errors="coerce")
    n_inf = int(np.isinf(feats.to_numpy()).any(axis=1).sum())
    feats = feats.replace([np.inf, -np.inf], np.nan)
    n_nan = int(feats.isna().any(axis=1).sum())
    report["rows_with_inf"] = n_inf
    report["rows_with_nan_or_inf"] = n_nan
    df = df.assign(**{f: feats[f] for f in FEATURES})
    df = df.dropna(subset=FEATURES)

    nonneg = [
        "Flow Duration",
        "Total Fwd Packets",
        "Total Backward Packets",
        "Total Length of Fwd Packets",
        "Total Length of Bwd Packets",
        "Flow Bytes/s",
        "Flow Packets/s",
    ]
    neg = (df[nonneg] < 0).any(axis=1)
    report["rows_with_negative_values_removed"] = int(neg.sum())
    df = df[~neg]

    before = len(df)
    if dedup:
        df = df.drop_duplicates(subset=FEATURES + ["Label"])
    report["exact_duplicates_removed"] = before - len(df)

    df["Label"] = df["Label"].astype(str).str.strip()
    df["Family"] = df["Label"].map(label_family)
    df["IsAttack"] = (df["Family"] != "Benign").astype(int)
    report["rows_clean"] = len(df)
    report["family_counts"] = df["Family"].value_counts().to_dict()
    report["label_counts"] = df["Label"].value_counts().to_dict()
    # Yalnizca analizde kullanilan kolonlar tutulur (bellek).
    keep = FEATURES + ["Label", "Family", "IsAttack", "Day"]
    df = df[[c for c in keep if c in df.columns]]
    return df.reset_index(drop=True), report


def signed_log1p(X):
    """sign(x) * log(1 + |x|): agir kuyrugu bastirir, 0'i korur,
    Init_Win = -1 gibi negatif ozel degerleri de tanimli birakir.

    Rapor: IV. bolum, Deney 3 on isleme (denklem numarasi yok).
    """
    return np.sign(X) * np.log1p(np.abs(X))


class FlowTransformer:
    """log donusumu + olcekleme. fit() yalnizca ozelliklerle cagrilir.

    scaler: 'standard' (z-skoru) veya 'robust' (medyan/IQR; aykiri
    degerlere daha dayanikli).
    """

    def __init__(self, scaler="robust", log=True):
        self.log = log
        self.scaler_name = scaler
        self.scaler = (
            RobustScaler() if scaler == "robust" else StandardScaler()
        )

    def _pre(self, df):
        """Log donusumunu uygular (Bolum IV-D, Deney 3)."""
        X = df[FEATURES].to_numpy(dtype=float)
        return signed_log1p(X) if self.log else X

    def fit(self, df):
        """Olcekleyiciyi yalnizca verilen veriye uydurur (sizinti onleme)."""
        self.scaler.fit(self._pre(df))
        return self

    def transform(self, df):
        """Ogrenilmis olcekleyiciyle ozellikleri donusturur (Bolum IV-D)."""
        return self.scaler.transform(self._pre(df))

    def fit_transform(self, df):
        """Uydurup donusturur (Bolum IV-D, Deney 3)."""
        return self.fit(df).transform(df)


def outlier_summary(df):
    """Her ozellik icin carpiklik ve IQR uc deger orani (Bolum IV-D)."""
    rows = []
    for f in FEATURES:
        x = df[f].to_numpy(dtype=float)
        q1, q3 = np.percentile(x, [25, 75])
        iqr = q3 - q1
        hi = q3 + 1.5 * iqr
        rows.append(
            {
                "feature": f,
                "median": float(np.median(x)),
                "p99": float(np.percentile(x, 99)),
                "max": float(x.max()),
                "skew": float(pd.Series(x).skew()),
                "iqr_outlier_pct": float((x > hi).mean() * 100),
            }
        )
    return pd.DataFrame(rows)
