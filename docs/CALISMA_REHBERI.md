# Çalışma Rehberi: DBSCAN Projesi (ISE 521, Konu 09)

Mücahit KAHVECİ · Zeynep Begüm ARI

Kılavuz açık: sunumda herhangi bir satır, formül ya da parametre sorulabilir ve "yapay zekâ böyle yazdı" cevabı seminer notunu sıfırlar. Bu rehber, projedeki her şeyi kendi cümlelerinizle anlatabilmeniz için yazıldı. Önerilen sıra:

1. Bölüm 1–3'ü okuyun ve sohbetteki etkileşimli simülasyonu adım adım oynatın.
2. `src/dbscan_from_scratch.py` dosyasını Bölüm 4'teki notlarla birlikte satır satır okuyun.
3. `notebooks/demo.ipynb` dosyasını kendi bilgisayarınızda çalıştırın.
4. Bölüm 7'deki 30 soruyu birbirinize sorun. Cevabı bakmadan söyleyemediğiniz her soruya geri dönün.

---

## 1. Tek cümlede DBSCAN

**Kalabalık yerler küme, yalnız kalan noktalar gürültüdür.**

- **ε (epsilon):** komşuluk yarıçapı ("telsizin menzili").
- **MinPts:** bir noktanın "yoğun" sayılması için ε yarıçapında olması gereken en az nokta sayısı. Noktanın **kendisi de sayılır**.
- **Çekirdek (core):** |N_ε(p)| ≥ MinPts.
- **Sınır (border):** kendisi çekirdek değil, ama bir çekirdeğin ε-komşuluğunda.
- **Gürültü (noise):** ne çekirdek ne de bir çekirdeğin komşuluğunda.

## 2. Matematik (rapordaki denklemler)

| Denk. | İfade | Söylemeniz gereken |
|---|---|---|
| (1) | d_p(x,y) = (Σ\|x_j − y_j\|^p)^(1/p) | p=2 Öklid, p=1 Manhattan, p=∞ Chebyshev. Kodda `minkowski_distances`. |
| (2) | N_ε(p) = {q ∈ D : d(p,q) ≤ ε} | Region query. Noktanın kendisi dahildir, çünkü d(p,p)=0. |
| (3) | \|N_ε(p)\| ≥ MinPts | Çekirdek koşulu. |
| (4)–(5) | Sınır / gürültü tanımı | Çekirdek kümesi C üzerinden. |
| (6) | G_ε = (C, E), E = {(p,q) ∈ C² : d(p,q) ≤ ε} | Kümeler bu grafın bağlı bileşenleri + komşu sınır noktalar. |
| (7) | f̂_ε(x) = \|N_ε(x)\| / (n·V_d·ε^d) | Düzgün çekirdekli yoğunluk kestirimi. Çekirdek ⇔ f̂ ≥ λ = MinPts/(n·V_d·ε^d). |
| (8) | p ∈ C ⇔ k-dist(p) ≤ ε, k = MinPts − 1 | k neden MinPts−1? Çünkü N_ε noktanın kendisini içerir. |
| (9) | i* = argmax (x̃_i − ỹ_i)/√2 | Dirsek: [0,1]'e ölçeklenmiş eğride, uçları birleştiren doğruya en uzak nokta. |
| (10) | s(x) = min_{c∈C} d(x,c) | Yenilik skoru. s ≤ ε ise x bir kümeye sınır nokta olarak girerdi; s > ε ise gürültü. |

**Erişilebilirlik asimetriktir:** q ∈ N_ε(p) ve p çekirdek ise q, p'den doğrudan erişilebilir. Bunun tersi gerekmez: sınır noktadan hiçbir yere erişilemez.

**Bağlantılılık simetriktir:** ortak bir o noktasından hem p'ye hem q'ya erişilebiliyorsa p ile q bağlantılıdır. Küme tanımı bu yüzden bağlantılılık üzerine kurulur.

**Küme:** (i) maksimallik: kümeden erişilebilen her nokta kümededir; (ii) bağlantılılık: kümedeki her çift bağlantılıdır.

