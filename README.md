# Sinyaller ve Sistemler Projesi

Mustafa Çağatay Özdem — 434371

> **Nereden başlamalı?** `CALISTIR.md` dosyasını aç ve adımları sırayla izle. Kayıt alma talimatları `KAYIT_PLANI.md` içindedir.

## Dosyalar
| Dosya | Görevi |
|---|---|
| `project.py` | Log-Mel (NumPy), CNN-BiLSTM-CTC modeli, `analyze`, `train`, `evaluate`, `transcribe` komutları |
| `prepare_public_data.py` | Common Voice 17 Türkçe alt kümesini indirir (`--train 5000` vb.) |
| `kayitlari_hazirla.py` | Telefon kayıtlarını 16 kHz WAV'a çevirir, kişisel manifest üretir |
| `run_experiments.py` | D1–D6 deneylerini çalıştırır, `ozet.md` ve grafikler üretir |
| `prepare_full_data.py` | D8: Common Voice eğitim bölümünün tamamını toplu (parquet) dosyalardan indirir |
| `whisper_referans.py` | D7: Whisper dış referansı (isteğe bağlı) |
| `smoke_test.py` | Uzun eğitimden önce 1–2 dakikalık uçtan uca kontrol |
| `tests/` | Birim testleri (`python -m pytest tests -q`) |

## Sürüm 2 değişiklikleri (ön rapora uyum)
- Erken durdurma düzeltildi: önceki sürüm CTC'nin ilk dönemlerdeki "yalnız boş sembol" platosunda (CER = 1) 6. dönemde eğitimi kesiyordu. Artık en az 15 dönem eğitilir, eşitlik doğrulama kaybıyla bozulur.
- `--no-cnn` (D5), `--specaug`, `--lr`, `--seed`, `--min-epochs`, `--patience` seçenekleri.
- Değerlendirme 3 gürültü tohumuyla ortalama ± std verir (D2); toplu tahmin ve gerçek zaman oranı (RTF).
- Her eğitimde `egitim_egrisi.png`; `run.json` parametre sayısı, süre, en iyi dönem içerir.
- `transcribe` komutu: dosya veya mikrofon (`--record 5`) ile canlı demo, `demo.png` üretir.
- `analyze` artık M4A/MP3 gibi dosyaları da (FFmpeg ile) kabul eder.

## Sürüm 3 – D8 geliştirilmiş model
- `--big`: 32 kanallı CNN, zaman ekseninde 2 kat seyreltme, 3 katmanlı BiLSTM (yön başına 256), dropout 0,3.
- `--sched`: doğrulama CER'i 2 dönem iyileşmezse öğrenme oranı yarıya iner.
- `lexicon` komutu ve `--lexicon`: yalnız eğitim metinlerinden üretilen sözlükle en yakın kelimeye düzeltme (SymSpell yöntemi). Sonuçlar hem ham hem düzeltilmiş verilir.
- Büyük veride öznitelikler float16 saklanır, ortalama/std artımlı hesaplanır. D1–D5 davranışı değişmemiştir.

## Sinyal işleme ayarları
NumPy uygulaması: 16 kHz, 400 örnek periyodik Hann, 512 FFT, 160 örnek adım, 80 HTK Mel bandı. Merkez doldurması ve Mel alan normalleştirmesi yoktur; yalnızca tam çerçeveler işlenir. Logaritmik gösterim `10*log10(max(güç, 1e-10))` şeklindedir. Frekans aralığı 0–8000 Hz'dir. Son eksik çerçeve atılır. Grafik dB değerleri fiziksel ses basıncı düzeyi değildir.

Log-Mel hesabı bağımlılıkları azaltmak ve adımları görünür kılmak için NumPy ile yazıldı. Librosa ile kıyaslarken HTK, normalleştirme, pencere ve çerçeve hizalaması aynı seçilmelidir; varsayılan ayarlar eşdeğer değildir.

CNN havuzlaması sadece frekans eksenindedir. BiLSTM gerçek uzunlukları kullanır; CTC tekrar/boş sembol işlemleri uygulanır. Türkçe I/İ ayrımı korunur. Sayıları önce yazıya çevir; q/w/x gibi sözlük dışı harfler desteklenmez. CER hesabında sözcük arası boşluklar dahildir. WER/CER tüm kayıtların toplam hata ve referans uzunluklarıyla hesaplanır.

