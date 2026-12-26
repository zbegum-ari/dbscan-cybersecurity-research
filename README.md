# DBSCAN Tabanlı Yoğunluk Kümeleme ile Ağ Trafiğinde Saldırı ve Anomali Tespiti

**ISE 521 – Yapay Zekâda Öğrenme Yöntemleri · Konu 09: Yoğunluk Tabanlı Kümeleme (DBSCAN) ve Gürültü Ayrıştırma**
Sakarya Üniversitesi, Bilişim Sistemleri Mühendisliği

Mücahit KAHVECİ (Y255052070) · Zeynep Begüm ARI (Y265052008)

## Özet

Bu depo, DBSCAN algoritmasının sıfırdan (hazır DBSCAN sınıfı kullanılmadan) yazılmış bir gerçekleştirimini, mekanizmasını gösteren sentetik deneyleri ve CICIDS2017 ağ trafiği üzerinde gözetimsiz anomali tespiti uygulamasını içerir. Tüm sonuçlar sabit rastgelelik tohumlarıyla tek komutla yeniden üretilir. CICIDS2017 sayıları beş tohumun (42–46) ortalaması ± standart sapmasıdır; sentetik gürültü taraması 10 tohum kullanır.

## Kurulum

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Deneyler Python 3.12 / 3.13, scikit-learn 1.9.1, NumPy 2.5.3 ve pandas 3.0.5 ile çalıştırılmıştır; `requirements.txt` bu sürümleri sabitler.

## Veri seti (CICIDS2017)

1. https://www.unb.ca/cic/datasets/ids-2017.html adresinden **MachineLearningCSV.zip** dosyasını indirin.
2. İçindeki 8 CSV dosyasını `data/raw/` klasörüne açın:

```
data/raw/Monday-WorkingHours.pcap_ISCX.csv
data/raw/Tuesday-WorkingHours.pcap_ISCX.csv
data/raw/Wednesday-workingHours.pcap_ISCX.csv
data/raw/Thursday-WorkingHours-Morning-WebAttacks.pcap_ISCX.csv
data/raw/Thursday-WorkingHours-Afternoon-Infilteration.pcap_ISCX.csv
data/raw/Friday-WorkingHours-Morning.pcap_ISCX.csv
data/raw/Friday-WorkingHours-Afternoon-PortScan.pcap_ISCX.csv
data/raw/Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv
```

Veri dosyaları büyük olduğu için depoya eklenmez (`.gitignore`).

## Çalıştırma

```bash
python run_all.py            # testler + tüm deneyler + rapor
python run_all.py --quick    # CICIDS2017 deneyleri küçük örneklemle (hızlı kontrol)
```

Tek tek çalıştırmak için:

```bash
python -m pytest tests -q                      # sıfırdan DBSCAN == scikit-learn
python -m src.synthetic_experiments            # Deney 1 ve 2
python -m src.network_anomaly_detection        # Deney 3 (CICIDS2017)
python -m src.network_anomaly_detection --tex-only   # yalnızca kayıtlı sonuçlardan LaTeX tablo/makrolarını üret
```

Canlı demo için: `notebooks/demo.ipynb`. Sunum görselleri: `python -m src.presentation_figures`.

## Klasör yapısı

```
src/
  dbscan_from_scratch.py       DBSCAN (Denk. 1–10), k-mesafe, dirsek, yoğunluk
  synthetic_experiments.py     Deney 1–2: hilal/daire, bölge sorgusu, duyarlılık, gürültü oranı taraması
  data_preprocessing.py        CICIDS2017 yükleme, temizlik, log + ölçekleme
  network_anomaly_detection.py Deney 3A–3F: gürültü = saldırı, duyarlılık, saldırı oranı,
                               ölçekleme, yenilik modu + temel yöntemler (k-NN, LOF,
                               Isolation Forest, bootstrap), doğal oran ve kopyalar
  evaluation.py                Precision, Recall, F1, FPR, ROC-AUC, saflık
  plot_style.py                Ortak grafik ayarları (PDF + 300 DPI PNG)
  presentation_figures.py      Sunum görselleri
tests/
  test_against_sklearn.py      Çekirdek/gürültü kümelerinin birebir eşitliği
  test_density_equation.py     Denk. (7) yoğunluk eşiği ve birim top hacmi testi
  make_fake_cicids.py          YALNIZCA kod testi için sahte veri (rapora girmez)
tools/
  tr_hyphenation.py            Türkçe LaTeX heceleme listesi üreticisi
notebooks/
  demo.ipynb                   Canlı demo not defteri
results/figures, results/metrics   Üretilen şekiller ve sayılar
report/main.tex                IEEE formatında bildiri (Türkçe)
report/generated/              Koddan otomatik üretilen tablo ve sayılar
```