### Kayıp fonksiyonu sorusu (en olası soru)

DBSCAN bir amaç fonksiyonunu optimize etmez. Gradyanı, iterasyonu ve yakınsama sorusu yoktur. Algoritma tanımlara göre çalışan deterministik bir graf işlemidir. Graf yorumundan üç sonuç çıkar:

1. Küme sayısı bir girdi değil, çıktıdır: bileşen sayısı. **DBSCAN bu yüzden k istemez.**
2. Çekirdek ve gürültü kümeleri tek türlü belirlenir. Bizim kodumuzla scikit-learn'ün 120/120 aynı çıkmasının sebebi budur.
3. İki farklı kümenin çekirdeğine komşu bir sınır noktanın ataması işleme sırasına bağlıdır.

**Olasılıksal yorum:** çekirdek koşulu, yoğunluk kestiriminin λ eşiğini aşmasıdır. Kümeler de yoğunluğun λ seviye kümesinin bağlı bileşenleridir. Tek bir λ seçmek zorunda olduğumuz için farklı yoğunluklu kümeler aynı anda bulunamaz. HDBSCAN tüm λ değerlerini bir hiyerarşide inceler.

**MinPts ≤ 2:** her komşu çifti bir kenar olur. DBSCAN bu durumda tek bağlantılı (single-linkage) kümelemenin ε yüksekliğindeki kesimine eşittir (yalnız noktalar gürültü olur).

### Karmaşıklık

- Her nokta tam bir kez sorgulanır, yani n region query yapılır.
- İndekssiz tarama: her sorgu O(n·d), toplam O(n²·d) zaman, O(n) ek bellek. Bu bizim gerçekleştirimimiz.
- scikit-learn KD/Ball-ağacı kullanır ve tüm komşulukları önce hesaplayıp bellekte tutar. Bellek O(n + Σ|N_ε|), büyük ε'da karesel büyür.
- Gan ve Tao (2015): orijinal makaledeki O(n log n) iddiası en kötü durumda geçersizdir, O(n²); d ≥ 3 için Ω(n^{4/3}) alt sınır vardır.
- Schubert vd. (2017): eleştiri algoritmaya değil indeks varsayımına yöneltilmelidir; iyi parametreyle DBSCAN hâlâ rekabetçidir.

## 3. Kronoloji (sunumdaki sıra)

| Yıl | Çalışma | Bir cümle |
|---|---|---|
| 1996 | DBSCAN (Ester vd.) | Yoğunluk-erişilebilirlik ve gürültü kavramları |
| 1998 | GDBSCAN (Sander vd.) | Genel tanım, MinPts = 2·boyut sezgisi |
| 1999 | OPTICS (Ankerst vd.) | Tüm ε'lar için erişilebilirlik sıralaması |
| 2000 | LOF (Breunig vd.) | Gürültü yerine sürekli aykırılık skoru |
| 2002 | Eskin vd. | Etiketsiz veride geometrik anomali tespiti; "saldırılar azınlıktadır" varsayımı |
| 2009 | Chandola vd. | Anomali tespiti taraması |
| 2010 | Sommer ve Paxson | Ağ saldırı tespitinde ML neden zor |
| 2013 | HDBSCAN (Campello vd.) | Yoğunluk hiyerarşisi, ε'a gerek yok |
| 2015 | Gan ve Tao | Karmaşıklık iddiasının çürütülmesi |
| 2017 | Schubert vd. | Yanıt: iyi parametreyle DBSCAN hâlâ iyi |
| 2018 | CICIDS2017 (Sharafaldin vd.) | Kullandığımız veri seti |
| 2021–22 | Engelen vd., Lanvin vd. | CICIDS2017'deki akış ve etiket hataları |
| 2022 | Arp vd. | Güvenlikte ML tuzakları (sızıntı, gerçekçi olmayan oranlar) |

## 4. Kod: satır satır `dbscan_from_scratch.py`

