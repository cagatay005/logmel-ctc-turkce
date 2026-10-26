# Adım adım çalıştırma kılavuzu

Komutları proje klasöründe, PowerShell'de çalıştır. Daha önce kullandığın sanal ortamı (`.venv`) etkinleştir:

```powershell
.venv\Scripts\activate
```

## 0. Ortam kontrolü (1 dk)

```powershell
pip install -r requirements.txt
python -c "import torch; print(torch.__version__, torch.cuda.is_available())"
```

İkinci satır `True` yazmalı. `False` çıkarsa GPU sürümünü kur:
`pip install torch --index-url https://download.pytorch.org/whl/cu126`

## 1. Duman testi (1–2 dk)

```powershell
python smoke_test.py
```

Sonunda **DUMAN TESTİ BAŞARILI** yazmalı. Hata çıkarsa ekranın tamamını bana gönder. Bu adımdaki hata oranları anlamsızdır, yalnız kodun çalıştığını gösterir.

## 2. Eğitim verisini genişlet (20–40 dk, internet gerekir)

```powershell
python prepare_public_data.py --train 5000 --val 400 --test 400
```

Sonuç `data/commonvoice_5k/` klasörüdür. Önceki 499 kayıtlık deneme, CTC modelinin bir şey öğrenmesi için çok azdı.

## 3. Kişisel kayıtlar (bu sırada eğitim çalışabilir)

`KAYIT_PLANI.md`'yi izleyerek K1, K2, K3 kayıtlarını al ve `kayitlari_hazirla.py` ile dönüştür. CSV'deki metinleri kontrol et.

## 4. Tüm deneyler (GPU'da birkaç saat; gece çalıştırmak uygundur)

```powershell
python run_experiments.py --data data/commonvoice_5k/manifest.csv
```

Bu komut D1 (temel), D3 (40 Mel), D4 (20 ms adım) ve D5 (CNN'siz) modellerini eğitir. Her modeli test kümesinde temiz ve 20/10/0 dB gürültüde, 3 gürültü tohumuyla (D2) ve `data/kisisel/*.csv` kayıtlarında (D6) değerlendirir. Yarıda kesilirse aynı komutu yeniden çalıştır; tamamlanmış deneyler atlanır.

Kişisel kayıtlar eğitim bittikten sonra hazır olursa yalnız değerlendirmeyi yinelemek için aynı komutu tekrar çalıştırman yeterli.

Çıktılar: `results/deneyler/ozet.md`, `ozet.csv`, `gurultu_etkisi.png`, `deney_karsilastirma.png` ve her deneyin `egitim_egrisi.png` dosyası.

## 4b. D8 – Geliştirilmiş model (tam veri + büyük model + sözlük)

D1–D5 bittikten sonra:

```powershell
pip install -r requirements.txt
python smoke_test.py
python prepare_full_data.py
python run_experiments.py --data data/commonvoice_5k/manifest.csv --only D8_gelistirilmis
```

`prepare_full_data.py` Common Voice Türkçe eğitim bölümünün tamamını (~26.000 kayıt) toplu dosyalardan indirir ve 16 kHz WAV'a çevirir (~4 GB disk). Doğrulama/test kümesi D1–D5 ile aynıdır, böylece sonuçlar doğrudan karşılaştırılır. D8 eğitimi GPU'da birkaç saat sürer.

Ardından D1–D5'in sözlüklü sonuçlarını da almak ve özeti yenilemek için (eğitim tekrar yapılmaz):

```powershell
python run_experiments.py --data data/commonvoice_5k/manifest.csv
```

## 5. (İsteğe bağlı) D7 – Whisper dış referansı

```powershell
pip install openai-whisper
python whisper_referans.py data/kisisel/K1_sessiz.csv --model small
```

## 6. Bana gönder

`results/deneyler` klasörünü ve `data/kisisel/*.csv` dosyalarını ZIP yapıp bu sohbete ekle. Son raporu, slaytları ve demo senaryosunu bu sonuçlarla hazırlayacağım.

## Canlı demo (sunum günü)

```powershell
python project.py transcribe results/deneyler/D8_gelistirilmis/best.pt --record 5 --lexicon results/deneyler/sozluk_commonvoice_full.txt
python project.py transcribe results/deneyler/D1_temel/best.pt data/kisisel/K1_sessiz/K1_sessiz_01_1.wav --reference "bugün hava oldukça güzel"
```

Birincisi mikrofondan 5 saniye kaydedip metne çevirir; ikincisi hazır bir dosyayı çevirir ve hata oranını gösterir. Görsel `results/demo/demo.png` dosyasına kaydedilir.

## Beklenti

Dil modeli olmayan, ~1,2 milyon parametreli ve birkaç saatlik veriyle sıfırdan eğitilen bir modelde CER'in WER'den belirgin biçimde düşük çıkması normaldir: harflerin çoğu doğru olsa da tek harf hatası tüm sözcüğü yanlış sayar. Test CER'i %60'ın üstünde kalırsa `--train 15000` ile veriyi büyütüp 4. adımı yinele. Sonuç ne çıkarsa çıksın raporda dürüstçe yorumlanır; yönerge başarı yüzdesi değil, analiz ve yorum istiyor.
