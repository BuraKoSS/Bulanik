# Sunum Öncesi Bilgi Kartı ve Konuşmacı Metni

**Proje:** Mamdani Bulanık Mantık Sistemi ile Şarap Kalitesi Değerlendirmesi  
**Hedef Süre:** 8–10 dakika (Sunum: 7 dk + Canlı Demo: 2 dk + Kapanış: 1 dk)

---

## 1. Tek Nefeste Proje Özeti (30 Saniye)

> “Bu projede şarap kalitesini insan tadımcıların öznel değerlendirmesine bağlı kalmadan, laboratuvarda nesnel olarak ölçülebilen dört temel kimyasal özellikten — **alkol oranı, uçucu asitlik, pH ve yoğunluktan** — tahmin eden bir **Mamdani Bulanık Mantık Sistemi** tasarladık. UCI Wine Quality veri setindeki **6.497 gerçek şarap örneği** üzerinde test ettiğimiz sistem, **30 şeffaf EĞER–İSE kuralı** ve **Ağırlık Merkezi (Centroid)** durulaştırması kullanarak 0–10 arası keskin bir kalite puanı üretiyor. Hiçbir makine öğrenmesi eğitimi yapmadan, yalnızca uzman kurallarıyla kırmızı şaraplarda **±1 puan toleransında %78,3 doğruluk** ve **%100 kural kapsaması** elde ettik.”

---

## 2. Akılda Kalması Gereken 6 Kritik Sayı