- **`minkowski_distances(X, point, p)`**: `X - point` broadcasting ile (n, d) fark matrisi üretir. Satır toplamı Denk. (1)'dir. Tek NumPy işlemiyle bir noktanın herkese uzaklığı hesaplanır.
- **`_region_query(X, idx)`**: `dist <= eps` olan indeksleri döndürür. Noktanın kendisi de dahildir. Her çağrı `n_region_queries_` sayacını 1 artırır. Testte bu sayı n'e eşit çıktı (550).
- **`fit(X)`**: tüm etiketler `UNCLASSIFIED (-2)` ile başlar. Etiketsiz her nokta için sorgu yapılır:
  - |N| < MinPts ise nokta **geçici** gürültüdür (−1). Sonradan sınır noktaya dönebilir.
  - Aksi halde yeni küme açılır ve `_expand_cluster` çağrılır.
- **`_expand_cluster`**: bir kuyruk (`deque`) ile genişlik-önce arama (BFS) yapar. Kuyruktan çıkan q için:
  - **q gürültü ise:** sınır nokta olur ve kümeye katılır. **Tekrar sorgulanmaz**, çünkü çekirdek olmadığını zaten biliyoruz.
  - **q zaten bir kümedeyse:** atlanır.
  - **q etiketsizse:** kümeye katılır ve sorgulanır. Çekirdek çıkarsa komşuları kuyruğa eklenir, yani küme büyür. Çekirdek değilse sınır noktadır ve genişleme o yönde durur.
- **`_classify_points`**: çekirdek maskesi ve etiketlerden CORE / BORDER / NOISE_TYPE dizisini üretir.
- **`record_trace=True`**: her olayı (`query`, `noise`, `new_cluster`, `core`, `border`, `border_from_noise`) kaydeder. Adım adım şekil ve demo bu kayıttan çizilir.
- **`k_distances(X, k)`**: `np.partition(dist, k)[k]` ile k. en küçük mesafeyi bulur. İndeks 0 noktanın kendisidir (mesafe 0), bu yüzden indeks k kendisi hariç k. komşudur. Tüm diziyi sıralamaktan daha hızlıdır.
- **`elbow_point`**: eğriyi [0,1]'e ölçekler, y = x doğrusuna dik uzaklığı en büyük olan noktayı seçer.

### Diğer dosyalar

- **`synthetic_experiments.py`**: Deney 1–2. `make_noisy` 500 yapı noktasına 50 düzgün gürültü ekler; gürültünün gerçek etiketi −1'dir.
- **`data_preprocessing.py`**: CSV kolon adlarındaki boşlukları temizler, tekrarlanan kolonu atar, Inf → NaN yapar, yinelenenleri atar. `FlowTransformer` önce sign·log1p dönüşümü, sonra RobustScaler uygular.
- **`network_anomaly_detection.py`**: Deney 3A–3E. `build_sample` %5 saldırı oranı kurar. `choose_eps` dirseği **log ölçekte** arar. `expected_pairs` bellek korumasıdır.
- **`evaluation.py`**: kesinlik, duyarlılık, F1, FPR, ROC-AUC, PR-AUC, aile dağılımı ve küme saflığı.

## 5. Ezberlemeniz gereken sayılar (sentetik, gerçek çıktılar)

| Ne | Değer |
|---|---|
| Veri | 500 yapı noktası + 50 gürültü (%9,1), seed = 42 |
| MinPts | 4 (= 2·d, d = 2) |
| ε (dirsek) | hilal 0.102, daire 0.125 |
| Hilal sonucu | 2 küme, 497 çekirdek, 15 sınır, 38 gürültü, ARI 0.908 |
| Gürültü kesinliği / duyarlılığı | hilal %84 / %64, daire %95 / %38 |
| Karşılaştırma ARI | K-Means 0.20, Ward 0.22, tek bağlantı 0.00, DBSCAN 0.91 |
| Duyarlılık ızgarası | 19 ε × 6 MinPts = 114 ayar |
| Farklı yoğunluk | DBSCAN en iyi ARI 0.79, HDBSCAN 0.99 |
| Doğrulama | 120 / 120 ayarda çekirdek ve gürültü scikit-learn ile aynı |
| Hız (n = 4000) | scikit-learn yaklaşık 8 kat hızlı (makineye bağlı) |
| CICIDS kurgu | 22 özellik, MinPts = 44, 20.000 akış, %5 saldırı, 5 tohum (42–46) |
| Gürültü taraması | %2–29 gürültü × 10 tohum: hilalde duyarlılık hep %60–72, kesinlik gürültüyle artar |

