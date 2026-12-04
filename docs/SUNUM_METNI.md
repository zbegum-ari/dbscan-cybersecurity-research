# Sunum Metni: DBSCAN ile Ağ Trafiğinde Saldırı ve Anomali Tespiti

ISE 521 Seminer · Mücahit KAHVECİ (Y255052070) · Zeynep Begüm ARI (Y265052008)

Hikâye: Soru → Araç → Test → Cevap. Her slaytın altında konuşma dilinde bir özet cümlesi ve yol haritası şeridi var; grafikli slaytların notlarında HOCA SORARSA blokları bulunur. Süre: yaklaşık 18 dakika anlatım + 5–10 dakika canlı demo. Isınmayı (1–8) Zeynep, kendi çalışmamızı (9–15) Mücahit anlatır; 16. slayt birlikte. Atıf numaraları rapordaki IEEE kaynakçasıyla aynıdır. Yedek slaytlar sunumda gösterilmez; yalnızca soru gelirse açılır.

Görsel dil: kırık beyaz zemin (#F7F6F2), antrasit metin (#23272E), tek vurgu rengi derin lacivert (#1D4E89); başlıklar EB Garamond, metin Public Sans. Kutu yerine ince çizgiler, büyük rakamlar ve geniş boşluk; ardışık slaytlar farklı yerleşim kullanır.

---

## 1. Perde: Soru

### Slayt 1: Yoğunluk, gürültü ve saldırı

**Slayt üzerinde görünecek metin**
- *Üst etiket:* ISE 521 · Yapay Zekâda Öğrenme Yöntemleri · Konu 09
- DBSCAN ile ağ trafiğinde saldırı ve anomali tespiti
- Mücahit KAHVECİ · Y255052070
- Zeynep Begüm ARI · Y265052008
- Sakarya Üniversitesi · Bilişim Sistemleri Mühendisliği
- DBSCAN: Density-Based Spatial Clustering of Applications with Noise · Gürültülü Uygulamaların Yoğunluk Tabanlı Uzamsal Kümelemesi

**Görsel / diyagram**
- Görsel yok: tipografi, ince çizgiler ve boşlukla kurulmuş metin sahnesi.

**Konuşmacı notları**

Sunan: Zeynep · yaklaşık 30 saniye

"Merhaba, ben Zeynep, yanımda Mücahit var. Bugün size DBSCAN diye bir algoritmayı anlatacağız. Adı biraz uzun, ama fikri çok basit: kalabalık olan yerleri bir grup sayıyor, tek başına kalan noktaları da 'gürültü' diye ayırıyor.

Bizim merak ettiğimiz şey de şu: ağ trafiğinde bu 'tek başına kalan' noktalar saldırı olabilir mi? Önce fikri birkaç resimle anlatacağız, sonra kendi deneylerimizle bu sorunun cevabını göstereceğiz."

GEÇİŞ: "Başlamadan önce size küçük bir soru sormak istiyorum."

### Slayt 2: Bu resimde kaç grup görüyorsunuz?

**Slayt üzerinde görünecek metin**
- K-Means mesafeye bakıyor, DBSCAN kalabalığa.
- Önce bir tahmin: siz kaç grup görüyorsunuz?

**Görsel / diyagram**
- Gri noktalardan oluşan iki hilal şekli ve etrafa dağılmış rastgele noktalar
- Aynı veri: K-Means hilalleri ortadan kesiyor; DBSCAN iki hilali doğru buluyor ve dağınık noktaları gri çarpıyla gürültü olarak ayırıyor

**Konuşmacı notları**

Sunan: Zeynep · yaklaşık 1 dakika

Önce yalnızca gri resim ekranda. Sınıfa sorun: "Burada kaç grup görüyorsunuz?" Birkaç saniye bekleyin. Çoğu kişi "iki hilal" der, bazıları "etrafta dağınık noktalar da var" der. İkisi de doğru.

1. TIKLAMA, iki yöntemin sonucu gelir:

"Aynı soruyu bilgisayara soralım. Soldaki K-Means'e 'iki grup bul' dedik. Gördüğünüz gibi hilalleri ortadan kesti. Çünkü K-Means her noktayı en yakın merkeze bağlıyor, yani yuvarlak gruplar bekliyor. Sağdaki DBSCAN'e kaç grup olduğunu hiç söylemedik. Yine de iki hilali buldu, dağınık noktaları da gri çarpıyla ayrı tuttu."

GRAFİĞİ OKURKEN: Önce sol resimdeki renk sınırına bakın: mavi ile turuncu, hilalin ortasından geçiyor. Sonra sağa geçin: her hilal kendi renginde, gri çarpılar etrafta dağınık.

2. TIKLAMA, alt cümle: "Farkın özü bu: K-Means mesafeye bakıyor, DBSCAN kalabalığa."

HOCA SORARSA

- Neden bu grafik? Aynı veride iki yöntemi yan yana koyunca fark tek bakışta görülüyor. İki hilal, yoğunluk tabanlı yöntemleri denemek için literatürde sık kullanılan bir şekil.

- Başka ne gösterebilirdiniz? Sadece bir başarı tablosu. Ama tablo farkı ölçer, göstermez; resim neden farklı olduğunu da anlatıyor.

- Adil bir karşılaştırma mı? Evet. K-Means'e doğru grup sayısını, yani iki'yi biz verdik; en iyi şansını tanıdık. Uyum skoru K-Means'te 0,20, DBSCAN'de 0,91.

GEÇİŞ: "Peki kalabalığa bakan bir algoritma bizim alanımızda, ağ güvenliğinde ne işe yarar?"

### Slayt 3: Ağ trafiği de bir nokta bulutu

**Slayt üzerinde görünecek metin**
- *Üst etiket:* Soru · bu neden bizi ilgilendiriyor?
- Normal trafik kalabalık, saldırı yalnız mı? [5], [6]
- Ya saldırı kendi kalabalığını kurarsa?
- Kavramsal şema, gerçek veri değildir. DDoS: Distributed Denial of Service · Dağıtık Hizmet Engelleme.
- Ağdaki her bağlantıyı bir nokta gibi düşünün.

**Görsel / diyagram**
- Kavramsal şema: kalabalık mavi normal trafik bulutu, tek tük kırmızı çarpı şeklinde alışılmadık akışlar ve sağ altta turuncu, sıkışık bir DDoS saldırı patlaması

**Konuşmacı notları**

Sunan: Zeynep · yaklaşık 1 dakika

"Bu bizi neden ilgilendiriyor? Bir ağdaki her bağlantıyı düşünün. Ne kadar sürdü, kaç paket gitti, kaç bayt taşındı... Bu sayılarla her bağlantıyı bir nokta olarak çizebiliriz. Yani ağ trafiği de aslında bir nokta bulutu.

Saldırı tespitinde eski ve çok çekici bir fikir var: normal trafik çoğunlukta ve birbirine benziyor, saldırılar az ve farklı [5], [6]. Bu doğruysa DBSCAN'in 'yalnız' dediği noktalar tam da saldırılar olmalı."

GRAFİĞİ OKURKEN: Bu bir kavramsal şema, gerçek veri değil. Önce ortadaki mavi buluta bakın: normal trafik. Sonra kırmızı çarpılara: tek tük, alışılmadık bağlantılar. Bunlar fikrin umut verdiği kısım. Son olarak sağ alttaki turuncu yığına bakın.

"Ama bir risk var: sağ alttaki turuncu yığın. DDoS, yani dağıtık hizmet engelleme saldırısında aynı anda binlerce benzer bağlantı gelir. Bunlar yalnız değil, kendi kalabalığını kuruyor. O zaman DBSCAN onları gürültü değil, bir grup sayabilir."

HOCA SORARSA

- Bu gerçek veri mi? Hayır, fikri anlatmak için çizdiğimiz bir şema; slaytta da yazıyor. Gerçek verinin iki boyuta indirgenmiş hali kod deposunda var.

- Neden gerçek veriyi göstermediniz? Yirmi iki boyutu ikiye indirince gruplar üst üste biniyor; fikir kayboluyordu.

GEÇİŞ: "İşte bu iki ihtimal bizi şu soruya getirdi."

### Slayt 4: DBSCAN'in yalnız bıraktığı noktalar saldırı mı?

**Slayt üzerinde görünecek metin**
- *Üst etiket:* Soru · ne soruyoruz?
- 01
- Yapay veri: "gürültü" tam olarak ne demek?
- 02
- Ayarlar: menzili değiştirince ne oluyor?
- 03
- Gerçek trafik: CIC-IDS2017'de yalnız noktalar saldırı mı? [12]
- CIC-IDS2017: Canadian Institute for Cybersecurity Intrusion Detection Evaluation Dataset 2017 · Kanada Siber Güvenlik Enstitüsü Saldırı Tespiti Değerlendirme Veri Seti 2017
- Kısacası: DBSCAN'in yalnız bıraktığı nokta saldırı mı?

**Görsel / diyagram**
- Görsel yok: tipografi, ince çizgiler ve boşlukla kurulmuş metin sahnesi.

**Konuşmacı notları**

Sunan: Zeynep · yaklaşık 45 saniye

"Sorumuz tek cümle: DBSCAN'in yalnız bıraktığı noktalar saldırı mı?

Bunu üç adımda cevapladık. Önce cevabını bildiğimiz yapay bir veride 'gürültü' ne demek, ona baktık. Sonra ayarlarla oynadık: menzili değiştirince sonuç nasıl değişiyor? En son da gerçek ağ trafiğinde denedik. Bunun için Kanada Siber Güvenlik Enstitüsü'nün yayımladığı CIC-IDS2017 veri setini kullandık [12].

Bir de şunu söyleyelim: algoritmayı hazır bir kütüphaneden çağırmadık, kendimiz yazdık. Sonra hazır kütüphaneyle karşılaştırdık ve aynı sonucu verdiğini gördük. Ayrıntısı yedek slaytta."

GEÇİŞ: "Bu soruyu cevaplamak için önce aracımızı yakından tanıyalım: DBSCAN tam olarak ne yapıyor?"

---

## 2. Perde: Araç

### Slayt 5: Kalabalıktaysan küme, yalnızsan gürültü

**Slayt üzerinde görünecek metin**
- *Üst etiket:* Araç · DBSCAN ne yapıyor?
- **ε (epsilon)**
- Menzil: bir noktanın etrafına ne kadar uzağa bakacağı
- **MinPts (Minimum Points · en az nokta)**
- Kalabalık sayılmak için menzilde gereken nokta sayısı
- **Küme sayısı**
- Biz vermiyoruz; kalabalıklar belirliyor [1]
- Kalabalığın içindeysen küme, yalnızsan gürültüsün.

**Görsel / diyagram**
- Kavram şeması: ε yarıçaplı daireler içinde bir çekirdek nokta, bir sınır nokta ve uzakta bir gürültü noktası

**Konuşmacı notları**

Sunan: Zeynep · yaklaşık 1,5 dakika

"Algoritmanın bütün fikri bu resimde. Herkesin elinde bir telsiz olduğunu düşünün. Epsilon, yani ε, telsizin menzili. MinPts ise 'burası kalabalık' demek için menzilde olması gereken en az kişi sayısı. Bu resimde dört."

GRAFİĞİ OKURKEN: Üç daireye sırayla bakın.

- Mavi nokta: dairesinin içinde bir sürü nokta var. Bu bir çekirdek nokta, kalabalığın ortasında.

- Turuncu nokta: kendi dairesinde yeterince kişi yok, ama mavinin dairesinin içinde duruyor. Bu bir sınır nokta, kalabalığın kenarında.

- Kırmızı nokta: kimsenin menzilinde değil. Bu gürültü.

"Küme şöyle oluşuyor: çekirdekler menzillerindeki herkesi gruba çağırıyor. Sınır noktalar gruba katılıyor ama başkasını çağırmıyor. En güzel tarafı da şu: kaç grup olduğunu biz söylemiyoruz. Kaç kalabalık varsa o kadar grup çıkıyor. Bu fikri 1996'da Ester ve arkadaşları önerdi [1]."

HOCA SORARSA

- MinPts neden dört? İki boyutlu veride "boyutun iki katı" diye bilinen pratik bir kural var [2]. Buradaki ε yalnızca örnek.

- Turuncu nokta neden çekirdek değil? Kendi menzilinde dörtten az nokta var. Ama bir çekirdeğin menzilinde olduğu için gruba kenardan katılıyor.

- Bu şema elle mi çizildi? Hayır. Hangi noktanın ne olduğuna bizim yazdığımız DBSCAN kodu karar verdi.

GEÇİŞ: "Bu basit fikir 1996'da ortaya çıktı ve o günden beri gelişiyor."

### Slayt 6: Otuz yılda üç soru: yoğunluk, gürültü, hız

**Slayt üzerinde görünecek metin**
- *Üst etiket:* Araç · bu fikir nereden geliyor?
- 1996
- **DBSCAN [1]**
- Kalabalık ve gürültü fikri
- 1999
- **OPTICS [3]**
- Bütün menzillere tek seferde bakmak
- 2000
- **LOF [4]**
- Gürültüye bir derece vermek
- 2013
- **HDBSCAN [9]**
- Menzil seçmeye gerek bırakmamak
- 2015–17
- **Hız tartışması [10], [11]**
- Kötü durumda yavaş, pratikte yeterli
- 2018
- **CIC-IDS2017 [12]**
- Bizim kullandığımız veri seti
- OPTICS: Ordering Points To Identify the Clustering Structure · Kümeleme Yapısını Bulmak İçin Noktaları Sıralama. LOF: Local Outlier Factor · Yerel Aykırılık Faktörü. HDBSCAN: Hierarchical DBSCAN · Hiyerarşik DBSCAN.
- Fikir 1996'dan; sonraki çalışmalar onun eksiklerini kapatmış.

**Görsel / diyagram**
- Görsel yok: tipografi, ince çizgiler ve boşlukla kurulmuş metin sahnesi.

**Konuşmacı notları**

Sunan: Zeynep · yaklaşık 1,5 dakika

"DBSCAN 1996'da Ester, Kriegel, Sander ve Xu tarafından önerildi [1]. Sonraki yıllarda üç soru öne çıktı.

Birincisi: farklı yoğunluktaki gruplar. Tek bir menzil hem çok sıkışık hem seyrek bir grubu aynı anda yakalayamıyor. OPTICS, bütün menzilleri tek seferde görmeyi sağladı [3]. HDBSCAN ise menzil seçme derdini tamamen ortadan kaldırdı [9].

İkincisi: gürültü sadece 'evet ya da hayır' mı olmalı? LOF, her noktaya 'ne kadar aykırı' olduğunu gösteren bir derece verdi [4]. Bunu sonuçlarda karşılaştırma için kullandık.

Üçüncüsü: hız. 2015'te Gan ve Tao, orijinal makaledeki hız iddiasının en kötü durumda geçerli olmadığını gösterdi [10]. 2017'de orijinal yazarlar, iyi ayarlarla algoritmanın pratikte hâlâ iyi çalıştığını savundu [11].

Son kutu da bizim gerçek veri setimiz [12]."

GRAFİĞİ OKURKEN: Soldan sağa bir zaman çizgisi. Gözünüzü yıllara değil, altlarındaki kısa cümlelere götürün; her biri bir öncekinin eksiğini kapatıyor.

HOCA SORARSA

- DBSCAN'i bu veri setinde başkaları kullandı mı? Evet, ama hep başka bir yöntemle birlikte. Najafimehr ve arkadaşları önce DBSCAN ile kümeleyip sonra etiketli bir sınıflandırıcı kullanmış [17]; Kaliyaperumal ve arkadaşları DBSCAN'i başka yöntemlerin şüpheli bulduğu trafiği gruplamak için kullanmış [18]. DBSCAN'in gürültüsünü tek başına dedektör olarak sınayan bir çalışma bulamadık; bizim odağımız bu.

GEÇİŞ: "Tarihçeyi bıraktık. Şimdi algoritmanın içine girip adım adım nasıl çalıştığına bakalım."

### Slayt 7: Algoritma üç adımda çalışıyor

**Slayt üzerinde görünecek metin**
- *Üst etiket:* Araç · nasıl çalışıyor?
- 1
- Bir noktanın menzilindeki komşuları say.
- 2
- Yeterince kalabalıksa yeni bir grup aç.
- 3
- Kalabalık komşularla yayıl, kenarda dur.
- Bir noktadan başla, kalabalık oldukça yayıl, kenarda dur.

**Görsel / diyagram**
- Bölge sorgusu sürecinin dört anı: ilk sorgu, küme genişliyor, gürültüden sınıra dönüş ve sonuç

**Konuşmacı notları**

Sunan: Zeynep · yaklaşık 1 dakika (istenirse burada kısa canlı demo: notebooks/demo.ipynb)

"Algoritma üç adımda çalışıyor. Bir noktayı alıyoruz ve menzilindeki komşularını sayıyoruz. Buna bölge sorgusu, İngilizcede 'region query' deniyor. Yeterince kalabalıksa yeni bir grup açıyoruz. Sonra o grubu yayıyoruz: komşulardan hangisi de kalabalığın ortasındaysa onun komşularını da gruba katıyoruz. Bir dedikodunun kalabalıkta kulaktan kulağa yayılması gibi. Kenardaki bir noktaya gelince yayılma duruyor."

GRAFİĞİ OKURKEN: Dört kareyi soldan sağa okuyun. Mavi kesikli daire, o anda bakılan noktanın menzili.

- Birinci kare: ilk sorgu.

- İkinci kare: grup büyüyor.

- Üçüncü kare en ilginci: bir nokta önce gürültü diye işaretleniyor, sonra bir çekirdeğin menziline düştüğü anlaşılınca kenar noktaya dönüyor.

- Dördüncü kare: sonuç.

"Yani gürültü etiketi kesin değil; algoritma sonuna kadar fikrini değiştirebiliyor."

HOCA SORARSA

- Bu kareler nereden geliyor? Kodumuz her adımı kaydediyor; bu kareler o kayıtlardan çizildi, elle çizilmedi.

- Ne kadar hızlı? Her nokta bir kez sorgulanıyor. Nokta sayısı ikiye katlanınca süre kabaca dörde katlanıyor. Ayrıntısı yedek slaytta.

GEÇİŞ: "Bütün bu süreç tek bir ayara bağlı: menzil, yani ε. Onu nasıl seçeceğiz?"

### Slayt 8: Menzili nasıl seçiyoruz? ε = dirsek

**Slayt üzerinde görünecek metin**
- *Üst etiket:* Araç · menzili nasıl seçiyoruz?
- ε = dirsek
- Her noktanın komşularına uzaklığını küçükten büyüğe dizin. Eğrinin birden dikleştiği yer menzil olur [1], [11].
- Grafiğin kırıldığı yer bize menzili söylüyor.

**Görsel / diyagram**
- İki hilal ve iç içe daireler için sıralı 3-mesafe grafikleri; dirsek noktaları ε yaklaşık 0,102 ve 0,125

**Konuşmacı notları**

Sunan: Zeynep · yaklaşık 1 dakika

"Menzili nasıl seçeceğiz? Orijinal makalede önerilen basit bir yol var [1]. Her nokta için 'en yakın birkaç komşum ne kadar uzakta?' diye soruyoruz ve bu uzaklıkları küçükten büyüğe diziyoruz."

GRAFİĞİ OKURKEN: Yatay eksende bütün noktalar var, dikey eksende her noktanın komşusuna uzaklığı. Gözünüzü önce eğrinin solundaki düz kısma götürün: kalabalığın içindeki noktalar, komşuları hep yakında. Sonra sağ uca bakın: eğri birden yukarı fırlıyor. Bunlar yalnız noktalar. Kırmızı nokta, eğrinin kırıldığı yer; biz buna 'dirsek' diyoruz. Menzili orada seçiyoruz.

"Bu veride menzil 0,10 civarı çıktı. Bunu göz kararı seçmedik, basit bir geometrik kuralla bulduk. Bu yöntemin gerçek ağ trafiğinde zorlandığını birazdan göreceğiz."

HOCA SORARSA

- Neden bu grafik? Etiket gerektirmeyen ve orijinal makalede önerilen yöntem bu [1].

- Dirseği nasıl buldunuz? Eğrinin iki ucunu düz bir çizgiyle birleştirip bu çizgiye en uzak noktayı seçtik.

- Grafikteki "3-mesafe" ne? Her noktanın kendisi hariç üçüncü en yakın komşusuna uzaklığı. MinPts dört olduğu ve nokta kendisini de saydığı için üç alıyoruz.

- Başka ne kullanılabilirdi? OPTICS'in grafiği [3] ya da menzil seçmeyi gerektirmeyen HDBSCAN [9].

GEÇİŞ: "Aracımızı tanıdık. Şimdi sözü Mücahit'e bırakıyorum; sorumuzu üç testle cevaplayacağız."

---

## 3. Perde: Test

### Slayt 9: Eklediğimiz gürültünün hepsi bulunmadı

**Slayt üzerinde görünecek metin**
- *Üst etiket:* Test 1 · gürültü ne demek?
- %84
- "Gürültü" dediklerinin gerçekten gürültü çıkma oranı
- %64
- Eklediğimiz gürültünün bulunma oranı
- İki hilal: 500 nokta ve 50 rastgele gürültü noktası · MinPts = 4 · ε = 0,102
- Gürültünün hepsini bulamıyor; kalabalığa yakın olanı kaçırıyor.

**Görsel / diyagram**
- İki hilal ve iç içe dairelerde çekirdek (mavi daire), sınır (turuncu üçgen) ve gürültü (kırmızı çarpı) noktaları

**Konuşmacı notları**

Sunan: Mücahit · yaklaşık 1,5 dakika · açılış: "Teşekkürler Zeynep."

"İlk testte cevabını bildiğimiz bir veri kurduk: beş yüz noktalık iki hilal ve üstüne bilerek eklediğimiz elli rastgele nokta. Böylece hangisinin gerçekten gürültü olduğunu biliyoruz."

GRAFİĞİ OKURKEN: Mavi daireler kalabalığın içindeki noktalar, turuncu üçgenler kenardakiler, kırmızı çarpılar gürültü. Önce hilallerin ne kadar temiz bulunduğuna bakın. Sonra hilallerin hemen yanına düşen birkaç noktaya bakın; bazıları kırmızı değil, turuncu.

"İki sayıya bakalım. Gürültü dediği noktaların yüzde 84'ü gerçekten bizim eklediğimiz noktalar; yani gürültü dediğinde çoğunlukla haklı. Ama eklediğimiz gürültünün sadece yüzde 64'ünü bulabildi.

Bu algoritmanın hatası değil. Rastgele attığımız noktaların bir kısmı tesadüfen hilallerin dibine düştü. DBSCAN onlara 'sen kalabalığın kenarındasın' dedi ve gruba kattı. Kendi tanımına göre doğru olanı yaptı.

Buradan çıkan ders bütün sunumun özü: DBSCAN'in gürültüsü 'seyrek yerde kalan nokta' demek, 'farklı yerden gelen nokta' değil."

HOCA SORARSA

- Neden bu grafik? Üç nokta tipini aynı resimde gösteriyor. Renkle birlikte şekil de kullandık; renk ayırt edemeyenler ve siyah-beyaz baskı için.

- Neden iki ayrı sayı? Biri "gürültü dediğinde haklı mı?" sorusunun, diğeri "gerçek gürültünün ne kadarını buldu?" sorusunun cevabı. Bunlar kesinlik ve duyarlılık; ikisi farklı hataları ölçüyor.

- Başka ne gösterebilirdiniz? Bir doğru-yanlış tablosu. Ama tablo hatanın nerede olduğunu, yani kalabalığın kenarında olduğunu göstermez.

- Daireler verisinde? Orada duyarlılık yüzde 38; aynı nedenle, noktalar dairelerin yanına düşüyor.

- Bu tek bir örnek değil mi? Deneyi beş farklı gürültü oranıyla (yüzde 2 ile 29 arası) ve on tekrarla yeniden yaptık. Hilallerde duyarlılık her seferinde yüzde 60 ile 72 arasında kaldı; yani bulgu tesadüf değil.

GEÇİŞ: "Gürültünün ne demek olduğunu gördük. Peki ayarları değiştirirsek ne olur?"

### Slayt 10: Menzil çok darsa parçalanıyor, çok genişse birleşiyor

**Slayt üzerinde görünecek metin**
- *Üst etiket:* Test 2 · ayarlar neyi değiştiriyor?
- 114 ayar denedik; doğru resim yalnızca dar bir aralıkta çıkıyor.
- Menzil çok dar ya da çok genişse resim bozuluyor.

**Görsel / diyagram**
- Aynı iki hilal verisi dört ayarla: ε 0,06'da 26 küme; ε 0,12'de doğru 2 küme; ε 0,30'da tek küme; MinPts 20 ile ε 0,12'de 7 küme ve yüzde 66 gürültü

**Konuşmacı notları**

Sunan: Mücahit · yaklaşık 1 dakika

"Aynı veriyi dört farklı ayarla çalıştırdık."

GRAFİĞİ OKURKEN: Dört kareyi soldan sağa okuyun. Her karenin başlığında menzil ve o ayarda kaç grup çıktığı yazıyor. Renkler grupları, gri çarpılar gürültüyü gösteriyor.

- Birinci kare, menzil 0,06: menzil o kadar dar ki kimse yeterince komşu bulamıyor; hilaller yirmi altı parçaya bölünüyor.

- İkinci kare, menzil 0,12: doğru resim. İki grup ve eklediğimize yakın miktarda gürültü.

- Üçüncü kare, menzil 0,30: menzil o kadar geniş ki iki hilal arasındaki boşluk kapanıyor; her şey tek grup.

- Dördüncü kare: menzil yine 0,12, ama MinPts'i yirmiye çıkardık. 'Kalabalık' çıtası yükselince gerçek hilallerin çoğu bile gürültüye düştü.

"Toplamda 114 ayar denedik. Doğru resim sadece dar bir aralıkta çıkıyor. Bu yüzden menzil seçimi DBSCAN'in en kritik kararı."

HOCA SORARSA

- Neden dört kare? Üç durumu, yani parçalanmayı, doğru resmi ve birleşmeyi, bir de MinPts'in etkisini aynı ölçekte göstermek için.

- 114 ayarın tamamı nerede? Raporda, Şekil 3'te: grup sayısı, gürültü oranı ve uyum skoru eğrileri.

- Başka ne gösterebilirdiniz? Menzil ve MinPts'in bütün kombinasyonları için bir ısı haritası. Ama dinleyici için örnek resimler daha anlaşılır.

GEÇİŞ: "Doğru menzili bulsak bile her veride çalışır mı? Hayır. İşte zayıf noktası."

### Slayt 11: Tek bir menzil, farklı kalabalıklara uymuyor

**Slayt üzerinde görünecek metin**
- *Üst etiket:* Test 2 · nerede zorlanıyor?
- Tek bir menzil, farklı kalabalıklara uymuyor.
- Denediğimiz her menzilde DBSCAN en fazla 0,79; HDBSCAN 0,99 [9]
- Uyum skoru: ARI, Adjusted Rand Index · Düzeltilmiş Rand İndeksi (1 = tam uyum, 0 = rastgele)
- Farklı kalabalıklar tek bir menzile sığmıyor.

**Görsel / diyagram**
- İki yoğun yakın küme ve bir seyrek küme: k-mesafe grafiği; küçük ε seyrek kümeyi parçalıyor; büyük ε yoğun kümeleri birleştiriyor; HDBSCAN üç kümeyi doğru buluyor

**Konuşmacı notları**

Sunan: Mücahit · yaklaşık 1 dakika

"Her algoritmanın zorlandığı bir yer var. DBSCAN'inki bu. Burada bilerek iki çok sıkışık, birbirine yakın grup ve bir de seyrek grup kurduk."

GRAFİĞİ OKURKEN: En soldaki eğriyi geçin, ikinci kareden başlayın.

- Küçük menzil: soldaki iki sıkışık grup doğru ayrılıyor, ama sağ üstteki seyrek grup parçalanıp gri gürültüye dönüyor.

- Büyük menzil: seyrek grup kurtuluyor, ama bu sefer soldaki iki sıkışık grup tek renk oluyor, yani birleşiyor.

- Son kare HDBSCAN: üçü de doğru.

"Yani bir şeyi düzeltirken öbürünü bozuyoruz. Yirmi farklı menzil denedik; hiçbiri üç grubu birden bulamadı. Başarıyı bir uyum skoruyla ölçtük: bir tam uyum, sıfır rastgele demek. DBSCAN en iyi 0,79'da kaldı. HDBSCAN tek bir menzil seçmek yerine bütün kalabalık seviyelerine birlikte baktığı için 0,99 aldı [9].

Bu, gerçek trafiğe geçmeden önemli bir uyarı: ağda da farklı yoğunlukta trafik türleri var."

HOCA SORARSA

- Bu veriyi neden böyle kurdunuz? Tek menzilin ikilemini en sade gösteren durum bu olduğu için.

- Neden HDBSCAN ile karşılaştırdınız? Bu sorunun literatürdeki doğrudan çözümü o [9].

- 0,79 kötü mü? Kötü değil, ama üç grubu birden bulamadığını gösteriyor. Asıl mesaj sayı değil, tek bir ayarın iki ihtiyacı aynı anda karşılayamaması.

GEÇİŞ: "Bu uyarıyı aklımızda tutarak gerçek ağ trafiğine geçelim."

### Slayt 12: Gerçek trafiği nasıl hazırladık?

**Slayt üzerinde görünecek metin**
- 2,83 milyon ağ akışı
- Temizlik: 640 bin kopya kayıt atıldı
- 22 özellik: süre, paket, bayt, TCP bayrakları
- Log dönüşümü ve ölçekleme
- DBSCAN etiketleri görmeden çalışıyor
- Etiketler yalnızca sonucu ölçmek için
- *Üst etiket:* Test 3 · gerçek trafikte nasıl denedik?
- 20.000 akışlık örneklemler, yüzde 5 saldırı, beş tekrar. Gerçek saldırı oranıyla ve kopyalar korunarak da denedik.
- Etiketleri modele hiç göstermedik [14].
- TCP: Transmission Control Protocol · İletim Kontrol Protokolü. Veri setindeki saldırılar: DoS (Denial of Service · Hizmet Engelleme), DDoS, port tarama, kaba kuvvet parola denemesi, botnet ve web saldırıları [12].
- Gerçek trafiği temizledik, sayıya çevirdik, etiketi sakladık.

**Görsel / diyagram**
- Görsel yok: tipografi, ince çizgiler ve boşlukla kurulmuş metin sahnesi.

**Konuşmacı notları**

Sunan: Mücahit · yaklaşık 1,5 dakika

"Gerçek veri olarak CIC-IDS2017'yi kullandık [12]. Beş günlük bir ağ trafiği kaydı. İçinde hizmet engelleme, dağıtık hizmet engelleme, port tarama, kaba kuvvet parola denemesi, botnet ve web saldırıları var; her bağlantının da etiketi var."

GRAFİĞİ OKURKEN: Soldaki listeyi yukarıdan aşağı bir boru hattı gibi okuyun; her satır bir adım.

"2,83 milyon bağlantıyla başladık. Bunların 640 bininden fazlası birebir kopyaydı; attık. Ama bu tartışmalı bir karar, çünkü DDoS'un kalabalığı kısmen bu tekrarlardan geliyor. O yüzden kopyaları tutarak da denedik; sonuç değişmedi.

Sonra her bağlantı için ağ açısından anlamlı 22 özellik seçtik: ne kadar sürdüğü, kaç paket ve bayt gittiği, TCP bayrakları gibi. Port numarasını almadık. Çünkü 80 ile 443 sayı olarak yakın görünür ama bu bir şey ifade etmez.

Ölçekleme çok önemliydi. Bayt/saniye milyonlarla, bayrak sayısı birlerle ölçülüyor. Ölçeklemeseydik mesafeyi sadece bayt/saniye belirlerdi.

En önemli kural da şu: etiketleri DBSCAN'e hiç göstermedik. Etiketlere sadece en sonda 'ne kadar doğru bulduk' diye bakmak için kullandık. Güvenlikte makine öğrenmesi çalışmalarının sık düştüğü bir tuzak bu [14]."

HOCA SORARSA

- Neden bu 22 özellik? Zaman, hacim, hız, paket boyutu, bayraklar ve pencere boyutu; ağ mühendisliği açısından anlamlı gruplar.

- Neden bütün veri değil de örneklem? Milyonlarca bağlantı var ve DBSCAN en kötü durumda nokta sayısının karesiyle yavaşlıyor [10].

- Neden yüzde 5 saldırı? Kümelemeye dayalı tespit "saldırı azdır" varsayımına dayanıyor [5]; yani yönteme en uygun durumu seçtik. Veri setinin gerçek oranı yaklaşık yüzde 15; onu da ayrıca denedik ve sonuç daha da kötüleşti. Yüzde 1 ile yüzde 20 arasını da taradık.

- Infiltration nerede? Temiz veride yalnızca 36 akışı var; anlamlı bir örneklem kurmaya yetmediği için dışarıda bıraktık. 11 Heartbleed akışını DoS ailesine kattık.

- Neden her ailede aynı sayıda saldırı? Her aileyi görebilmek için. Doğal oranlı deneyde DoS ve DDoS baskın; sonuç yine aynı.

- Veri setindeki etiket hataları? Belgelenmiş hatalar var ve düzeltilmiş sürümler yayımlandı [13], [15]. Biz bize verilen özgün sürümü kullandık; bunu raporda sınırlılık olarak yazdık.

- Başka veri seti? Başka veri setleri de var. CIC-IDS2017'yi seçtik çünkü etiketli, güncel saldırı türleri içeriyor ve hataları literatürde belgelenmiş [13], [15].

GEÇİŞ: "Ve sorumuzun cevabı: yalnız kalan noktalar saldırı mı?"

---

## 4. Perde: Cevap

### Slayt 13: Saldırı azken yalnız kalıyor, çoğalınca kendi kalabalığını kuruyor

**Slayt üzerinde görünecek metin**
- *Üst etiket:* Cevap · yalnız noktalar saldırı mı?
- %4,2
- Yüzde 5 saldırı oranında gürültü sayılan saldırıların payı
- Koşullar: CIC-IDS2017 · 22 özellik · 20.000 akış · MinPts = 44 · menzil, uzaklıkların yüzde 95'lik dilimi · 5 tekrar ortalaması
- Saldırı çoğaldıkça yalnız olmaktan çıkıyor.

**Görsel / diyagram**
- Saldırı oranı yüzde 1'den 20'ye çıkarken saldırı türlerinin gürültü sayılan yüzdesi; oklarla işaretli: DDoS yüzde 1'de yüzde 66 gürültü, yüzde 5'te sıfıra iniyor

**Konuşmacı notları**

Sunan: Mücahit · yaklaşık 1,5 dakika · sunumun ana bulgusu

"İlk cevap: hayır, bu haliyle değil. Saldırı oranı yüzde 5 iken, beş tekrarın ortalamasında saldırıların sadece yüzde 4,2'si gürültü sayıldı. Gerisi normal trafikle aynı gruplarda kaldı."

GRAFİĞİ OKURKEN: Yatay eksen, örneklemde saldırıların oranı: yüzde 1, 5, 10, 20. Dikey eksen, o saldırı türünün kaçta kaçının gürültü sayıldığı. Kalın mavi ve turuncu çizgiler DoS ve DDoS. Önce sol üstteki oka bakın: saldırı oranı yüzde 1 iken DDoS'un yüzde 66'sı gürültü. Yani saldırı azken gerçekten yalnız kalıyor. Sonra ikinci oka bakın: oran yüzde 5'e çıkınca bu sayı sıfıra iniyor. Artık yeterince kalabalıklar, kendi gruplarını kuruyorlar. Alttaki düz çizgiler kaba kuvvet, botnet ve web saldırıları; onlar hiçbir oranda gürültü sayılmıyor.

DÜŞÜK SKORU NASIL AÇIKLARIZ:

"Bu ayarda tespit başarısı, yani F1 skoru, ortalama 0,057 çıktı. Bu algoritmanın bozulduğu anlamına gelmiyor. DBSCAN yapması gerekeni yaptı: kalabalığı grup, seyrek noktayı gürültü saydı. Sorun şu ki bu veride saldırılar seyrek değil. Yani düşük skor algoritmanın değil, 'yalnız nokta = saldırı' varsayımının başarısızlığı. Bu varsayım literatürde de var [5], [6]; biz sınırını gösterdik."

Koşulları mutlaka söyleyin: "Bu sonuç CIC-IDS2017, 22 özellik, 20.000 akışlık örneklem, MinPts 44 ve beş tekrarın ortalaması için geçerli."

HOCA SORARSA

- Neden çizgi grafik? Yatay eksen sıralı, saldırı oranı artıyor; eğilimi göstermek için çizgi en uygunu.

- Her nokta neyi gösteriyor? O orandaki beş tekrarın ortalamasını. Yüzde 1'de her aileden yalnızca 33 akış var; o yüzden oradaki sayılar tekrardan tekrara değişiyor (DDoS için yüzde 52 ile 73 arası). Eğilim ise her tekrarda aynı.

- Menzili nasıl seçtiniz? Gerçek veride dirsek yöntemi kararsızdı: beş tekrarın ikisinde her şeyi tek gruba koydu. Etiket kullanmayan ikinci bir kural tanımladık: uzaklıkların yüzde 95'lik dilimi. Bu kural her tekrarda neredeyse aynı menzili verdi. Ayrıntısı yedek slaytta.

- Gerçek saldırı oranında ne oluyor? Veri setinin kendi oranında (yüzde 15) duyarlılık 0,017'ye düşüyor. Kopyaları geri koysak da değişmiyor. Hiçbir kurguda F1 0,07'yi geçmedi.

- Ayarı değiştirseydiniz iyileşir miydi? Etiketlere bakarak seçtiğimiz en iyi ayarda bile F1 0,168 çıktı. Yani sorun ayar değil, varsayım.

GEÇİŞ: "Yani bu haliyle işe yaramıyor. Ama aynı fikri farklı kullanınca tablo değişiyor."

### Slayt 14: Normali temiz veriden öğrenince saldırılar göze batıyor

**Slayt üzerinde görünecek metin**
- *Üst etiket:* Cevap · o zaman ne işe yarar?
- Normal trafiği yalnızca Pazartesi'den öğrendik; en yakın kalabalığa uzak kalan bağlantıya anomali dedik.
- 0,780
- ROC-AUC (Receiver Operating Characteristic – Area Under the Curve · Alıcı İşletim Karakteristiği Eğrisi Altındaki Alan), 5 tekrar. Basit k-NN uzaklığı aynı sonucu veriyor; Isolation Forest 0,851 [16].
- Temiz bir normal haritaya uzaklık işe yarıyor; ama DBSCAN'e özgü değil.

**Görsel / diyagram**
- Pazartesi profiline göre anomali sayılan akışlar, beş tekrar ortalaması: PortScan yüzde 92,9, DDoS yüzde 90,3, DoS yüzde 86,2, BruteForce yüzde 52,2, Botnet yüzde 38,6, WebAttack yüzde 4,2; normal trafikte yanlış alarm yüzde 8,3

**Konuşmacı notları**

Sunan: Mücahit · yaklaşık 1,5 dakika

"İkinci sonuç daha umut verici. Bu sefer DBSCAN'i sadece Pazartesi'nin trafiğiyle çalıştırdık. Bu veri setinde Pazartesi günü hiç saldırı yok. Böylece temiz bir 'normal trafik haritası' çıkardık. Sonra diğer günlerdeki her bağlantıya sorduk: 'en yakın kalabalığa ne kadar uzaksın?' Menzilden uzaksa anomali dedik."

GRAFİĞİ OKURKEN: Her çubuk bir saldırı türü; çubuğun boyu, o türün kaçta kaçının yakalandığı. Çubuk ucundaki ince çizgi beş tekrar arasındaki oynamayı gösteriyor. Önce en üstteki gri çubuğa bakın: normal trafiğin yüzde 8,3'üne yanlış alarm verdik. Diğer çubukları bu bedelle birlikte okuyun. Sonra uzun çubuklara geçin: port tarama yüzde 93, DDoS yüzde 90, DoS yüzde 86. En alta bakın: web saldırıları yüzde 4.

"Web saldırıları neden bu kadar düşük? Çünkü bağlantı düzeyinde sıradan bir web isteğinden farkları yok; asıl fark paketin içeriğinde. Biz içeriğe bakmadık.

Başarıyı ROC-AUC ile ölçtük: 0,5 rastgele, 1 kusursuz. Bizim skor 0,780.

Burada dürüst olmamız gereken bir nokta var. Bu sonucun DBSCAN'den mi geldiğini sınamak için aynı veride dört başka yöntem daha denedik. Basit bir 'en yakın 43 komşuya uzaklık' skoru da 0,780 veriyor; aradaki fark istatistiksel olarak sıfır. Isolation Forest ise 0,851 ile daha iyi. Yani işe yarayan şey DBSCAN'in kendisi değil, 'temiz normal veriye uzaklık' fikri. DBSCAN'in buradaki katkısı, menzil sayesinde etiketsiz bir alarm eşiği vermesi."

HOCA SORARSA

- Neden çubuk grafik? Saldırı türleri birer kategori; sıralı yatay çubuk, kategorileri karşılaştırmanın en kolay okunan yolu.

- Neden ROC-AUC? Her bağlantıya bir uzaklık skoru veriyoruz. ROC-AUC tek bir eşik seçmeden bu skorun saldırıyı normalden ne kadar iyi ayırdığını ölçüyor.

- O zaman DBSCAN'i neden kullandınız? Ödevin sorusu DBSCAN'in gürültüsünün saldırı olup olmadığıydı. Cevabımız: tek başına hayır; temiz bir profille evet, ama o zaman basit yöntemlerden farkı kalmıyor. Bu da bir bulgu. Karşılaştırma grafiği yedek slaytta.

- Fark anlamlı mı? Beş tekrar ve 1000 kez yeniden örnekleme (bootstrap) ile güven aralığı hesapladık. DBSCAN, LOF'tan 0,018 daha iyi (aralık 0,013 ile 0,023); k-NN ile farkı sıfır; Isolation Forest'tan 0,071 geride.

- Yüzde 8,3 yanlış alarm çok değil mi? Gerçek bir ağ için fazla [7]. Bu yüzden tek başına bir alarm sistemi değil, analiste 'şunlara bak' diyen bir keşif aracı olarak görüyoruz.

- Pazartesi'nin temiz olduğunu nereden biliyorsunuz? Veri setini hazırlayanlar öyle tasarlamış [12]. Gerçek bir ağda temiz bir dönem bulmak ayrı bir sorun.

GEÇİŞ: "Bütün bunları tek cümleyle toparlayalım."

### Slayt 15: Yalnız kalan nokta her zaman saldırı değil.

**Slayt üzerinde görünecek metin**
- *Üst etiket:* Cevap
- **Ne öğrendik?**
- Saldırı azken yalnız kalıyor, çoğalınca kalabalık kuruyor. Temiz bir normal haritaya uzaklıkla DDoS ve port tarama büyük ölçüde yakalanıyor.
- **Nerede zorlandık?**
- Menzil seçmek zor; o uzaklık skoru DBSCAN'e özgü değil, k-NN aynısını veriyor; web saldırıları görünmüyor; veride etiket hataları var [13], [15].
- **Sırada ne var?**
- HDBSCAN [9], düzeltilmiş veri sürümü, paket içeriğinden özellikler, başka ağlarda deneme.
- Bu sonuçlar CIC-IDS2017, 22 bağlantı özelliği, 20.000 akışlık örneklemler, MinPts = 44 ve beş tekrar için geçerlidir. Teşekkürler; sorularınızı bekliyoruz.

**Görsel / diyagram**
- Görsel yok: tipografi, ince çizgiler ve boşlukla kurulmuş metin sahnesi.

**Konuşmacı notları**

Sunan: Zeynep ana cümleyi, Mücahit son kısmı söyler · yaklaşık 1 dakika

Zeynep: "Bütün sunumu tek cümleye indirirsek: yalnız kalan nokta her zaman saldırı değil.

Ne öğrendik? Saldırı azken gerçekten yalnız kalıyor; çoğalınca kendi kalabalığını kuruyor ve gözden kayboluyor. Ama normal trafiği temiz bir günden öğrenirsek DDoS ve port taramanın büyük kısmını yakalayabiliyoruz."

Mücahit: "Nerede zorlandık? Gerçek veride menzil seçmek zordu. O temiz-harita skoru da DBSCAN'e özgü çıkmadı: basit bir k-NN uzaklığı aynı sonucu veriyor. Web saldırıları bağlantı düzeyinde normal trafikten ayrılmıyor. Veri setinde belgelenmiş etiket hataları da var [13], [15]. Bu sonuçlar bizim veri setimiz ve ayarlarımız için geçerli; başka bir ağda farklı çıkabilir.

Sırada ne var? Menzil seçmeyi gerektirmeyen HDBSCAN [9], düzeltilmiş veri sürümüyle tekrar, paket içeriğinden çıkarılan özellikler ve başka ağlarda deneme.

Teşekkürler. İsterseniz kodumuzu kısaca canlı gösterebiliriz; sorularınızı da bekliyoruz."

Demo sırası (notebooks/demo.ipynb): tek bir bölge sorgusu → adım adım yayılma → k-mesafe ve dirsek → menzili 0,05 / dirsek / 0,30 yapıp sonucu gösterme → hazır kütüphaneyle aynı sonuç.

### Slayt 16: Kaynakça (1/2)

**Slayt üzerinde görünecek metin**
- [1] M. Ester, H.-P. Kriegel, J. Sander, and X. Xu, "A density-based algorithm for discovering clusters in large spatial databases with noise," in Proc. 2nd Int. Conf. Knowledge Discovery and Data Mining (KDD-96), Portland, OR, USA: AAAI Press, 1996, pp. 226–231.
- [2] J. Sander, M. Ester, H.-P. Kriegel, and X. Xu, "Density-based clustering in spatial databases: The algorithm GDBSCAN and its applications," Data Min. Knowl. Discov., vol. 2, no. 2, pp. 169–194, 1998, doi: 10.1023/A:1009745219419.
- [3] M. Ankerst, M. M. Breunig, H.-P. Kriegel, and J. Sander, "OPTICS: Ordering points to identify the clustering structure," in Proc. ACM SIGMOD, 1999, pp. 49–60, doi: 10.1145/304182.304187.
- [4] M. M. Breunig, H.-P. Kriegel, R. T. Ng, and J. Sander, "LOF: Identifying density-based local outliers," in Proc. ACM SIGMOD, 2000, pp. 93–104, doi: 10.1145/342009.335388.
- [5] E. Eskin, A. Arnold, M. Prerau, L. Portnoy, and S. Stolfo, "A geometric framework for unsupervised anomaly detection," in Applications of Data Mining in Computer Security, Springer, 2002, pp. 77–101, doi: 10.1007/978-1-4615-0953-0_4.
- [6] V. Chandola, A. Banerjee, and V. Kumar, "Anomaly detection: A survey," ACM Comput. Surv., vol. 41, no. 3, Art. 15, 2009, doi: 10.1145/1541880.1541882.
- [7] R. Sommer and V. Paxson, "Outside the closed world: On using machine learning for network intrusion detection," in Proc. IEEE Symp. Security and Privacy, 2010, pp. 305–316, doi: 10.1109/SP.2010.25.
- [8] F. Pedregosa et al., "Scikit-learn: Machine learning in Python," J. Mach. Learn. Res., vol. 12, pp. 2825–2830, 2011.
- [9] R. J. G. B. Campello, D. Moulavi, and J. Sander, "Density-based clustering based on hierarchical density estimates," in Proc. PAKDD, LNAI 7819, 2013, pp. 160–172, doi: 10.1007/978-3-642-37456-2_14.

**Görsel / diyagram**
- Görsel yok: tipografi, ince çizgiler ve boşlukla kurulmuş metin sahnesi.

**Konuşmacı notları**

Gösterilmesi yeterli, okunmaz. Numaralar rapordaki IEEE kaynakçasıyla aynı. Soru gelirse: "Kaynakların hepsini yayıncı sayfası, dblp veya makalenin kendi PDF'i üzerinden tek tek doğruladık."

### Slayt 17: Kaynakça (2/2)

**Slayt üzerinde görünecek metin**
- [10] J. Gan and Y. Tao, "DBSCAN revisited: Mis-claim, un-fixability, and approximation," in Proc. ACM SIGMOD, 2015, doi: 10.1145/2723372.2737792.
- [11] E. Schubert, J. Sander, M. Ester, H.-P. Kriegel, and X. Xu, "DBSCAN revisited, revisited: Why and how you should (still) use DBSCAN," ACM Trans. Database Syst., vol. 42, no. 3, Art. 19, 2017, doi: 10.1145/3068335.
- [12] I. Sharafaldin, A. H. Lashkari, and A. A. Ghorbani, "Toward generating a new intrusion detection dataset and intrusion traffic characterization," in Proc. 4th Int. Conf. Information Systems Security and Privacy (ICISSP), 2018, pp. 108–116, doi: 10.5220/0006639801080116.
- [13] G. Engelen, V. Rimmer, and W. Joosen, "Troubleshooting an intrusion detection dataset: The CICIDS2017 case study," in Proc. IEEE Security and Privacy Workshops (SPW), 2021, pp. 7–12, doi: 10.1109/SPW53761.2021.00009.
- [14] D. Arp et al., "Dos and don'ts of machine learning in computer security," in Proc. 31st USENIX Security Symp., 2022.
- [15] M. Lanvin, P.-F. Gimenez, Y. Han, F. Majorczyk, L. Mé, and E. Totel, "Errors in the CICIDS2017 dataset and the significant differences in detection performances it makes," in Proc. CRiSIS 2022, LNCS 13857, 2023, pp. 18–33, doi: 10.1007/978-3-031-31108-6_2.
- [16] F. T. Liu, K. M. Ting, and Z.-H. Zhou, "Isolation forest," in Proc. 8th IEEE Int. Conf. Data Mining (ICDM), 2008, pp. 413–422, doi: 10.1109/ICDM.2008.17.
- [17] M. Najafimehr, S. Zarifzadeh, and S. Mostafavi, "A hybrid machine learning approach for detecting unprecedented DDoS attacks," J. Supercomput., vol. 78, no. 6, pp. 8106–8136, 2022, doi: 10.1007/s11227-021-04253-x.
- [18] P. Kaliyaperumal, S. Periyasamy, M. Thirumalaisamy, B. Balusamy, and F. Benedetto, "A novel hybrid unsupervised learning approach for enhanced cybersecurity in the IoT," Future Internet, vol. 16, no. 7, Art. 253, 2024, doi: 10.3390/fi16070253.

**Görsel / diyagram**
- Görsel yok: tipografi, ince çizgiler ve boşlukla kurulmuş metin sahnesi.

**Konuşmacı notları**

Gösterilmesi yeterli, okunmaz.

---

## Yedek slaytlar (yalnızca soru gelirse)

### Yedek 1: Her grafiği neden seçtik, yerine ne olabilirdi?

**Slayt üzerinde görünecek metin**
- *Üst etiket:* Yedek · grafik soruları
- Grafik | Neden bu? | Yerine ne olabilirdi?
- K-Means ve DBSCAN yan yana | Aynı veride fark tek bakışta görülüyor | Yalnızca bir başarı tablosu
- k-mesafe eğrisi | Etiket gerektirmeden menzil seçiliyor [1] | OPTICS grafiği [3], HDBSCAN [9]
- Çekirdek, sınır, gürültü | Hatanın nerede olduğu görülüyor | Doğru-yanlış tablosu
- Dört ayar paneli | Üç durum aynı ölçekte | Menzil ve MinPts ısı haritası
- Saldırı oranı çizgisi | Sıralı eksende eğilim görülüyor | F1 tablosu (raporda)
- Tespit oranı çubukları | Türler arası fark ve yanlış alarm birlikte | ROC eğrisi (kod deposunda)
- Beş skor karşılaştırması | DBSCAN'in katkısı tek bakışta | Güven aralığı tablosu

**Görsel / diyagram**
- Görsel yok: tipografi, ince çizgiler ve boşlukla kurulmuş metin sahnesi.

**Konuşmacı notları**

YEDEK · Hoca bir grafik için "neden bunu seçtiniz, başka ne olabilirdi?" diye sorarsa bu slayta gelin. Her grafiğin ayrıntılı cevabı kendi slaytının notunda, "HOCA SORARSA" başlığı altında.

Bu kalıpla cevap verin:

"Bu grafiği seçtik, çünkü ... gösteriyor. Yerine ... kullanabilirdik; ama o ... göstermezdi. Bu grafiğin bize söylediği tek şey şu: ..."

Örnek: "Saldırı oranı grafiğini çizgi olarak seçtik, çünkü yatay eksen sıralı ve eğilimi görmek istiyoruz. Yerine bir F1 tablosu koyabilirdik; ama tablo saldırı türleri arasındaki farkı göstermezdi. Bu grafiğin söylediği tek şey şu: saldırı çoğaldıkça yalnız olmaktan çıkıyor."

### Yedek 2: Komşuluktan gruba: tanımlar [1]

**Slayt üzerinde görünecek metin**
- *Üst etiket:* Yedek · formüller
- N_ε(p) = { q ∈ D : d(p, q) ≤ ε }
- p çekirdek ⇔ |N_ε(p)| ≥ MinPts
- d(x, y) = ( Σ_j |x_j − y_j|^p )^1/p
- **Doğrudan ulaşılabilir**
- q, p'nin menzilinde ve p çekirdek · tek yönlü
- **Bağlantılı**
- İkisine de aynı çekirdekten ulaşılabiliyor · iki yönlü
- **Grup**
- Ulaşılabilen herkes içeride, herkes birbirine bağlı

**Görsel / diyagram**
- Görsel yok: tipografi, ince çizgiler ve boşlukla kurulmuş metin sahnesi.

**Konuşmacı notları**

YEDEK · "Formülleri gösterir misiniz?" sorusunda açılır. Sunan: Mücahit.

"Birinci satır menzil: p noktasına ε'dan yakın olan bütün noktalar. Noktanın kendisi de bu kümeye giriyor, çünkü kendisine uzaklığı sıfır.

İkinci satır çekirdek tanımı: menzildeki nokta sayısı MinPts'e ulaşıyorsa çekirdek.

Üçüncü satır kullandığımız uzaklık. p ikiyse bildiğimiz düz çizgi uzaklığı, yani Öklid.

Alttaki üç kavram bir zincir gibi: bir çekirdekten menzilindeki noktaya 'ulaşılabilir' diyoruz. Bu tek yönlü, çünkü kenardaki noktadan başka yere ulaşılamıyor. Bu yüzden grubu iki yönlü bir kavramla, 'bağlantılılık' ile tanımlıyoruz: iki noktaya aynı çekirdekten ulaşılabiliyorsa bağlantılılar."

### Yedek 3: Kayıp fonksiyonu yok: gruplar bir ağın bağlı parçaları

**Slayt üzerinde görünecek metin**
- *Üst etiket:* Yedek · "kayıp fonksiyonu nedir?"
- G_ε = (C, E), E = { (p, q) ∈ C × C : d(p, q) ≤ ε }
- **Grup sayısı bir çıktı**
- Kaç bağlı parça varsa o kadar grup
- **Tek bir cevap**
- Çekirdek ve gürültü her seferinde aynı
- **Sıraya bağlı**
- Yalnızca iki gruba yakın kenar noktalar
- çekirdek ⇔ f̂_ε(x) = |N_ε(x)| / (n·V_d·ε^d) ≥ λ = MinPts / (n·V_d·ε^d)

**Görsel / diyagram**
- Görsel yok: tipografi, ince çizgiler ve boşlukla kurulmuş metin sahnesi.

**Konuşmacı notları**

YEDEK · "Kayıp fonksiyonu ya da amaç fonksiyonu nedir?" veya "DBSCAN neden grup sayısı istemez?" sorusunda açılır. Sunan: Mücahit.

"DBSCAN, K-Means gibi bir hatayı küçültmeye çalışmıyor. Türev de yok, tekrar eden güncelleme de yok. Şöyle düşünün: çekirdek noktaları birer kişi, menzil içindeki çekirdek çiftlerini de arkadaşlık bağı sayıyoruz. Gruplar, bu arkadaşlık ağının birbirine bağlı parçaları; kenar noktalar da sonradan en yakın gruba ekleniyor.

Buradan üç şey çıkıyor. Grup sayısı bizim verdiğimiz bir şey değil, ağdaki parça sayısı. Çekirdek ve gürültü her çalıştırmada aynı; bizim kodumuzla hazır kütüphanenin aynı sonucu vermesinin sebebi bu. Sadece iki gruba birden yakın olan kenar noktaların hangi gruba gideceği, noktaları hangi sırayla işlediğimize bağlı.

En alttaki satır olasılık tarafı: çekirdek olmak, yoğunluk tahmininin belli bir eşiği geçmesi demek. Tek bir eşik seçtiğimiz için farklı yoğunluktaki grupları aynı anda yakalayamıyoruz. HDBSCAN bütün eşiklere birlikte bakıyor."

### Yedek 4: Kendi yazdığımız kod hazır kütüphaneyle aynı sonucu veriyor

**Slayt üzerinde görünecek metin**
- *Üst etiket:* Yedek · kodu nasıl doğruladık?
- 120 / 120
- ayarda çekirdek ve gürültü aynı [8]
- n²
- nokta sayısı ikiye katlanınca süre dörde katlanıyor
- ~8 kat
- hazır kütüphane daha hızlı (4.000 noktada)
- En kötü durumda yavaş [10], iyi bir menzille pratikte yeterince hızlı [11].
- KD-ağacı: k-dimensional tree · k-boyutlu ağaç. BFS: Breadth-First Search · Genişlik Öncelikli Arama. Gerçek CIC-IDS2017 verisinde de 3.000 akışta sonuçlar aynı çıktı.

**Görsel / diyagram**
- Görsel yok: tipografi, ince çizgiler ve boşlukla kurulmuş metin sahnesi.

**Konuşmacı notları**

YEDEK · "Kodunuzu nasıl doğruladınız?" veya "Karmaşıklığı nedir?" sorusunda açılır. Sunan: Mücahit.

"Kendi kodumuzu hazır scikit-learn kütüphanesiyle karşılaştırdık [8]. İki veri seti, altı farklı MinPts ve on farklı menzil; toplam 120 ayarın hepsinde çekirdek ve gürültü noktaları birebir aynı çıktı. Bu tesadüf değil, teorinin söylediği şey: bu ikisi her seferinde aynı çıkmak zorunda.

Hız tarafında: her nokta bir kez sorgulanıyor ve her sorgu bütün veriye bakıyor. Nokta sayısı ikiye katlanınca süre kabaca dörde katlanıyor. Hazır kütüphane noktaları bir ağaç yapısında, KD-ağacında tuttuğu için 4.000 noktada yaklaşık sekiz kat daha hızlı. Grubu yayarken kullandığımız yöntem genişlik öncelikli arama, yani önce en yakın komşular.

Literatür tarafında: Gan ve Tao en kötü durumda algoritmanın yavaş olduğunu gösterdi [10]; orijinal yazarlar iyi bir menzille pratikte yeterince hızlı olduğunu savundu [11].

Kütüphanenin bize söylemediği tercihler de var: MinPts'e noktanın kendisini de sayıyor, bizim kodumuz da öyle. Bütün komşulukları önce hesaplayıp bellekte tutuyor; menzil büyüyünce bellek doluyor. Bunu gerçek veride yaşadık."

### Yedek 5: Gerçek veride dirsek kararsız; etiketsiz iki kural denedik

**Slayt üzerinde görünecek metin**
- *Üst etiket:* Yedek · menzil seçimi ve veri sızıntısı
- **Dirsek kuralı**
- Menzil tekrardan tekrara 1,06 ile 1,63 arası; 5 tekrarın 2'sinde her şey tek grupta [11]
- **Yüzde 95 kuralı**
- Menzil 1,37 ± 0,04: "en fazla %5 anomali var" varsayımı
- Etiketlere bakarak seçilen en iyi ayarda bile F1 = 0,168 (tekrar 42).

**Görsel / diyagram**
- CIC-IDS2017 örnekleminde (tekrar 42) sıralı 43-mesafe grafiği, log ölçek: eğri belirgin dirsek olmadan yükseliyor; dirsek ε 1,63, yüzde 95 kuralı ε 1,42

**Konuşmacı notları**

YEDEK · "Menzili nasıl seçtiniz?" veya "Bu veri sızıntısı değil mi?" sorusunda açılır. Sunan: Mücahit.

GRAFİĞİ OKURKEN: Bu, yapay veride gördüğümüz k-mesafe eğrisinin gerçek veri hali; bir tekrarın örneği. Dikey eksen logaritmik. Hilallerdeki gibi keskin bir kırılma arayın; yok. Eğri baştan sona neredeyse düzgün yükseliyor. Kırmızı kesikli çizgi dirsek kuralının, turuncu noktalı çizgi yüzde 95 kuralının seçtiği menzil.

"Yirmi iki boyutlu veride uzaklıklar birbirine benziyor; bu yüzden net bir dirsek çıkmıyor. Dirsek kuralı her tekrarda farklı bir menzil seçti: 1,06 ile 1,63 arası. Beş tekrarın ikisinde bağlantıların yüzde 98'inden fazlasını tek gruba koydu. Literatürde bu, ayarın kötü seçildiğinin işareti sayılıyor [11].

Bu yüzden ikinci bir kural tanımladık: menzil, uzaklıkların yüzde 95'lik dilimi. Bu şu demek: 'bağlantıların en fazla yüzde 5'i anomali olabilir.' Bu kural tek tek bağlantıların etiketine bakmıyor; sadece genel bir oran varsayıyor. O yüzden veri sızıntısı değil. Üstelik çok daha kararlı: her tekrarda menzil 1,33 ile 1,42 arasında.

Etiketlere bakarak en iyi ayarı seçseydik ne olurdu? F1 yine 0,168'de kaldı. Bu ayar gerçekte seçilemez, çünkü etiket görüyor. Ama şunu gösteriyor: sorun menzil değil, 'yalnız nokta = saldırı' varsayımının kendisi."

### Yedek 6: Aynı veride beş skor: DBSCAN, k-NN ile aynı

**Slayt üzerinde görünecek metin**
- *Üst etiket:* Yedek · DBSCAN bir şey katıyor mu?
- **LOF'a göre**
- +0,018 (güven aralığı 0,013 ile 0,023) [4]
- **43. komşuya uzaklığa göre**
- −0,001 (aralık −0,002 ile 0,001): fark yok
- **Isolation Forest'a göre**
- −0,071 (aralık −0,081 ile −0,061) [16]
- 5 tekrar · 1000 kez yeniden örnekleme (bootstrap) · test kümesinde %5 saldırı

**Görsel / diyagram**
- Pazartesi profiline göre ROC-AUC, beş tekrar: Isolation Forest 0,851; 43. komşu 0,780; DBSCAN çekirdeği 0,780; en yakın nokta 0,766; LOF 0,762

**Konuşmacı notları**

YEDEK · "DBSCAN olmadan da olur muydu?", "Başka yöntemlerle karşılaştırdınız mı?" veya "Fark anlamlı mı?" sorusunda açılır. Sunan: Mücahit.

GRAFİĞİ OKURKEN: Her çubuk bir yöntemin ROC-AUC'si; 0,5 rastgele tahmin. Mavi çubuk bizim DBSCAN skorumuz, griler karşılaştırma. Uçtaki ince çizgi beş tekrar arasındaki oynama. Önce mavi çubuğa, sonra hemen üstündeki "43. komşu" çubuğuna bakın: neredeyse aynı boyda. Sonra en üste bakın: Isolation Forest belirgin şekilde önde.

"Neden DBSCAN ile k-NN aynı çıkıyor? Pazartesi verisinin yüzde 92'si çekirdek nokta. Yani 'en yakın çekirdeğe uzaklık' pratikte 'en yakın komşulara uzaklık' ile aynı şey. DBSCAN'in bu iş için kattığı tek şey, menzil sayesinde etiketsiz bir alarm eşiği.

Farkların anlamlı olup olmadığını eşleştirilmiş bootstrap ile sınadık: her tekrarın test kümesini 1000 kez yeniden örnekleyip farkı her seferinde hesapladık. Aralık sıfırı içermiyorsa fark gerçek. LOF'a karşı küçük ama gerçek bir üstünlük var; k-NN ile fark yok; Isolation Forest daha iyi.

Bir not: PR-AUC'de, yani nadir saldırıları ne kadar iyi sıraladığında, en iyisi en basit yöntem: en yakın noktaya uzaklık (0,27). Diğerleri 0,17 ile 0,20 arasında."

### Yedek 7: Ölçekleme ve kopya kayıtlar sonucu değiştiriyor mu?

**Slayt üzerinde görünecek metin**
- *Üst etiket:* Yedek · veri hazırlığı
- Ön işleme (yüzde 95 kuralı) | F1
- Log + RobustScaler (ana hat) | 0,057
- Log + StandardScaler | 0,123
- StandardScaler, log yok | 0,099
- RobustScaler, log yok | Bellek sınırı
- Kopyalar · saldırı oranı | F1
- Silindi · %5 | 0,057
- Silindi · doğal (%15) | 0,031
- Korundu · %5 | 0,052
- Korundu · doğal (%20) | 0,027
- 5 tekrar ortalaması. Ham veride 158.930 port tarama bağlantısı, kopyalar silinince 1.955.

**Görsel / diyagram**
- Görsel yok: tipografi, ince çizgiler ve boşlukla kurulmuş metin sahnesi.

**Konuşmacı notları**

YEDEK · "Neden log dönüşümü?", "Neden bu ölçekleyici?", "Kopyaları neden sildiniz?" veya "Gerçek oranda ne oluyor?" sorusunda açılır. Sunan: Mücahit.

TABLOLARI OKURKEN: Soldaki tabloda her satır farklı bir ön işleme, sağdakinde farklı bir veri kurgusu; sütun F1. İki tablodaki en yüksek F1 bile 0,12'nin altında.

"DBSCAN uzaklığa baktığı için verinin ölçeği sonucu doğrudan değiştiriyor. Bağlantı verilerinde birkaç bağlantı çok büyük değerler üretiyor. Önce log alarak bu uçları bastırdık, sonra ölçekledik. RobustScaler'ı aykırı değerlere dayanıklı olduğu için baştan seçmiştik. StandardScaler F1'i yaklaşık iki katına çıkardı; ama ana hattı bu sonuca göre değiştirmedik, çünkü o zaman etiketlere bakarak model seçmiş olurduk. Her iki durumda da F1 düşük; asıl sorun ölçekleme değil varsayım.

Sağ tablo kopyalarla ilgili. Port tarama bağlantılarının neredeyse hepsi birebir aynı kaydın kopyasıydı: 158.930'dan 1.955'e indi. Kopyaları sildik, ama 'DDoS'un kalabalığı zaten tekrardan gelir' itirazı haklı olabilir. O yüzden kopyaları koruyarak da denedik: sonuç değişmedi. Veri setinin gerçek saldırı oranında ise F1 daha da düştü, çünkü saldırılar kalabalıklaştıkça gruplara karışıyor."