## Deneyler ve sınırlamalar
- `--mels 40` ile Mel karşılaştırması; model yeniden eğitilir.
- `--hop 320` ile 20 ms adım karşılaştırması; model yeniden eğitilir.
- `--no-cnn` ile CNN'siz karşılaştırma (D5); değerlendirme varsayılan olarak 3 gürültü tohumu kullanır (D2).
- Eğitim öznitelikleri belleğe alınır. Büyük veri kümeleri için akışlı yükleme gerekir.
- Kişisel 40 kayıt değerlendirme içindir; genel konuşma tanımayı sıfırdan öğretmek için yeterli değildir.
- Arayüz komut satırıdır; canlı demo için `project.py transcribe` kullanılır.

## Kontrol

```text
python -m pytest tests -q
```

Testler: Türkçe normalleştirme, CTC tekrarları, kelime hata oranı, 1 kHz sinyalin spektral konumu, SNR, farklı uzunluklu partilerde model tutarlılığı, CTC geri yayılımı ve veri sızıntısı.

## Kaynaklar
- CTC: https://www.cs.toronto.edu/~graves/icml_2006.pdf
- PyTorch CTC: https://docs.pytorch.org/docs/stable/generated/torch.nn.CTCLoss.html
- Mel spektrogram parametreleri: https://librosa.org/doc/0.11.0/generated/librosa.feature.melspectrogram.html
- Eğitim verisi adayı Common Voice: https://arxiv.org/abs/1912.06670

## Eklenen gerçek kayıtlar

Üç kişisel kayıt ve kullanıcı tarafından doğrulanmış metinleri `data/ilk_kayitlar/manifest.csv` içindedir. Grafikler ve analiz notları `results/ilk_kayitlar/` altındadır. Eğitilmiş model hazır olduğunda:

```text
python project.py evaluate data/ilk_kayitlar/manifest.csv results/model/best.pt --split personal --out results/personal
```

## İnternetten alınan başlangıç eğitim verisi

Kaynak: https://huggingface.co/datasets/ysdede/commonvoice_17_tr_fixed
Veri kartında lisans CC0-1.0 olarak belirtilmiştir. Bu depo Common Voice 17 Türkçe verisinin üçüncü taraf kopyasıdır. Konuşmacı kimliklerini içermediğinden konuşmacı bağımsızlığı doğrulanamaz. Orijinal train/validation/test bölmeleri korunur; aynı dosya veya aynı metnin bölmeler arasında tekrar etmesi elenir. Konuşmacı yerine sahte kimlik üretmek yerine `unknown` değeri kullanılır.

`prepare_public_data.py` ilk geliştirme alt kümesini indirir. FFmpeg gerektirir. `provenance.json` kaynak, özgün metinler, dosya özetleri, filtreler sonrası sayımlar ve başarısız indirmeleri belgeler. 500 eğitim adayı ve 80'er doğrulama/test adayı kontrol edilir; filtreleme sonrası sayı azalabilir. Eğitim adayları beş farklı kaynak aralığından seçilir. Bu küçük örnek, genel amaçlı Türkçe tanıyıcı için yeterli veri olduğu anlamına gelmez.

```text
python prepare_public_data.py
python project.py train data/commonvoice_subset/manifest.csv --allow-unknown-speakers --epochs 30 --out results/public_model
python project.py evaluate data/commonvoice_subset/manifest.csv results/public_model/best.pt --allow-unknown-speakers --split test --out results/public_test
python project.py evaluate data/ilk_kayitlar/manifest.csv results/public_model/best.pt --split personal --out results/personal
```

`--allow-unknown-speakers` yalnızca bu veri sınırlılığını açıkça kabul etmek içindir. Kayıt tekrarlarını kontrol etmeyi kapatmaz. Kişisel seslerin eğitime katılmaz. Kaynak transkripsiyonları otomatik olarak kusursuz kabul edilmemeli; eğitim öncesinde örneklerin dinlenerek gözden geçirilmesi önerilir. Sayı ve q/w/x içeren metinler bu ilk sürümde elenir, â/î/û işaretleri sadeleştirilir.