### CICIDS2017 sayıları (gerçek çıktılar, `results/metrics/`; hepsi 5 tohum ortalaması ± std)

| Ne | Değer |
|---|---|
| Ham → temiz akış | 2.830.743 → 2.187.868 (2.867 Inf/NaN, 115 negatif, 639.893 kopya); temiz veride %15,4 saldırı |
| Dışarıda bırakılan | Infiltration (36 akış); 11 Heartbleed DoS ailesine katıldı |
| PortScan | ham 158.930 → temizlik sonrası 1.955 (neredeyse hepsi kopya) |
| Dirsek kuralı | kararsız: ε = 1.31 ± 0.27 (1.06–1.63); 5 tohumun 2'sinde akışların %98'inden fazlası tek kümede |
| q95 kuralı | kararlı: ε = 1.37 ± 0.04, ortalama 7,6 küme, %2,4 gürültü |
| 3A (q95) | duyarlılık 0.042 ± 0.022, kesinlik 0.087, F1 0.057 ± 0.029, FPR 0.023 |
| 3A aileler | PortScan %16,0 ± 12,6 gürültü (tohuma göre çok değişken); DDoS, BruteForce, WebAttack < %1 |
| 3B üst sınır | etiketle seçilmiş en iyi ayar (tohum 42) bile F1 0.168 |
| 3C saldırı oranı | %1'de gürültü payı: DDoS %66,1 (tohumlar arası %52–73), DoS %69,7, PortScan %29,7; %5'te DDoS %0,1. %1'de aile başına yalnız 33 akış |
| 3D ölçekleme | F1: log+Robust 0.057, log+Standard 0.123, Standard (log yok) 0.099; Robust (log yok) bellek sınırı |
| 3F doğal oran | %15,4 saldırıda q95 duyarlılık 0.017, F1 0.031 |
| 3F kopyalar korunmuş | q95 F1 0.052 (%5), 0.027 (doğal); dirsek kuralı her şeyi tek kümeye koyuyor |
| 3E yenilik (ROC-AUC) | DBSCAN 0.780 ± 0.007; 43-NN 0.780; 1-NN 0.766; LOF 0.762; Isolation Forest 0.851 |
| 3E bootstrap (DBSCAN − X) | LOF +0.018 [0.013, 0.023]; 43-NN −0.001 [−0.002, 0.001] (fark yok); IF −0.071 [−0.081, −0.061] |
| 3E PR-AUC | DBSCAN 0.182; 1-NN 0.272 (en iyi); taban oran 0.05 |
| 3E ε eşiği | tespit 0.607, yanlış alarm %8,3, kesinlik 0.279 |
| 3E aile bazında | PortScan %92,9, DDoS %90,3, DoS %86,2, BruteForce %52,2, Botnet %38,6, WebAttack %4,2 |
| Gerçek veride doğrulama | 3.000 akışta sıfırdan kod = scikit-learn (çekirdek ve gürültü aynı) |

## 6. Siber güvenlik bağlantısı

