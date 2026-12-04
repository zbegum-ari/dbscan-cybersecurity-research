"""
YALNIZCA KOD TESTI ICIN sahte CICIDS2017 benzeri CSV uretir.
Bu dosyalarin urettigi hicbir sayi rapora GIRMEZ. Amac: kolon adlari
(bastaki bosluklar), Inf/NaN, tekrarlanan kolon ve etiket yazimlari
gibi gercek veri ozelliklerine karsi boru hattinin calistigini gormek.

Kullanim: python tests/make_fake_cicids.py /tmp/fake_raw
"""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from src.data_preprocessing import FEATURES  # noqa: E402

FILES = {
    "Monday-WorkingHours.pcap_ISCX.csv": [("BENIGN", 6000)],
    "Tuesday-WorkingHours.pcap_ISCX.csv": [("BENIGN", 3000),
                                           ("FTP-Patator", 400),
                                           ("SSH-Patator", 300)],
    "Wednesday-workingHours.pcap_ISCX.csv": [("BENIGN", 3000),
                                             ("DoS Hulk", 800),
                                             ("DoS slowloris", 200)],
    "Thursday-WorkingHours-Morning-WebAttacks.pcap_ISCX.csv": [
        ("BENIGN", 2000), ("Web Attack \x96 Brute Force", 150),
        ("Web Attack \x96 XSS", 100)],
    "Friday-WorkingHours-Morning.pcap_ISCX.csv": [("BENIGN", 2000),
                                                  ("Bot", 300)],
    "Friday-WorkingHours-Afternoon-PortScan.pcap_ISCX.csv": [
        ("BENIGN", 2000), ("PortScan", 900)],
    "Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv": [("BENIGN", 2000),
                                                         ("DDoS", 900)],
}


def gen(label, n, rng):
    base = rng.lognormal(mean=3, sigma=2, size=(n, len(FEATURES)))
    if label != "BENIGN":  # saldiri: dar ve kaymis dagilim
        shift = (abs(hash(label)) % 7) + 1
        base = rng.lognormal(mean=3 + shift * 0.4, sigma=0.3,
                             size=(n, len(FEATURES)))
    df = pd.DataFrame(base, columns=[" " + f for f in FEATURES])
    df[" Destination Port"] = rng.integers(1, 65535, n)
    df[" Fwd Header Length"] = rng.integers(0, 100, n)
    df[" Fwd Header Length.1"] = df[" Fwd Header Length"]
    df[" Label"] = label
    return df


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "/tmp/fake_raw"
    os.makedirs(out, exist_ok=True)
    rng = np.random.default_rng(0)
    for fname, parts in FILES.items():
        df = pd.concat([gen(l, n, rng) for l, n in parts], ignore_index=True)
        df.iloc[:5, df.columns.get_loc(" Flow Bytes/s")] = np.inf
        df.iloc[5:8, df.columns.get_loc(" Flow Packets/s")] = np.nan
        df = pd.concat([df, df.iloc[:10]])  # yinelenen kayitlar
        df.to_csv(os.path.join(out, fname), index=False, encoding="latin-1")
    print("sahte veri:", out)
