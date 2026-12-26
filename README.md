# Mamdani Bulanık Mantık Sistemi ile Şarap Kalitesi Değerlendirmesi

[![Dataset](https://img.shields.io/badge/Dataset-UCI%20Wine%20Quality-7A1C35)](https://archive.ics.uci.edu/dataset/186/wine+quality)
[![Method](https://img.shields.io/badge/Method-Mamdani%20MIN--MAX%20%7C%20COG-2D6A4F)](#sistem-mimarisi)
[![Coverage](https://img.shields.io/badge/Kural%20Kapsamas%C4%B1-%25100-1D4E89)](#deneysel-sonuçlar)

Şarapların **alkol oranı**, **uçucu asitlik**, **pH** ve **yoğunluk** gibi fizikokimyasal özelliklerini **Mamdani Bulanık Mantık Çıkarım Sistemi (BMÇS)** ile değerlendirerek 0–10 arası sayısal kalite puanı ve açıklanabilir dilsel kalite sınıfı (*Düşük, Orta, İyi, Çok İyi*) üreten karar destek projesi.

---

## Proje İçeriği

| Bileşen | Dosya Yolu | Açıklama |
| :--- | :--- | :--- |
| **Gazi Tez Formatı Rapor** | [`Gazi_Tez_Raporu_Mamdani_Sarap_Kalitesi.docx`](Gazi_Tez_Raporu_Mamdani_Sarap_Kalitesi.docx) | Gazi Üniversitesi FBE Tez Yazım Kılavuzu’na uygun tam Word raporu (5 adet 300 DPI grafik + 30 kural eki) |
| **Sunum (PPTX)** | [`presentation/Sunum_Mamdani_Sarap_Kalitesi.pptx`](presentation/Sunum_Mamdani_Sarap_Kalitesi.pptx) | 11 slaytlık sade 16:9 PowerPoint sunumu (konuşmacı notları gömülü) |
| **Sunum (PDF)** | [`presentation/Sunum_Mamdani_Sarap_Kalitesi.pdf`](presentation/Sunum_Mamdani_Sarap_Kalitesi.pdf) | 11 sayfalık yüksek çözünürlüklü 16:9 PDF sunumu |
| **Sunum (Etkileşimli Web)** | [`presentation/index.html`](presentation/index.html) | Tarayıcıda doğrudan açılabilen klavye destekli minimalist web sunumu |
| **Canlı Etkileşimli Demo** | [`demo/index.html`](demo/index.html) | 4 girdi kaydırıcısı, canlı üyelik grafikleri, aktif kural izleyici ve COG eğrisi |
| **Sunum Öncesi Bilgi Kartı** | [`Sunum_Oncesi_Bilgi_Karti.md`](Sunum_Oncesi_Bilgi_Karti.md) | 30 sn özet, slayt slayt konuşmacı metni, demo akışı ve jüri soru-cevap kalkanı |
| **Mamdani Python Motoru** | [`src/mamdani_fis.py`](src/mamdani_fis.py) | Sıfırdan saf NumPy ile geliştirilmiş Mamdani MIN–MAX & Centroid motoru + grafik üretici |
| **Rapor & Sunum Üreticileri** | [`scripts/`](scripts/) | Veri analizi, DOCX raporu ve PPTX/PDF dışa aktarım betikleri |

---

## Sistem Mimarisi

1. **Veri Seti:** [UCI Wine Quality Dataset](https://archive.ics.uci.edu/dataset/186/wine+quality) — Portekiz *Vinho Verde* (1.599 kırmızı + 4.898 beyaz = **6.497 örnek**).
2. **Girdi Değişkenleri (3'er dilsel küme: Düşük, Orta, Yüksek):**
   - Alkol Oranı (`%8,0 – 15,0`)
   - Uçucu Asitlik (`0,08 – 1,60 g/dm³`)
   - pH Değeri (`2,70 – 4,05`)
   - Yoğunluk (`0,987 – 1,005 g/cm³`)
3. **Çıktı Değişkeni (4 dilsel küme):** Şarap Kalite Puanı (`0 – 10`: *Düşük, Orta, İyi, Çok İyi*).
4. **Kural Tabanı:** 27 tam kombinasyon (Alkol × Uçucu Asitlik × Yoğunluk) + 3 pH denge kuralı = **30 uzman IF–THEN kuralı** (%100 kapsama).
5. **Çıkarım ve Durulaştırma:** Mamdani **MIN** (VE & kesme) – **MAX** (birleştirme) ve 401 noktalı **Ağırlık Merkezi (Centroid / COG)** durulaştırması.

---

## Deneysel Sonuçlar

Sıfır makine öğrenmesi eğitimiyle yalnızca 4 girdi ve 30 uzman kuralı kullanılarak tüm 6.497 gerçek UCI örneğinde elde edilen performans:

| Alt Küme | Örnek (n) | Kapsama | MAE | RMSE | Pearson r | T ≤ 0,5 | T ≤ 1,0 | 4-Sınıf Doğr. |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Kırmızı Şarap** | 1.599 | %100 | **0,711** | 0,873 | **0,484** | %36,84 | **%78,30** | **%68,86** |
| **Beyaz Şarap** | 4.898 | %100 | 0,978 | 1,252 | 0,415 | %31,42 | %63,03 | %55,06 |
| **Birleşik** | 6.497 | %100 | **0,912** | 1,170 | 0,441 | %32,75 | **%66,78** | %58,46 |

---

## Kurulum ve Çalıştırma

### Canlı Demo ve Web Sunumu
Ek kurulum gerektirmez — [`demo/index.html`](demo/index.html) veya [`presentation/index.html`](presentation/index.html) dosyasını doğrudan tarayıcınızda açabilirsiniz.

### Python Analizi, Rapor ve Sunum Dosyalarını Yeniden Üretme
```bash
pip install -r requirements.txt

# 1. Mamdani FIS değerlendirmesi ve 5 adet 300 DPI grafik üretimi
python3 src/mamdani_fis.py

# 2. Gazi tez formatında DOCX rapor üretimi
python3 scripts/build_gazi_report.py

# 3. PPTX ve PDF sunum dosyalarının üretimi
python3 scripts/build_presentation_exports.py
```

---

## Kaynakça
- Cortez, P., Cerdeira, A., Almeida, F., Matos, T., & Reis, J. (2009). *Modeling wine preferences by data mining from physicochemical properties.* Decision Support Systems, 47(4), 547–553.
- Zadeh, L. A. (1965). *Fuzzy sets.* Information and Control, 8(3), 338–353.
- Mamdani, E. H., & Assilian, S. (1975). *An experiment in linguistic synthesis with a fuzzy logic controller.* International Journal of Man-Machine Studies, 7(1), 1–13.