- **Çekirdek:** olağan trafik davranışının yoğun bölgesi.
- **Sınır:** normalin kenarı. Yanlış alarmlar en çok buradan çıkar.
- **Gürültü:** hiçbir yoğun kalıba uymayan akış. Bu ille de saldırı demek değildir.
- **Ana bulgu (sentetik):** DBSCAN "seyrek bölgede kalanı" bulur, "kaynağı farklı olanı" değil.
- **Hipotez (CICIDS):** hacimsel saldırılar (DoS, DDoS, PortScan) çok sayıda benzer akış üretir. Saldırı oranı arttıkça gürültü olmaktan çıkıp kendi kümelerini kurarlar. Seyrek saldırılar (WebAttack, Botnet) ise gürültüye düşmeye daha yatkındır. **Sonuç:** hipotez hacimsel saldırılar için doğrulandı (Deney 3C). Saldırı oranı %1 iken DDoS ve DoS akışlarının üçte ikisi gürültü; %5'te DDoS'ta sıfır. BruteForce, Botnet ve WebAttack hiçbir oranda gürültüye düşmedi.
- **Ana mesaj:** DBSCAN'i "kendi verisindeki gürültü" olarak kullanmak işe yaramadı (F1 0.057; doğal oranda ve kopyalarla da aynı). Temiz bir normal trafikten profil kurmak (yenilik modu) hacimsel saldırıların %86–93'ünü yakaladı. Ama bu skor DBSCAN'e özgü değil: k-NN uzaklığı aynı sonucu veriyor, Isolation Forest daha iyi. DBSCAN'in katkısı, ε sayesinde etiketsiz bir alarm eşiği.
- **Port neden dışarıda?** Port kategoriktir. Öklid mesafesinde 80 ile 443'ün "yakın" olması anlamsızdır.
- **Neden log + ölçekleme?** Bayt/s milyonlarla, bayrak sayısı birlerle ölçülür. Ölçeklenmezse mesafeyi tek bir özellik belirler. Akışlar ağır kuyruklu olduğu için önce log dönüşümü yapılır. RobustScaler medyan ve IQR kullandığı için aykırı değerlerden az etkilenir.
- **Sızıntı:** etiketler DBSCAN'e, ölçekleyiciye ve ε seçimine girmez. Yalnızca örneklem oranını sabitlemek ve değerlendirmek için kullanılır.

## 7. Hocanın sorabileceği sorular ve kısa cevaplar

