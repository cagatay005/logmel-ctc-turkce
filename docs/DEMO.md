# Sunum ve canlı demo senaryosu

Toplam ~10 dakika. Önce bilgisayarı hazırla, sonra sırayla ilerle.

## Hazırlık (sunumdan önce)

```powershell
cd $HOME\Downloads\logmel-ctc-turkce
& $HOME\sinyaller_projesi\.venv\Scripts\Activate.ps1
python -m pytest tests -q            # 28 test geçmeli
python project.py transcribe results/deneyler/D8_gelistirilmis/best.pt --record 3   # mikrofon izni ve ısınma
```

- Mikrofon: dizüstünün kendi mikrofonu yeterli; ağzına ~30 cm, sınıfın gürültüsü varsa biraz yaklaş.
- Açık tut: `docs/rapor/rapor.pdf`, `results/rapor/sonuclar.png`, `results/logmel_analizi/01_adim_adim.png`, `docs/karikaturler/karikatur.png`.

## 1. Problem ve yöntem (2 dk)

- Amaç: Türkçe konuşmayı metne çevirmek; sinyal işleme kısmını (log-Mel) kendimiz yazmak.
- `01_adim_adim.png`: dalga biçimi → 25 ms çerçeve + Hann → FFT güç spektrumu → 40 Mel filtre → log. "librosa ile karşılaştırdık, fark 10⁻⁵ dB."
- `mimari.png`: CNN yerel frekans örüntüsü, BiLSTM zaman bağlamı, CTC hizalamasız eğitim.

## 2. Deneyler (3 dk)

- `sonuclar.png` (a): Gürültüsüz eğitilen modeller 20 dB'de çöküyor; gürültüyle eğitim (D9) ve büyük model (D8) bunu çözüyor. D8: temiz %24,6, 20 dB %26,8 CER.
- Kanal uyumsuzluğu bulgusu: 80 Mel telefon kayıtlarında neden çöktü (7,5 kHz üstü), kesme deneyi kanıtı.
- `sonuclar.png` (b): kişisel kayıtlar K1/K2/K3/K4: %14,7 / %14,4 / %19,8 / %11,1. Gerçek ikinci konuşmacı en zor, ElevenLabs yapay sesi en kolay.

## 3. Canlı demo (3 dk)

**a) Serbest konuşma** — sistemin ham çıktısı:

```powershell
python project.py transcribe results/deneyler/D8_gelistirilmis/best.pt --record 5
```

Önerilen cümle: "Bugün hava oldukça güzel." Çıktıda birkaç harf hatası olması normal; bunu açıkla (dil modeli yok, harf harf yazıyor).

**b) Sınırlı cümle modu** — `KAYIT_PLANI.md`'deki 21 cümleden birini oku:

```powershell
python project.py transcribe results/deneyler/D8_gelistirilmis/best.pt --record 5 --cumleler KAYIT_PLANI.md
```

Sistem en yakın cümleyi ve numarasını yazar; yakın aday yoksa "emin değilim" der. Provada iki denemenin ikisi de doğru bulundu (ham CER %34–38 olmasına rağmen).

**c) İsteğe bağlı:** Bir dinleyiciye listeden cümle okut (K3'teki gibi ikinci konuşmacı).

## 4. Sonuç ve sınırlılıklar (1 dk)

- `karikatur.png` ile özet.
- Sınırlılıklar: dil modeli yok (WER yüksek), eğitim verisinde konuşmacı kimliği yok, kişisel kümeler küçük (20–21 cümle), tek bir ikinci konuşmacı.
- Kod, sonuçlar ve geliştirme günlüğü GitHub'da: github.com/cagatay005/logmel-ctc-turkce

## Demo aksarsa

- Mikrofon çalışmazsa: hazır kayıtla çalıştır — `python project.py transcribe results/deneyler/D8_gelistirilmis/best.pt data/kisisel/K1_sessiz/<dosya>.wav --cumleler KAYIT_PLANI.md`
- GPU yoksa da çalışır: D8 CPU'da gerçek zamandan çok daha hızlı.