| Parametre | Değer | Neden Önemli? |
| :--- | :---: | :--- |
| **Veri Seti Boyutu** | **6.497 örnek** (1.599 Kırmızı + 4.898 Beyaz) | UCI Portekiz *Vinho Verde* (Cortez vd., 2009) |
| **Girdi / Çıktı Yapısı** | **4 Girdi** (3'er küme) → **1 Çıktı** (4 küme) | Düşük / Orta / Yüksek → Düşük / Orta / İyi / Çok İyi |
| **Kural Sayısı & Kapsama** | **30 Kural** · **%100 Kapsama** | 27 tam kombinasyon (3³) + 3 pH denge kuralı; ölü bölge yok |
| **Kırmızı Şarap Performansı** | **MAE 0,711** · **T ≤ 1,0: %78,3** · **r = 0,484** | Tekil en güçlü özellik alkolü (r = 0,476) geride bırakıyor |
| **Birleşik Veri Seti** | **MAE 0,912** · **T ≤ 1,0: %66,8** · **4-Sınıf: %58,5** | Eğitim parametresi olmadan tüm 6.497 örnekte tutarlı sonuç |
| **4 Senaryo Çıktısı** | **3,90** / **5,56** / **6,80** / **8,56** | Düşük, Orta, İyi ve Çok İyi sınıflarını net biçimde ayırıyor |

---

## 3. Slayt Slayt Konuşmacı Metni

### Slayt 1 — Kapak `[~30 sn]`
“Merhaba hocalarım ve arkadaşlar. Bugün sizlere **Mamdani Bulanık Mantık Sistemi ile Şarap Kalitesi Değerlendirmesi** başlıklı projemizi sunacağım. Çalışmamızda UCI Makine Öğrenmesi Deposu’ndaki gerçek şarap verilerini kullanarak, kimyasal ölçümlerden hem sayısal hem de açıklanabilir kalite puanı üreten bir karar destek sistemi geliştirdik.”

### Slayt 2 — Problem ve Motivasyon `[~45 sn]`
“Şarap kalitesi geleneksel olarak uzman tadımcılar tarafından puanlanır; ancak bu süreç maliyetli, zaman alıcı ve kişiden kişiye değişebilen öznel bir değerlendirmedir. Öte yandan laboratuvarda kimyasal testler çok hızlı ve nesnel yapılabiliyor. Peki neden klasik `if-else` veya sadece kara kutu makine öğrenmesi yerine bulanık mantık? Çünkü kimyasal değerlerle tat kalitesi arasında keskin bir sınır yok — alkolün %11,4 olmasıyla %11,6 olması arasında keskin bir uçurum olmamalı. Mamdani bulanık mantık hem bu yumuşak geçişi sağlıyor hem de üreticiye *‘bu şarap neden 6,8 aldı?’* sorusunun cevabını doğrudan okunabilir kurallarla verebiliyor.”

### Slayt 3 — UCI Veri Seti Analizi `[~50 sn]`
“Veri setimiz Portekiz’in *Vinho Verde* şaraplarına ait 1.599 kırmızı ve 4.898 beyaz olmak üzere toplam 6.497 örnek içeriyor. Eksik veri yok; kalite puanları en az üç uzmanın medyan değerlendirmesiyle 3 ile 9 arasında dağılıyor. Korelasyon analizimiz kaliteyi en çok artıran değişkenin **alkol oranı (r = +0,444)**, en çok düşürenlerin ise **yoğunluk (−0,306)** ve sirkeleşmeye yol açan **uçucu asitlik (−0,266; kırmızıda −0,391)** olduğunu gösterdi. Buna şarabın mikrobiyolojik dengesini belirleyen **pH değerini** ekleyerek dört temel girdimizi seçtik.”

### Slayt 4 — Mamdani Mimari Akışı `[~50 sn]`
“Sistemimiz klasik dört aşamalı Mamdani mimarisini izliyor. Birinci adımda dört keskin kimyasal değeri yamuk ve üçgen üyelik fonksiyonlarıyla 0 ile 1 arasında üyelik derecelerine dönüştürüyoruz. İkinci adımda 30 kuralımızı değerlendirip VE bağlaçları için **MIN** operatörüyle her kuralın tetiklenme gücünü (α) buluyoruz. Üçüncü adımda çıktı kümelerini bu yükseklikten kesip **MAX** operatörüyle tek bir bileşik alan altında topluyoruz. Son adımda ise 401 noktalı sayısal integrasyonla bu alanın **Ağırlık Merkezini (Centroid)** hesaplayıp 0–10 arası tek bir kalite puanına ulaşıyoruz.”

### Slayt 5 — Girdi Üyelik Fonksiyonları `[~45 sn]`
“Üyelik fonksiyonlarımızı rastgele değil, veri setinin çeyreklik dağılımına (Q25, medyan, Q75) ve önoloji literatürüne göre konumlandırdık. Uç değerlerde plato oluşturmak için yamuk, orta bantta ise üçgen fonksiyonlar kullandık. Komşu kümelerin %25–%40 oranında örtüşmesi, karar yüzeyinde ani sıçramaları önleyerek yumuşak geçiş sağlıyor.”

### Slayt 6 — Çıktı Kümeleri ve 30 Kural `[~50 sn]`
“Çıktımız olan şarap kalitesini 0–10 aralığında **Düşük, Orta, İyi ve Çok İyi** olmak üzere dört bulanık kümeye ayırdık. Kural tabanında iki katmanlı bir strateji izledik: En etkin üç girdi (Alkol, Uçucu Asitlik, Yoğunluk) için $3^3 = 27$ kombinasyonun tamamını yazdık — bu sayede veri setindeki hiçbir örnek kuralsız kalmıyor, **%100 kapsama** garanti altına alınıyor. Üzerine ideal pH dengesini ve yüksek pH bozulma riskini yansıtan 3 uzman kuralı ekleyerek toplam 30 şeffaf kurala ulaştık.”

### Slayt 7 — Adım Adım Çalışma Örneği `[~45 sn]`
“Sistemin iç işleyişini somut bir örnekle görelim: Alkolü %10,9, uçucu asitliği 0,25, pH’ı 3,18 ve yoğunluğu 0,9924 olan dengeli bir beyaz şarap girdiğinde, bu değerler aynı anda iki kuralı — K29’u 0,73 ve K10’u 0,69 gücüyle — tetikliyor. Her iki kural da ‘İyi’ kümesini kesiyor ve ağırlık merkezi hesaplandığında sonuç **6,80 / 10 (İyi)** olarak çıkıyor.”

### Slayt 8 — Deneysel Bulgular `[~60 sn]`
“Hiçbir denetimli eğitim yapmadan tüm 6.497 gerçek örnekte modelimizi test ettik. Özellikle kırmızı şarapta **0,711 MAE**, **±1,0 toleransında %78,3 doğruluk**, **4-sınıf sınıflandırmada %68,9 doğruluk** ve **r = 0,484** Pearson korelasyonu elde ettik. Dikkat çekici nokta şu: 0,484’lük korelasyon, veri setindeki tek başına en güçlü özellik olan alkolün (0,476) korelasyonundan daha yüksek; yani bulanık kurallarımız çoklu etkileşimi gerçekten yakalıyor. Birleşik veri setinde ise 0,912 MAE ve ±1,0 toleransında %66,8 doğruluk sağlandı.”

### Slayt 9 — Senaryolar ve Monotonluk `[~40 sn]`
“Dört uç ve ara senaryoda sistem Kusurlu Kırmızıya **3,90 (Düşük)**, Standart Sofra Şarabına **5,56 (Orta)**, Dengeli Beyaza **6,80 (İyi)** ve Rezerv Şaraba **8,56 (Çok İyi)** puan verdi. Ayrıca kırmızı şarapta gerçek uzman puanı 3’ten 8’e çıktıkça Mamdani tahmin ortalamasının da 4,41’den 6,75’e kesintisiz yükseldiğini, yani modelin sıralama (monotonluk) açısından son derece tutarlı olduğunu doğruladık.”

### Slayt 10 — Canlı Demo Geçişi `[~2 dk — Demo Gösterimi]`
“Şimdi teoriyi canlı olarak görmek için geliştirdiğimiz etkileşimli web demosuna geçelim.” *(Demo akışı aşağıda!)*

### Slayt 11 — Sonuç ve Gelecek Çalışmalar `[~45 sn]`
“Özetle, yalnızca 4 fizikokimyasal özellik ve 30 okunabilir kural ile sıfır eğitim maliyetinde açıklanabilir, kararlı ve gerçek verilerle doğrulanmış bir kalite değerlendirme sistemi kurduk. İleriki çalışmalarda kırmızı ve beyaz şaraplar için ayrı üyelik fonksiyonları kalibre ederek, kırmızıda öne çıkan sülfat özelliğini ekleyerek ve Genetik Algoritma / ANFIS hibrit optimizasyonuyla tahmin keskinliğini daha da yukarı çekmeyi hedefliyoruz. Dinlediğiniz için teşekkür ederim, sorularınızı alabilirim.”

---

## 4. Canlı Demo Gösterim Planı (2 Dakika)

`mamdani_demo.html` ekranını açtığınızda sırasıyla şu 4 hareketi yapın:

1. **Başlangıç (`İyi Örnek`):** *“Şu an dengeli bir şarap profilindeyiz. Sol alttaki 4 küçük grafikte dikey kesikli çizgi anlık ölçümlerin hangi bulanık kümelere düştüğünü, sağda ise birleşmiş mor alan ve Ağırlık Merkezi (6,80) çizgisini görüyorsunuz.”*
2. **Duyarlılık Testi (Uçucu Asitlik Kaydırıcısı):** Uçucu asitlik kaydırıcısını yavaşça `0.25`'ten `0.95`'e çekin. *“Bakın, diğer her şey aynı kalsa bile şarapta sirkeleşmeyi gösteren uçucu asitlik arttığında kurallar yumuşak biçimde değişiyor ve kalite puanı 6,80’den 4 bandına düşüyor.”*
3. **Rezerv Profil (`Çok İyi Örnek` butonu):** Tek tıkla `Çok İyi Örnek` butonuna basın. *“Yüksek alkol (%12,9), düşük uçucu asitlik (0,20) ve ideal pH (3,22) birleştiğinde K01 ve K28 kuralları devreye giriyor ve puan 8,56 oluyor.”*
4. **Gerçek UCI Testi (`Rastgele UCI Şarabı` butonu):** 2–3 kez tıklayın. *“Burada doğrudan UCI CSV dosyasından alınan gerçek şarap kayıtlarını test ediyoruz. Üst şeritte insan tadımcının verdiği gerçek puan ile bizim Mamdani çıktımız arasındaki farkı anlık karşılaştırabiliyoruz.”*

---

## 5. Jüri / Hoca Soru-Cevap Kalkanı

> [!TIP]
> **S1: Neden Mamdani seçtiniz, Takagi-Sugeno (TSK) neden kullanmadınız?**  
> **Cevap:** Mamdani yönteminde hem girdiler hem de çıktı (Düşük, Orta, İyi, Çok İyi) dilsel bulanık kümelerle ifade edilir. Şarap kalitesi gibi insan algısına dayalı karar destek problemlerinde uzmanların kuralları doğrudan okuyup doğrulayabilmesi kritik olduğu için Mamdani en uygun seçimdir. Sugeno daha çok doğrusal kontrol ve ANFIS tabanlı optimizasyonlarda tercih edilir.

> [!TIP]
> **S2: Veri setinde 11 özellik var, neden sadece 4 tanesini kullandınız?**  
> **Cevap:** İki temel nedeni var: Birincisi korelasyon analizi — alkol (+0,444), yoğunluk (−0,306) ve uçucu asitlik (−0,266 / kırmızıda −0,391) kaliteyi en çok açıklayan özellikler, pH ise önolojik dengeyi belirliyor. İkincisi **kural patlamasını (curse of dimensionality)** önlemek: 11 girdinin her birini 3 kümeye bölseydik $3^{11} = 177.147$ kural gerekirdi ve sistem açıklanabilirliğini yitirirdi.

> [!TIP]
> **S3: Kırmızı şarapta başarı (%78,3) beyaz şaraptan (%63,0) neden daha yüksek çıktı?**  
> **Cevap:** Kırmızı şarapta uçucu asitlik ile kalite arasındaki negatif ilişki çok daha baskın (r = −0,391 vs beyazda −0,195). Beyaz şaraplarda uçucu asitlik ortalaması çok daha düşük (0,28) olduğundan, tek ortak kural tabanı beyaz şarapları ortalama 0,6 puan daha iyimser değerlendirdi. Gelecek çalışma olarak kırmızı ve beyaz için ayrı üyelik fonksiyonu kalibrasyonu önerdik.

> [!TIP]
> **S4: Makine öğrenmesi (Random Forest / SVM) daha yüksek doğruluk vermez mi?**  
> **Cevap:** Evet, Cortez vd. (2009) 11 girdinin tamamıyla denetimli SVM kullanarak ±1,0 toleransında %87–89 doğruluğa ulaşmıştır. Ancak o yöntemler eğitim verisine bağımlıdır ve kara kutudur. Bizim modelimiz **sıfır eğitimle**, yalnızca 4 girdi ve 30 şeffaf kuralla kırmızı şarapta %78,3’e ulaşarak doğruluk-açıklanabilirlik dengesinde çok güçlü bir taban sunmaktadır.

> [!TIP]
> **S5: Durulaştırmada neden Ağırlık Merkezi (Centroid / COG) seçtiniz?**  
> **Cevap:** Maksimum ortalaması (MOM) gibi yöntemler yalnızca en yüksek tetiklenen tek bir tepeye baktığından girdideki küçük değişimlerde ani sıçramalar yapabilir. Ağırlık Merkezi (COG) ise tetiklenen **tüm** kuralların alan katkılarını orantılı biçimde hesaba katarak pürüzsüz, kararlı ve sürekli bir kalite puanı üretir.

> [!TIP]
> **S6: Sistemde hiçbir kuralın tetiklenmediği (sıfır kapsama) bir durum olabilir mi?**  
> **Cevap:** Hayır. Alkol, uçucu asitlik ve yoğunluğun tüm $3^3 = 27$ kombinasyonu kural tabanında eksiksiz tanımlandığı ve uç kümeler söylem evreninin tamamını kapsayan yamuk fonksiyonlar olduğu için tüm 6.497 örnekte **%100 kural kapsaması** doğrulanmıştır.
