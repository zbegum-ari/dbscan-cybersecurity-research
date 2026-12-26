"""
Tek komutla tum deneyleri, sekilleri, tablolari ve raporu yeniden uretir.

    python run_all.py            # her sey
    python run_all.py --quick    # CICIDS2017 icin hizli (kucuk orneklem) mod

Adimlar
  1) Birim testleri (sifirdan DBSCAN == scikit-learn)
  2) Deney 1-2: sentetik veri
  3) Deney 3: CICIDS2017 (data/raw altinda CSV varsa)
  4) Rapor: Turkce heceleme listesi + LaTeX derleme (latexmk varsa)
"""

import argparse
import glob
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))


def run(cmd, cwd=ROOT):
    """Alt sureci yazdirip hata durumunda durarak calistirir."""
    print("\n$ " + " ".join(cmd), flush=True)
    subprocess.run(cmd, cwd=cwd, check=True)


def main():
    """Testler, sentetik/CICIDS deneyleri ve rapor uretimini yurutur."""
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--skip-report", action="store_true")
    a = ap.parse_args()
    py = sys.executable

    run([py, "-m", "pytest", "tests", "-q"])
    run([py, "-m", "src.synthetic_experiments"])

    if glob.glob(os.path.join(ROOT, "data", "raw", "*.csv")):
        cmd = [py, "-m", "src.network_anomaly_detection"]
        run(cmd + (["--quick"] if a.quick else []))
    else:
        print(
            "\n[!] data/raw altinda CSV yok: Deney 3 atlandi "
            "(README > Veri seti)."
        )

    if not a.skip_report:
        run(
            [
                py,
                "tools/tr_hyphenation.py",
                "report/main.tex",
                "report/generated/tr_hyphenation.tex",
            ]
        )
        if shutil.which("latexmk"):
            run(
                ["latexmk", "-pdf", "-interaction=nonstopmode", "main.tex"],
                cwd=os.path.join(ROOT, "report"),
            )
        else:
            print("\n[!] latexmk yok: raporu Overleaf'te derleyin.")
    print("\nBitti. Sekiller: results/figures, metrikler: results/metrics")


if __name__ == "__main__":
    main()
