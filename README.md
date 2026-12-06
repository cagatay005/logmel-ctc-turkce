# logmel-ctc-turkce

**Log-Mel tabanlı ses analizi ve CNN-BiLSTM-CTC ile Türkçe konuşmadan metne dönüştürme**

KTÜ Mühendislik Fakültesi, Bilgisayar Mühendisliği Bölümü\
Sinyaller ve Sistemler dersi dönem projesi\
Mustafa Çağatay Özdem (434371)

---

## Proje ne yapıyor?

Mikrofondan ya da dosyadan alınan Türkçe konuşmayı metne çeviriyor:

```mermaid
flowchart LR
    A[Ses<br/>16 kHz] --> B[Çerçeveleme<br/>25 ms / 10 ms]
    B --> C[Hann penceresi<br/>+ 512 FFT]
    C --> D[Mel filtre<br/>bankası 80 bant]
    D --> E[log 10·log10]
    E --> F[CNN<br/>frekans örüntüleri]
    F --> G[BiLSTM<br/>zaman bağlamı]
    G --> H[CTC<br/>hizalamasız çözme]
    H --> I[Metin]
```

- **Sinyal işleme (log-Mel):** Kütüphaneye bırakılmadı, her adımı NumPy ile yazıldı. Böylece pencere, FFT boyu, adım ve Mel bandı sayısının etkisi tek tek incelenebiliyor.
- **Model:** CNN, spektrogramdaki yerel frekans örüntülerini yakalıyor. Çift yönlü LSTM, sesin zaman içindeki bağlamını öğreniyor. CTC kaybı, hangi harfin hangi çerçevede söylendiği bilinmeden eğitim yapılmasını sağlıyor.
- **Değerlendirme:** Karakter (CER) ve kelime (WER) hata oranı; temiz ses, 20/10/0 dB yapay gürültü, kişisel kayıtlar (sessiz oda, gerçek gürültülü ortam, ikinci konuşmacı).

## Durum

