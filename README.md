# logmel-ctc-turkce

**Log-Mel tabanlı ses analizi ve CNN-BiLSTM-CTC ile Türkçe konuşmadan metne dönüştürme**

KTÜ Mühendislik Fakültesi, Bilgisayar Mühendisliği Bölümü\
Sinyaller ve Sistemler dersi dönem projesi\
Mustafa Çağatay Özdem (434371)

- **Proje raporu:** [`docs/rapor/rapor.pdf`](docs/rapor/rapor.pdf) ([Word](docs/rapor/rapor.docx))
- **Demo senaryosu:** [`docs/DEMO.md`](docs/DEMO.md)
- **Geliştirme günlüğü:** [`GELISTIRME_GUNLUGU.md`](GELISTIRME_GUNLUGU.md)

---

## Proje ne yapıyor?

Mikrofondan ya da dosyadan alınan Türkçe konuşmayı metne çeviriyor:

![İşlem akışı](docs/diyagramlar/akis_cizenegi.png)

- **Sinyal işleme (log-Mel):** Kütüphaneye bırakılmadı, her adımı NumPy ile yazıldı ve librosa ile doğrulandı (en büyük fark 7,6·10⁻⁶ dB). Pencere, FFT boyu, adım ve Mel bandı sayısının etkisi tek tek incelendi.
- **Model:** CNN, spektrogramdaki yerel frekans örüntülerini yakalıyor. Çift yönlü LSTM, sesin zaman içindeki bağlamını öğreniyor. CTC kaybı, hangi harfin hangi çerçevede söylendiği bilinmeden eğitim yapılmasını sağlıyor.
- **Değerlendirme:** Karakter (CER) ve kelime (WER) hata oranı; temiz ses, 20/10/0 dB yapay gürültü (3 tohum), kişisel kayıtlar (K1 sessiz oda, K2 gürültülü ortam, K3 gerçek ikinci konuşmacı, K4 ElevenLabs yapay ses), eşleştirilmiş bootstrap ile anlamlılık testi.

![Nihai model mimarisi](results/rapor/mimari.png)

## Sonuçlar

### Common Voice 17 Türkçe test kümesi (CER %, düşük olan iyi)

| Deney | Değişen etken | Parametre | Temiz | 20 dB | 10 dB | 0 dB |
|---|---|---|---|---|---|---|
| D1 | Temel: CNN (2 katman) + BiLSTM (2×128) + CTC, 80 Mel | 1,20 M | 43,0 | 90,4 | 90,7 | 90,9 |
| D3 | 40 Mel bandı | 0,87 M | 40,6 | 61,0 | 74,0 | 83,1 |
| D4 | 20 ms çerçeve adımı | 1,20 M | 41,9 | 97,5 | 99,5 | 99,5 |
| D5 | CNN katmanı yok | 0,62 M | 47,7 | 88,3 | 95,6 | 98,1 |
| D9 | D3 + gürültüyle eğitim (0–30 dB) | 0,87 M | 38,8 | 40,8 | 45,8 | 58,1 |
| **D8** | **Büyük model (3×256 BiLSTM) + tam veri + gürültüyle eğitim** | **4,36 M** | **24,6** | **26,8** | **32,7** | **47,1** |

### Kişisel kayıtlar, D8 (eğitimde kullanılmadı)

| Küme | Koşul | CER % | WER % | Sınırlı cümle modu |
|---|---|---|---|---|
| K1 | Sessiz oda | 14,7 | 62,7 | 21/21 |
| K2 | Arkada belgesel açık | 14,4 | 57,1 | 21/21 |
| K3 | Gerçek ikinci konuşmacı (20 cümle, 15'i farklı) | 19,8 | 65,6 | 20/20 |
| K4 | Yapay ses (ElevenLabs, metinden sese) | 11,1 | 46,8 | 21/21 |

![Sonuçlar](results/rapor/sonuclar.png)

**Ne anlama geliyor?**

- **Her tasarım kararı anlamlı:** CNN −4,7 puan, 40 Mel (20 dB'de) −29,4 puan, gürültüyle eğitim (20 dB'de) −20,2 puan, tam veri + büyük model −14,3 puan; hepsinde p < 0,001 (eşleştirilmiş bootstrap, 2000 tekrar).
- **80 Mel neden telefon kayıtlarında çöktü?** Common Voice kayıtlarında 7,5 kHz üstü neredeyse boş (−79 dB), telefonda dolu (−34 dB). 80 Mel'in üst bantları eğitimde hiç değişmediği için telefon kaydında aşırı uç değerler oluşuyor. Telefon kayıtlarında 7,5 kHz üstünü sıfırlamak 80 Mel modellerini 13–22 puan iyileştirdi (kanal uyumsuzluğu).
- **Konuşmacı ve ses türü:** Gerçek ikinci konuşmacıda (K3) CER %19,8'e çıkıyor (K1'e göre +5,1 puan, p = 0,04). Yapay seste (K4) %11,1 ile en düşük: gürültüsüz, düzgün telaffuzlu sentetik ses en kolay koşul. Sistemi yalnız yapay seslerle sınamak başarımı olduğundan iyi gösterirdi.
- **WER neden yüksek?** Dil modeli olmadığından tek harflik bir hata bütün kelimeyi yanlış saydırıyor. Harf düzeyinde en zor sesler p, ğ, h, f, v; en kolaylar ş, a, s.