1. **DBSCAN neden küme sayısı istemez?** Küme sayısı, çekirdek grafının bağlı bileşen sayısıdır. Algoritmanın çıktısıdır, girdisi değil.
2. **Kayıp fonksiyonu nedir?** Yoktur. Tanımlara göre çalışan deterministik bir graf işlemidir; olasılıksal karşılığı bir yoğunluk eşiğidir (Denk. 7).
3. **MinPts noktanın kendisini sayar mı?** Evet. Kodda `dist <= eps` noktanın kendisini döndürür, scikit-learn'de de öyledir.
4. **k-distance'ta k neden MinPts − 1?** Çünkü N_ε noktanın kendisini içerir. Kendisi hariç MinPts − 1 komşu gerekir; böylece "p çekirdek ⇔ k-dist(p) ≤ ε" olur.
5. **k-distance grafiği nasıl yorumlanır?** Düz bölge küme içi noktalardır, sağdaki dik yükseliş gürültüdür. Dirsek ikisinin geçişidir.
6. **Dirseği nasıl buldunuz?** Eksenleri [0,1]'e ölçekleyip uçları birleştiren doğruya en uzak noktayı seçtik (Denk. 9). CICIDS'te log ölçekte aradık, çünkü k-mesafe birkaç büyüklük mertebesine yayılıyor.
7. **ε neden önemli?** Küçükse her şey gürültü olur ya da kümeler parçalanır; büyükse kümeler birleşir. İki hilal için doğru aralık dardır (Deney 2).
8. **MinPts'in geometrik etkisi nedir?** Yoğunluk eşiğini yükseltir ve kestirimi pürüzsüzleştirir. Büyük MinPts birleşmeyi geciktirir, ama küçük ε'da gerçek kümeleri de gürültüye iter. 2·d sezgisi Sander vd. 1998'den gelir.
9. **Gürültü noktaları nasıl belirlenir?** Çekirdek olmayan ve hiçbir çekirdeğin ε-komşuluğunda bulunmayan noktalar gürültüdür.
10. **Bir nokta önce gürültü olup sonra sınır olabilir mi?** Evet. Kendi komşuluğu küçük olduğu için önce gürültü sayılır, sonra bir kümenin genişlemesi sırasında bir çekirdeğin komşuluğunda bulunur. Kodda `border_from_noise` dalı.
11. **Sınır nokta neden kümeyi büyütmez?** Erişilebilirlik yalnızca çekirdekten başlar. Sınır noktanın komşuları kuyruğa eklenmez.
12. **Algoritmanın başarısız olduğu durumu nasıl gösterdiniz?** Farklı yoğunluklu kümelerle. Hiçbir ε üç kümeyi birden bulamadı (en iyi ARI 0.79); HDBSCAN 0.99 aldı.
13. **Tek bağlantılı kümeleme neden 0 ARI aldı?** Gürültü noktaları hilaller arasında köprü kurdu ve her şey tek kümede birleşti. DBSCAN'de bu noktalar çekirdek olmadığı için köprü kuramaz.
14. **Kodunuzla scikit-learn neden aynı çıkıyor? Farklar nerede olabilir?** Çekirdek ve gürültü tanım gereği tek türlüdür. Farklar ancak sınır noktaların atamasında çıkabilir.
15. **Karmaşıklık nedir?** n sorgu × O(n·d) = O(n²·d) zaman, O(n) ek bellek. İndeksle ortalamada hızlanır ama en kötü durum O(n²)'dir.
16. **scikit-learn'ün örtük tercihleri neler?** `min_samples` kendini sayar; tüm komşuluklar önce hesaplanıp bellekte tutulur; `algorithm='auto'` KD veya Ball ağacı seçer; sınır noktalar veri sırasına göre atanır.
17. **Gürültü = saldırı mı?** Hayır. Gürültü "seyrek" demektir. Sentetik veride bile eklenen gürültünün yalnızca %64'ü gürültü olarak bulundu.
18. **ROC-AUC'yi nasıl hesapladınız?** DBSCAN'in çıktısı ikili olduğu için yenilik modu kurduk. Model Pazartesi'nin benign trafiğiyle kuruldu; test akışının skoru en yakın çekirdek noktaya uzaklıktır.
19. **Pazartesi'yi kullanmak bir tür etiket kullanımı değil mi?** Evet, yarı denetimli bir varsayımdır ve raporda açıkça yazıyor. Ana deney (3A) tamamen etiketsizdir.
20. **Veri sızıntısını nasıl önlediniz?** Etiketler DBSCAN'e, ölçekleyiciye ve ε seçimine girmez. Yenilik modunda ölçekleyici yalnızca eğitim verisiyle uydurulur.
21. **Neden %5 saldırı oranı?** Kümeleme tabanlı tespit saldırıların azınlıkta olduğunu varsayar. Oranı sabitledik ve %1–%20 aralığında ayrıca taradık (Deney 3C).
22. **Neden RobustScaler?** Ortalama ve standart sapma yerine medyan ve IQR kullanır; ağır kuyruklu akış verisinde aykırı değerlerden az etkilenir. Deney 3D'de StandardScaler ve log'suz seçeneklerle karşılaştırdık.
23. **Boyut laneti DBSCAN'i nasıl etkiler?** Yüksek boyutta mesafeler birbirine yaklaşır, k-mesafe eğrisi düzleşir, dirsek belirsizleşir ve indeksler doğrusal taramaya yaklaşır.
24. **CICIDS2017'nin sorunları neler?** Akış üretimi ve etiketlerinde belgelenmiş hatalar var (Engelen 2021, Lanvin 2022). Tek bir test ağı ve 2017 trafiği.
25. **Dirsek yöntemi CICIDS'te neden başarısız oldu?** 22 boyutta mesafeler birbirine yaklaşır; k-mesafe eğrisi log ölçekte neredeyse düz yükselir ve belirgin dirsek yoktur. Kural tohumdan tohuma farklı ε seçti (1.06–1.63); 5 tohumun 2'sinde her şey tek kümeye düştü.
26. **q95 kuralı etiket sızıntısı değil mi?** Hayır. Tek tek akışların etiketine değil, yalnızca "en fazla %5 anomali" ön varsayımına dayanır. Kural, sonuçları görmeden önce tanımlandı. Isolation Forest'taki `contamination` parametresine benzer.
27. **WebAttack neden yakalanmadı?** Web saldırıları akış düzeyinde sıradan HTTP isteklerine benzer (benzer paket boyutları, süreler, bayraklar). Ayırt edici bilgi paketlerin içeriğindedir; akış özelliklerinde değildir.
28. **Neden %5'te F1 bu kadar düşük, ama yenilik modunda iyi?** 3A'da profil saldırıları da içeren veriden kuruluyor; yeterince çok saldırı kendi yoğun bölgesini oluşturuyor. 3E'de profil temiz Pazartesi trafiğinden kuruluyor; saldırılar bu profile uzak kalıyor.
29. **PortScan neden temizlikte bu kadar azaldı?** 158.930 akışın büyük kısmı birebir aynı akış vektörünün kopyası (aynı tarama paketi, aynı özellikler). Kopyalar atılmasaydı yapay yoğun bölgeler oluşacaktı.
30. **DBSCAN olmadan da aynı sonuç alınır mıydı?** Yenilik modunda evet: 43. komşuya uzaklık aynı ROC-AUC'yi veriyor (bootstrap farkı sıfır). Çünkü Pazartesi verisinin %92'si çekirdek; en yakın çekirdeğe uzaklık pratikte k-NN uzaklığıdır. Isolation Forest daha iyi (0.851).
31. **Sayılar neden tek tohum değil?** İlk sürümde manşet sayılar tek tohumdandı; şimdi hepsi 5 tohum ortalaması ± std. Tek tohum yalnızca örnek şekillerde (k-mesafe, etiketli tarama) kullanılıyor.
32. **Kopyaları silmek DBSCAN'e haksızlık değil mi?** Olabilir, çünkü DDoS'un yoğunluğu kısmen tekrardan gelir. Bu yüzden kopyaları koruyarak da denedik (3F): q95 F1 0.052, sonuç değişmedi.
33. **Gerçek saldırı oranında ne oluyor?** Temiz veride saldırı oranı %15,4. Bu oranda duyarlılık 0.017'ye düşüyor; saldırılar kalabalıklaştıkça kümelere karışıyor.
34. **Bu veri setinde DBSCAN kullanan başka çalışma var mı?** Var ama hibrit: Najafimehr vd. 2022 (DBSCAN + sınıflandırıcı), Kaliyaperumal vd. 2024 (OCSVM/otokodlayıcı + DBSCAN). Gürültüyü tek başına dedektör olarak sınayan bulamadık.
35. **DBSCAN'in bugünkü rolü nedir?** Öğrenilmiş gömme uzaylarında küme sayısı bilinmeden yoğun grupları bulmak. Güvenlikte en iyi rolü tek başına dedektör değil, keşif aracıdır.

## 8. Sunum planı (15–20 dk + 5–10 dk demo)

| Slaytlar | Konu | Sunan |
|---|---|---|
| 1–8 | Kapak, ısınma, soru, DBSCAN fikri, tarihçe, adımlar, ε seçimi | Zeynep |
| 9–14 | Üç test: gürültü, ayarlar, başarısızlık, CICIDS kurgusu, iki sonuç | Mücahit |
| 15 | Ana çıkarım | İkiniz birlikte |
| 16–17 | Kaynakça (gösterilir, okunmaz) | — |
| Yedekler | Grafik soruları, formüller, graf yorumu, doğrulama, ε ve sızıntı, temel yöntemler, ön işleme | Soru gelirse |
| Demo | `notebooks/demo.ipynb` | Mücahit çalıştırır, Zeynep anlatır |

Her slaytın konuşmacı notlarında söylenecekler, grafik okuma adımları ve olası sorular yazılı (`docs/SUNUM_METNI.md`).