## Kod ↔ rapor eşleşmesi

| Rapor | Kod |
|---|---|
| Denk. (1) Minkowski mesafesi | `minkowski_distances` |
| Denk. (2) ε-komşuluğu, region query | `DBSCANScratch._region_query` |
| Denk. (3)–(5) çekirdek, sınır, gürültü | `fit`, `_expand_cluster`, `_classify_points` |
| Denk. (6) ε-grafı ve BFS genişlemesi | `_expand_cluster` |
| Denk. (7) yoğunluk eşiği | `ball_volume`, `density_estimate`, `density_threshold` (test: `tests/test_density_equation.py`) |
| Denk. (8) k-mesafe | `k_distances` |
| Denk. (9) dirsek | `elbow_point` |
| Denk. (10) yenilik skoru | `network_anomaly_detection.exp_novelty` |

## Deney tasarımı ve sızıntı önlemleri

- Etiketler DBSCAN'e, ölçekleyiciye ya da ε seçimine hiçbir aşamada girmez. Yalnızca örneklem kompozisyonunu (saldırı oranı) sabitlemek ve sonuçları değerlendirmek için kullanılır.
- Yenilik modunda (3E) ölçekleyici ve bütün skorlar yalnızca Pazartesi'nin benign trafiğiyle kurulur. Test, Salı–Cuma akışlarıdır. DBSCAN skoru 1-NN, 43-NN, LOF ve Isolation Forest ile karşılaştırılır; farklar eşleştirilmiş bootstrap (1000 tekrar) ile %95 güven aralığında verilir.
- Gerçekçilik kontrolleri (3F): veri setinin doğal saldırı oranı (%15,4) ve birebir kopyaların korunduğu veri.
- Infiltration ailesi (36 akış) örneklem kurmaya yetmediği için dışarıda bırakılır; Heartbleed (11 akış) DoS ailesine katılır.
- Bilinen sınırlılık: CICIDS2017'nin özgün MachineLearningCSV sürümü kullanılmıştır; Engelen vd. (2021) ve Lanvin vd. (2023) etiket hatalarını belgelemiş ve düzeltilmiş sürümler yayımlamıştır.
- Hedef port, kategorik olduğu için mesafeye katılmaz.
- ε iki etiketsiz kuralla seçilir: log ölçekte k-mesafe dirseği ve k-mesafenin %95 yüzdeliği ("en fazla %5 anomali" ön varsayımı). CICIDS2017'de dirsek kuralı tohuma göre kararsız olduğu (5 tohumun 2'sinde tek dev küme) için ikinci kural ayrıca raporlanır.
- Tam CICIDS2017 deneyi 8 çekirdekli, 8 GB RAM'li bu ortamda (sentetik deneyler ve testlerle birlikte) yaklaşık 5 dakikada tamamlandı (daha düşük çekirdek/bellekli ortamda ~9 dakika); daha az bellekte işlem sonlanabilir. Zamanlamalar (`tab_timing`) makineye bağlıdır, sayısal sonuçlar değildir.
- scikit-learn DBSCAN tüm komşulukları bellekte tutar. Belleği aşacak ε ayarları çalıştırılmaz ve sonuç dosyasında "atlandı (bellek)" olarak işaretlenir.

## Lisans ve atıf

Veri seti: Sharafaldin, Lashkari, Ghorbani, ICISSP 2018, doi:10.5220/0006639801080116.