Ayrıntılar: [`results/deneyler/ozet.md`](results/deneyler/ozet.md), [`results/kisisel/ozet.md`](results/kisisel/ozet.md), [`results/istatistik/ozet.md`](results/istatistik/ozet.md)

## Kurulum

Windows / PowerShell, Python 3.11+ ve FFmpeg gerekir. GPU önerilir (eğitim RTX 4050 Laptop ile yapıldı).

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python -m pytest tests -q     # 28 birim testi
python smoke_test.py          # 1–2 dk uçtan uca kontrol
```

## Kullanım

```powershell
# Bir ses dosyasının log-Mel analizi (adım adım grafikler)
python project.py analyze kayit.m4a --out results/analiz

# Canlı demo: mikrofondan 5 saniye kaydedip metne çevirir
python project.py transcribe results/deneyler/D8_gelistirilmis/best.pt --record 5

# Sınırlı cümle modu: çıktıyı 21 cümlenin en yakınına eşler, emin değilse söyler
python project.py transcribe results/deneyler/D8_gelistirilmis/best.pt --record 5 --cumleler KAYIT_PLANI.md

# Test kümesinde değerlendirme (temiz + 20/10/0 dB)
python project.py evaluate data/commonvoice_5k/manifest.csv results/deneyler/D8_gelistirilmis/best.pt --allow-unknown-speakers --split test --out results/test

# Bütün deneyler (D1–D9) ve kişisel kayıt değerlendirmesi
python run_experiments.py --data data/commonvoice_5k/manifest.csv
```

Model ağırlıkları (`best.pt`) boyut nedeniyle repoda yok; [GitHub Releases](https://github.com/cagatay005/logmel-ctc-turkce/releases) sayfasından indirilebilir ya da yukarıdaki komutlarla yeniden eğitilebilir. Adım adım ayrıntılı kılavuz: [`CALISTIR.md`](CALISTIR.md). Kişisel kayıt alma: [`KAYIT_PLANI.md`](KAYIT_PLANI.md).

## Klasör yapısı

```
project.py               Komut satırı: analyze / train / evaluate / transcribe / lexicon
logmel_ctc/              Paket: ses, logmel (NumPy), model, ctc, egitim, degerlendirme, demo, gurultu, metrikler, sozluk ...
run_experiments.py       D1–D9 deneylerini çalıştırır, özet tablo ve grafik üretir
prepare_public_data.py   Common Voice alt kümesini indirir ve filtreler
prepare_full_data.py     Common Voice eğitim bölümünün tamamını indirir (D8)
kayitlari_hazirla.py     Telefon kayıtlarını 16 kHz WAV'a çevirir, cümlelerle eşleştirir, manifest üretir
analiz/                  Kanal uyumsuzluğu, log-Mel adımları, librosa doğrulaması, bootstrap, harf analizi, rapor şekilleri
tests/                   Birim testleri (28)
data/                    Manifest ve provenance dosyaları (ses dosyaları repoda yok)
results/                 Deney sonuçları, grafikler, istatistikler
docs/                    Rapor, diyagramlar (use-case, bileşen), karikatür, demo senaryosu, teknik notlar
GELISTIRME_GUNLUGU.md    Her adım: ne yapıldı → sorun → çözüm → etki
```

## Veri ve gizlilik

- **Eğitim verisi:** [Common Voice 17 Türkçe](https://huggingface.co/datasets/ysdede/commonvoice_17_tr_fixed), CC0-1.0. Orijinal train/validation/test bölmeleri korundu; aynı dosya ya da aynı metin bölmeler arasında tekrar etmiyor. Bu kopyada konuşmacı kimliği olmadığından konuşmacı bağımsızlığı doğrulanamıyor; bu sınırlılık raporda belirtiliyor.
- **Ses dosyaları ve model ağırlıkları (`.wav`, `.pt`) repoya konmadı.** Hem boyut hem de kişisel kayıtların gizliliği nedeniyle. Veri, `manifest.csv` + `provenance.json` ve hazırlama betikleriyle yeniden üretilebiliyor.
- **Kişisel kayıtlar yalnızca değerlendirmede kullanılıyor,** eğitime girmiyor.

## Kaynaklar

Tam liste (19 kaynak) raporun 4. bölümünde. Başlıcaları:

1. A. Graves vd., "Connectionist Temporal Classification," ICML 2006. https://doi.org/10.1145/1143844.1143891
2. D. Amodei vd., "Deep Speech 2," ICML 2016. https://proceedings.mlr.press/v48/amodei16.html
3. D. S. Park vd., "SpecAugment," Interspeech 2019. https://doi.org/10.21437/Interspeech.2019-2680
4. R. Ardila vd., "Common Voice: A Massively-Multilingual Speech Corpus," LREC 2020. https://aclanthology.org/2020.lrec-1.520
5. B. McFee vd., "librosa: Audio and music signal analysis in Python," SciPy 2015. https://doi.org/10.25080/Majora-7b98e3ed-003