| Adım | Durum |
|---|---|
| NumPy log-Mel çıkarımı, CNN-BiLSTM-CTC modeli, eğitim/değerlendirme/demo komutları | tamam |
| Common Voice 17 Türkçe verisi (5k alt küme + tam eğitim bölümü) | tamam |
| D1–D5 deneyleri (temel, 40 Mel, 20 ms adım, CNN'siz) | tamam |
| Kod modüllere ayrılıyor, testler genişletiliyor | sürüyor |
| Log-Mel parametre analizi (pencere, FFT, Mel bandı, librosa ile doğrulama) | sırada |
| Kişisel kayıtlar: K1 sessiz, K2 gürültülü, K3 ikinci konuşmacı | sırada |
| D8 büyük model, D9 gürültüyle eğitim, D7 Whisper karşılaştırması | sırada |
| Diyagramlar, rapor, sunum | sırada |

## Şimdiye kadarki sonuçlar

Common Voice test kümesi (398 kayıt), hata oranları yüzde. Düşük olan daha iyi.

| Deney | Model | Parametre | CER temiz | WER temiz | CER 20 dB | CER 0 dB |
|---|---|---|---|---|---|---|
| D1 | CNN-BiLSTM-CTC, 80 Mel, 10 ms | 1,20 M | 43,0 | 97,0 | 90,4 | 90,9 |
| D3 | 40 Mel | 0,87 M | **40,6** | 95,7 | **61,0** | **83,1** |
| D4 | 20 ms adım | 1,20 M | 41,9 | 95,6 | 97,5 | 99,5 |
| D5 | CNN'siz BiLSTM-CTC | 0,62 M | 47,7 | 97,9 | 88,3 | 98,1 |

**Ne anlama geliyor?**

- **CNN işe yarıyor:** D1'deki CNN katmanı, D5'teki CNN'siz modele göre CER'i yaklaşık 5 puan düşürdü ve eğitimi 2,7 kat hızlandırdı.
- **40 Mel bandı, 80 banttan iyi çıktı:** Hem daha küçük bir model, hem gürültüye belirgin biçimde daha dayanıklı. Muhtemel neden: daha geniş bantlar gürültüyü kendi içinde ortalıyor.
- **Gürültü en büyük zayıflık:** Eğitimde gürültü olmadığı için 20 dB'de bile modeller çöküyor. D9 deneyi bunun için var.
- **WER'in yüksek olması beklenen bir durum:** Dil modeli olmadığından tek harflik bir hata bütün kelimeyi yanlış saydırıyor. CER, modelin sesi ne kadar duyduğunu daha iyi gösteriyor.

Ayrıntılar: [`results/deneyler/ozet.md`](results/deneyler/ozet.md)

![Gürültünün etkisi](results/deneyler/gurultu_etkisi.png)

## Kurulum

Windows / PowerShell, Python 3.11+ ve FFmpeg gerekir. GPU önerilir.

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python -m pytest tests -q
python smoke_test.py          # 1–2 dk uçtan uca kontrol
```

## Kullanım

```powershell
# Bir ses dosyasının log-Mel analizi
python project.py analyze kayit.m4a --out results/analiz

# Eğitim
python project.py train data/commonvoice_5k/manifest.csv --allow-unknown-speakers --out results/model

# Test kümesinde değerlendirme (temiz + 20/10/0 dB)
python project.py evaluate data/commonvoice_5k/manifest.csv results/model/best.pt --allow-unknown-speakers --split test --out results/test

# Canlı demo: mikrofondan 5 saniye kaydedip metne çevirir
python project.py transcribe results/model/best.pt --record 5

# Bütün deneyler (D1–D8)
python run_experiments.py --data data/commonvoice_5k/manifest.csv
```

Adım adım ayrıntılı kılavuz: [`CALISTIR.md`](CALISTIR.md). Kişisel kayıt alma: [`KAYIT_PLANI.md`](KAYIT_PLANI.md).

## Klasör yapısı

```
project.py               log-Mel, model, train / evaluate / transcribe / analyze komutları
run_experiments.py       D1–D8 deneylerini çalıştırır, özet tablo ve grafik üretir
prepare_public_data.py   Common Voice alt kümesini indirir ve filtreler
prepare_full_data.py     Common Voice eğitim bölümünün tamamını indirir (D8)
kayitlari_hazirla.py     Telefon kayıtlarını 16 kHz WAV'a çevirir, manifest üretir
whisper_referans.py      Whisper ile dış referans (D7)
smoke_test.py            Uzun eğitimden önce hızlı uçtan uca kontrol
tests/                   Birim testleri
data/                    Manifest ve provenance dosyaları (ses dosyaları repoda yok)
results/                 Deney sonuçları, grafikler
docs/                    Teknik notlar, rapor, diyagramlar
GELISTIRME_GUNLUGU.md    Her adım: ne yapıldı → sorun → çözüm → etki
```

## Veri ve gizlilik

- **Eğitim verisi:** [Common Voice 17 Türkçe](https://huggingface.co/datasets/ysdede/commonvoice_17_tr_fixed), CC0-1.0. Orijinal train/validation/test bölmeleri korundu; aynı dosya ya da aynı metin bölmeler arasında tekrar etmiyor. Bu kopyada konuşmacı kimliği olmadığından konuşmacı bağımsızlığı doğrulanamıyor; bu sınırlılık raporda belirtiliyor.
- **Ses dosyaları ve model ağırlıkları (`.wav`, `.pt`) repoya konmadı.** Hem boyut hem de kişisel kayıtların gizliliği nedeniyle. Veri, `manifest.csv` + `provenance.json` ve hazırlama betikleriyle yeniden üretilebiliyor.
- **Kişisel kayıtlar yalnızca değerlendirmede kullanılıyor,** eğitime girmiyor.

## Kaynaklar

1. A. Graves vd., "Connectionist Temporal Classification," ICML 2006. https://www.cs.toronto.edu/~graves/icml_2006.pdf
2. R. Ardila vd., "Common Voice: A Massively-Multilingual Speech Corpus," LREC 2020. https://arxiv.org/abs/1912.06670
3. PyTorch `CTCLoss` belgeleri. https://docs.pytorch.org/docs/stable/generated/torch.nn.CTCLoss.html
4. librosa `melspectrogram` belgeleri. https://librosa.org/doc/0.11.0/generated/librosa.feature.melspectrogram.html
