"""
Turkce heceleme listesi uretir (LaTeX'te Turkce heceleme deseni yoksa).
Kural: iki unlu arasindaki son unsuz bir sonraki heceye gecer
(V-CV, VC-CV, VCC-CV). Rapordaki tum kelimeler icin \\hyphenation{...}
satirlari report/generated/tr_hyphenation.tex dosyasina yazilir.
"""

import itertools
import re
import sys

V = set("aeıioöuüâîûAEIİOÖUÜÂÎÛ")
TR = "a-zA-ZçğıöşüÇĞİÖŞÜâîûÂÎÛ"


def syllabify(w):
    """Turkce kelimeyi unlu-unsuz kuralina gore hecelere ayirir."""
    idx = [i for i, ch in enumerate(w) if ch in V]
    cuts = []
    for a, b in itertools.pairwise(idx):
        cuts.append(b if b - a == 1 else b - 1)
    out, prev = [], 0
    for c in cuts:
        out.append(w[prev:c])
        prev = c
    out.append(w[prev:])
    return out


def main(src, dst):
    """Rapordan kelimeleri cikarip LaTeX hyphenation dosyasini yazar."""
    with open(src, encoding="utf-8") as f:
        text = f.read()
    text = re.sub(r"\\[a-zA-Z]+", " ", text)
    words = set(re.findall(rf"[{TR}]{{6,}}", text))
    lines = []
    for w in sorted(words):
        if not any(ch in V for ch in w) or w.isupper():
            continue
        syl = syllabify(w)
        # LaTeX: ilk ve son heceyi 2 harften kisa birakma
        if len(syl) < 2:
            continue
        lines.append("-".join(syl))
    with open(dst, "w", encoding="utf-8") as f:
        f.write("\\lefthyphenmin=2 \\righthyphenmin=2\n")
        for i in range(0, len(lines), 8):
            chunk = lines[i:][:8]
            f.write("\\hyphenation{" + " ".join(chunk) + "}\n")
    print(len(lines), "kelime")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
