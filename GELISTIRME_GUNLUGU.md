# Geliştirme Günlüğü

Bu dosya projede yapılan her adımı, karşılaşılan sorunları, bulunan çözümleri ve bu çözümlerin etkisini kronolojik olarak kaydeder. Raporun "yöntem", "deneyler" ve "sınırlamalar" bölümleri buradan beslenir.

Biçim: **Ne yapıldı → Sorun → Çözüm → Etki**

---

## Aşama 0 – Geçmiş çalışmanın özeti (25–26 Ekim 2026)

> Bu bölüm, repo açılmadan önceki çalışmadan (README, CALISTIR.md, DOGRULAMA.md ve sonuç dosyalarından) derlenmiştir.

### 0.1 Log-Mel çıkarımı NumPy ile yazıldı
- **Ne yapıldı:** 16 kHz, 25 ms periyodik Hann pencere (400 örnek), 512 FFT, 10 ms adım (160 örnek), 80 HTK Mel bandı, `10·log10(max(güç, 1e-10))`.
- **Neden:** Bağımlılığı azaltmak ve her sinyal işleme adımını raporda görünür kılmak (özgünlük ölçütü c).
- **Not:** Librosa ile kıyaslarken HTK ölçeği, normalleştirme, pencere ve çerçeve hizalaması aynı seçilmelidir; varsayılanlar eşdeğer değildir.

### 0.2 Torch kurulamayan ortamda geliştirme
- **Sorun:** İlk kod, PyTorch'un kurulamadığı bir ortamda yazıldı; model kodu orada çalıştırılamadı.
- **Çözüm:** Torch gerektirmeyen kısımlar orada test edildi; model/eğitim hattı için `smoke_test.py` (1–2 dk uçtan uca kontrol) eklendi ve yerel GPU'da çalıştırıldı.
- **Etki:** Uzun eğitimlerden önce hatalar dakikalar içinde yakalanabildi.

### 0.3 Eğitim verisi: Common Voice 17 Türkçe
- **Kaynak:** https://huggingface.co/datasets/ysdede/commonvoice_17_tr_fixed (CC0-1.0, üçüncü taraf kopya).
- **Sorun 1:** Bu kopyada konuşmacı kimliği yok → konuşmacı bağımsız bölme doğrulanamıyor.
- **Çözüm 1:** Orijinal train/val/test bölmeleri korundu, aynı dosya/metin tekrarları elendi, konuşmacı `unknown` yazıldı ve `--allow-unknown-speakers` bayrağıyla bu sınırlılık açıkça kabul edildi.
- **Sorun 2:** Sayı ve q/w/x içeren metinler karakter kümesi dışında.
- **Çözüm 2:** Bu cümleler elendi; â/î/û sadeleştirildi; Türkçe I/İ ayrımı korundu.

### 0.4 499 kayıtlık pilot yetersiz kaldı
- **Sorun:** İlk alt küme (499 eğitim kaydı) CTC modelinin anlamlı bir şey öğrenmesi için çok azdı.
- **Çözüm:** `prepare_public_data.py --train 5000 --val 400 --test 400` → 4988 eğitim (~222 dk), 397 doğrulama (~16 dk), 398 test (~18 dk). 2 tekrar elendi.

### 0.5 Erken durdurma hatası (CTC "boş sembol platosu")
- **Sorun:** CTC eğitiminin ilk dönemlerinde model yalnız boş sembol üretir (CER = 1). Erken durdurma bu platoyu "iyileşme yok" sanıp eğitimi 6. dönemde kesiyordu.
- **Çözüm:** En az 15 dönem zorunlu (`--min-epochs`), eşitlikte doğrulama kaybı belirleyici.
- **Etki:** Modeller 22–40 dönem eğitilebildi ve öğrenmeye başladı.

### 0.6 D1–D5 deneyleri tamamlandı (26 Ekim 2026)

| Deney | Açıklama | Parametre | Test CER (temiz) | Test WER (temiz) | 20 dB CER | 0 dB CER |
|---|---|---|---|---|---|---|
| D1 | CNN-BiLSTM-CTC, 80 Mel, 10 ms | 1,20 M | %43,0 | %97,0 | %90,4 | %90,9 |
| D3 | 40 Mel | 0,87 M | %40,6 | %95,7 | %61,0 | %83,1 |
| D4 | 20 ms adım | 1,20 M | %41,9 | %95,6 | %97,5 | %99,5 |
| D5 | CNN'siz BiLSTM-CTC | 0,62 M | %47,7 | %97,9 | %88,3 | %98,1 |

**Gözlemler (rapora girecek):**
- CNN katmanı CER'i ~5 puan düşürdü ve eğitimi hızlandırdı (D1 vs D5).
- 40 Mel, 80 Mel'den hem daha küçük hem biraz daha iyi; gürültüye karşı belirgin şekilde daha dayanıklı (20 dB'de %61 vs %90).
- Gürültü eklenince tüm modeller çöküyor → eğitimde gürültü/augmentasyon yok; bu en önemli zayıflık.
- WER ~%95+: dil modeli yok, tek harf hatası tüm kelimeyi yanlış sayıyor.

### 0.7 D8 hazırlığı
- Common Voice Türkçe eğitim bölümünün tamamı (~26.000 kayıt, ~2,2 GB WAV) `data/commonvoice_full/` altına indirildi.
- `--big`, `--sched`, sözlük düzeltmesi (`lexicon`) eklendi. **D8 eğitimi henüz çalıştırılmadı.**

### 0.8 Eksikler (26 Ekim itibarıyla)
- Kişisel kayıtlar (K1 sessiz / K2 gürültülü / K3 ikinci konuşmacı) alınmadı; yalnız 3 deneme kaydı var (`data/ilk_kayitlar`).
- D8 eğitimi, D7 Whisper referansı, ön rapor/son rapor, sunum.

---

## Aşama 1 – GitHub reposu (26 Kasım 2026)

- **Ne yapıldı:** Çalışma git ile sürüm kontrolüne alındı.
- **Karar:** Ses dosyaları, ham parquet indirmeleri ve `.pt` model ağırlıkları repoya alınmadı (boyut + kişisel kayıt gizliliği). Veri, `manifest.csv` + `provenance.json` ve hazırlık betikleriyle yeniden üretilebilir.

---

## Aşama 2 – Kodun modüllere ayrılması (6 Aralık 2026)

- **Ne yapıldı:** 520 satırlık `project.py`, `logmel_ctc/` paketinde 12 modüle bölündü (metin, metrikler, ctc, ses, logmel, gurultu, veri, model, sozluk, egitim, degerlendirme, demo). `project.py` yalnız komut satırı arayüzü olarak kaldı ve eski betiklerin kullandığı adları dışa aktarıyor.
- **Neden:** (1) Raporun yazılım bileşen çizeneği gerçek kod yapısını göstersin. (2) Log-Mel adımları (çerçeveleme, pencere, FFT, Mel filtre bankası, log) ayrı fonksiyon olsun ve parametre etkileri tek tek incelenebilsin. (3) Analiz ve sözlük komutları PyTorch olmadan çalışsın.
- **Sorun:** Yeniden düzenleme sırasında sayısal sonuçların değişmesi D1–D5 sonuçlarını geçersiz kılabilirdi. Kayıtlı modellerin (`best.pt`) yüklenememesi riski de vardı.
- **Çözüm:** Eski tek parça log-Mel uygulaması test dosyasına referans olarak kondu; yeni sürüm 4 ayarda (40/80 Mel × 10/20 ms) **bit düzeyinde aynı** sonucu veriyor. Gürültü ekleme, SpecAugment, normalleştirme, CTC çözme, WER/CER ve sözlük çıktıları da eskisiyle karşılaştırılıp aynı bulundu. Model katman adları (`cnn`, `rnn`, `drop`, `head`) korunduğundan eski `best.pt` dosyaları yüklenmeye devam ediyor.
- **Bulgu (test sırasında):** 512 noktalı FFT'de kutu aralığı 16000/512 = 31,25 Hz. Mel bandı sayısı arttıkça en alttaki filtreler bu aralıktan daralıyor: 40 bantta tek kutulu filtre yok, 80 bantta 3 filtre tek bir FFT kutusu görüyor, 128 bantta ilk filtre tamamen boş kalıyor. FFT 1024'e çıkarılınca sorun kayboluyor. 40 Mel'in (D3) 80 Mel'den iyi çıkmasının olası nedenlerinden biri; Aşama 4'te ölçülecek.
- **Etki:** Yeni testler: `tests/test_logmel.py` (log-Mel adımları, Parseval eşitliği, sinüs testi, filtre bankası) ve `tests/test_paket.py` (paket yapısı, SNR doğruluğu, WAV gidiş-dönüş, CLI). 19 test torch olmadan geçiyor; `tests/test_project.py` (model testleri) torch gerektiriyor.

---

## Aşama 3 – Kişisel kayıtlar K1 ve kanal uyumsuzluğu (6 Aralık 2026)

### 3.1 K1: sessiz odada 21 cümle
- **Ne yapıldı:** 28 Kasım'da sessiz odada, telefonun ses kaydedicisiyle 21 cümle okundu (Mustafa). Planlanan 20 cümle yerine yeni bir 21 cümlelik liste kullanıldı; 21. cümle tüm Türk harflerini içeren pangram. K2 ve K3 aynı cümlelerle alınacak.
- **Sorun 1:** Kayıtlar bilgisayara WhatsApp ile aktarıldı. Dosya adları yalnız gönderim saatini taşıyor (hepsi 19:57), kayıt sırası belli değil. Bir dosya iki kez indirilmiş.
- **Çözüm 1:** Kopyalar içerik özetiyle (SHA-256) otomatik ayıklanıyor. Kayıtlar dinlenip cümle adıyla yeniden adlandırıldı; eşleşme tablosu orijinal WhatsApp adlarıyla birlikte `data/kisisel/eslesme/K1_eslesme.csv` dosyasında. Ayrıca, sırası bilinmeyen kayıtlar için model tabanlı otomatik eşleştirme (`--eslestir`) eklendi.
- **Sorun 2:** 21. cümle (pangram) tam Common Voice eğitim verisinde birebir geçiyor; 5k alt kümesinde yok. Sözlük kapsamı da düşük: K1 kelimelerinin %32'si 5k sözlüğünde, %13'ü tam veri sözlüğünde yok.
- **Çözüm 2:** D8 (tam veri) için K1 sonuçları pangram dahil ve hariç ayrı raporlanacak. Sözlük düzeltmesinin sözlük dışı kelimelerdeki etkisi ayrıca ölçülecek.
- **Kayıt kalitesi:** Kırpılma yok; RMS −21 ile −25 dBFS arası. Bazı kayıtlarda sessiz bölümlerin neredeyse sıfır enerjide olması, telefonun veya WhatsApp'ın gürültü bastırma yaptığını düşündürüyor.

### 3.2 Bulgu: 80 Mel modelleri telefon kayıtlarında çöküyor, 40 Mel çökmüyor
- **Gözlem:** Common Voice testinde D1 (80 Mel) %43,0 ile D3'e (40 Mel, %40,6) yakın. K1'de ise D1 %78,7 CER ile anlamsız harf dizileri üretirken ("eaeneszzininieeii…"), D3 %31,2 CER ile okunabilir çıktı veriyor ("akşameyre giderken markete orayacıom"). D4 ve D5 (ikisi de 80 Mel) de %66–72 ile kötü.
- **İlk hipotez (yanlış çıktı):** Telefonun gürültü bastırması bazı frekansları tamamen silmiş olabilir. Ölçüm: K1'de dijital sessiz çerçeve oranı %0,3; boş frekans bölgesi yok.
- **Asıl neden:** Common Voice kayıtlarında ~7,2 kHz üstünde enerji keskin biçimde düşüyor (7,5–8 kHz'de −79 dB); büyük olasılıkla kaynak MP3 sıkıştırmasının alçak geçiren filtresi. Telefon kayıtlarında bu bölgede enerji var (−34 dB), yani yaklaşık 45 dB fark. 80 Mel'in en üst bandı (7,5–8 kHz) eğitimde hep aynı değeri gördüğü için std'si küçük kalıyor. K1'de bu bant normalleştirme sonrası z ≈ 11,5 gibi aşırı uç değer üretiyor; üst bant hücrelerinin %29'u |z|>4. 40 Mel'in en üst bandı 7–8 kHz'i birlikte ortaladığından sapma yalnız z ≈ 0,8.
- **Neden-sonuç denetimi:** K1'de 7,5 kHz üstü FFT ile sıfırlandı (K1_lp7500) ve modeller yeniden ölçüldü. 80 Mel modellerinin hepsi iyileşti: D1 %78,7 → %63,9, D4 %71,8 → %49,5, D5 %66,0 → %52,8. D3 değişmedi (%31,2 → %31,5).
- **Sınırlılık:** Kesmeden sonra bile 80 Mel modelleri D3'ün gerisinde kalıyor (%50–64 ve %31). K1'in 1–6 kHz enerjisi Common Voice'tan 7–9 dB düşük (spektral eğim farkı); kalan farkın bir kısmı buradan gelebilir. Kanal uyumsuzluğu farkın önemli bir kısmını açıklıyor, tamamını değil.
- **Etki:** Mel bandı sayısının etkisi yalnız doğruluk değil, kanal değişikliğine dayanıklılık açısından da değerlendirilmeli. Olası düzeltmeler: üst frekans sınırını (fmax) eğitim verisinin bant genişliğine göre 7 kHz'e çekmek, ya da eğitimde rastgele alçak geçiren filtre ile veri artırma. Betik: `analiz/kanal_uyumsuzlugu.py`, sonuçlar: `results/kanal_analizi/`.

## Aşama 4 – Log-Mel analizi (6 Aralık 2026)

### 4.1 Adım adım görselleştirme ve filtre bankası
- **Ne yapıldı:** `analiz/logmel_adimlari.py` K1 kaydı "Bugün hava oldukça güzel" üzerinde her adımı ayrı panelde çiziyor: dalga biçimi → 25 ms çerçeve → periyodik Hann → 512 noktalı |FFT|² → Mel üçgen filtreleri → 10·log10 → 40/80 bantlı log-Mel (`results/logmel_analizi/01_adim_adim.png`).
- **Gözlem 1 (harmonikler):** 80 bantlı log-Mel'de alt bantlarda ses telinin harmonikleri ayrı çizgiler olarak görülüyor; 40 bantta bu ayrıntı ortalanıp kayboluyor. Harmonik aralığı konuşmacının perdesine (F0) bağlı. 40 bandın bu konuşmacıya özgü ayrıntıyı bastırması, D3'ün yeni konuşmacıda (K1) daha iyi genellemesinin kanal uyumsuzluğundan bağımsız ikinci bir olası açıklaması. Henüz ölçülmedi.
- **Gözlem 2:** K1 kaydında konuşma başlamadan önce (0–0,25 s) 3 kHz'de ince sürekli bir ton var. Büyük olasılıkla telefon donanımından geliyor.
- **Filtre bankası / FFT çözünürlüğü:** 512 FFT'de kutu aralığı 31,25 Hz. 80 bantta 3 filtre, 128 bantta 26 filtre tek bir FFT kutusundan besleniyor; 128 bantta ilk filtre tamamen boş. FFT 1024'e çıkınca 80 bantta sorun kalmıyor (`02_fft_cozunurlugu.md`, `02_filtre_bankasi.png`).

### 4.2 Parametre taraması
- **Pencere uzunluğu (yapay sinyal: 1000 + 1120 Hz tonlar, 15 ms arayla iki tık):** 10 ms pencere tıkları ayırıyor ama tonları birleştiriyor (100 Hz çözünürlük). 25 ms ve 50 ms tonları ayırıyor (çukur 12 ve 42 dB) ama tıkları birleştiriyor. Gerçek kayıtta 10 ms'de harmonikler bulanıklaşıyor, 50 ms'de netleşip zamanda yayılıyor. 25 ms, harmonik yapı ile ünsüz geçişleri arasında bir uzlaşma.
- **Maliyet:** NumPy log-Mel, bir saniyelik ses için 0,25–0,9 ms sürüyor; gerçek zamanın çok altında. 20 ms adım çerçeve sayısını yarıya indiriyor; 40 Mel, model girdisini yarıya indiriyor.
- **Gürültünün öznitelikleri bozması (40 CV test kaydı, eğitim std'si ile ölçeklenmiş):** 20 dB'de 40/64/80/128 Mel için ortalama bozulma 0,61 / 0,89 / 0,92 / 1,04 std; 0 dB'de 1,33 / 1,70 / 1,73 / 1,87. Bant sayısı azaldıkça her bant daha fazla FFT kutusunu ortaladığından gürültünün rastgele dalgalanması küçülüyor. Bu, D3'ün (40 Mel) 20 dB'de D1'den (80 Mel) çok daha iyi olmasıyla (%61,0 ve %90,4 CER) tutarlı.

### 4.3 librosa ile bağımsız doğrulama
- **Ne yapıldı:** NumPy log-Mel, librosa 1.0.1 ile eşdeğer ayarlarda karşılaştırıldı (61 kayıt: 21 K1 + 40 CV test). Hizalama: librosa 400 örneklik pencereyi 512'lik çerçevenin ortasına koyar; sinyalin iki ucuna 56 sıfır eklenince çerçeveler aynı örnekleri kapsar. Fark yalnız FFT içinde dairesel kayma olduğundan |FFT|² değişmez.
- **Sonuç:** Filtre bankası farkı tam 0. Çerçeve sayıları aynı. 40 ve 80 Mel'de toplam yaklaşık 2 milyon hücrede en büyük fark 7,6·10⁻⁶ dB, ortalama 6·10⁻⁷ dB; librosa'nın float32 hesabından gelen yuvarlama.
- **Varsayılanların etkisi:** librosa varsayılanlarıyla (center=True, Slaney Mel ölçeği, Slaney alan normalleştirmesi) ortalama fark 19–22 dB ve kenar doldurması yüzünden yaklaşık 3 fazla çerçeve. Hazır kütüphaneyle "log-Mel" denen şeyin ayarlara çok bağlı olduğunu gösteriyor.
- **Etki:** Log-Mel çıkarımının doğruluğu bağımsız bir kaynakla kanıtlandı (yönergedeki özgünlük ölçütü c).

---

## Aşama 5 – Gece eğitimi: D9 ve D8 (6–7 Aralık 2026)

### 5.1 D9: gürültüyle eğitimin tek başına etkisi
- **Ne yapıldı:** D3 ile aynı ayarlar (40 Mel, 0,87 M parametre, 5k veri); tek fark eğitimde her dönem örneklerin yarısına dalga biçimi düzeyinde 0–30 dB arası rastgele SNR'de beyaz gürültü eklenmesi. 40 dönem, ~98 dk.
- **Sonuç (CV test CER):** temiz %38,8 (D3 %40,6), 20 dB %40,8 (D3 %61,0), 10 dB %45,8 (%74,0), 0 dB %58,1 (%83,1). K1'de 20 dB: %37,5 (D3 %65,2).
- **Yorum:** Gürültüyle eğitim, temiz performansı düşürmeden gürültüdeki çöküşü büyük ölçüde gideriyor. Dün belirlenen en büyük zayıflık buydu.

### 5.2 D8: nihai model
- **Ne yapıldı:** Büyük CNN-BiLSTM (4,36 M parametre, 3×256 BiLSTM, zamanda 2 kat seyreltme), 40 Mel (kanal analizi sonucu), tam Common Voice eğitim bölümü (26.458 kayıt, ~19 saat), gürültüyle eğitim, SpecAugment, doğrulama CER'i 2 dönem iyileşmezse öğrenme oranı yarıya. 40 dönem, ~3,3 saat (RTX 4050 Laptop).
- **Sonuç:** CV test CER temiz %24,6, 20 dB %26,8, 10 dB %32,7, 0 dB %47,1. K1 (sessiz oda, telefon): CER %14,7, 20 dB'de %18,3. Pilot kayıtlarda %14,1.
- **Pangram denetimi:** 21. cümle tam veride geçtiği için K1 sonucu pangram hariç de hesaplandı: %14,8 (dahil %14,7). Ezber etkisi yok.
- **Sözlük düzeltmesi:** WER'i iyileştiriyor (K1: %62,7 → %56,3) ama CER'i hafif kötüleştiriyor (%14,7 → %15,0). Kelime düzeyinde 8 kelimeyi düzeltti, 13 kelimeyi bozdu ("defver → defter", "içtik → içtiği"): sözlük dışı kelimeler en yakın sözlük kelimesine zorlanıyor.
- **Sınırlılık:** En iyi doğrulama sonucu son dönemde (40.) geldi; model hâlâ iyileşiyordu. Daha uzun eğitim büyük olasılıkla biraz daha düşük hata verirdi.

---

## Aşama 6 – K2, K3 ve K4 kayıtları (7 Aralık 2026)

- **Ne yapıldı:** K2: Mustafa, bilgisayardan belgesel oynarken (ses ~%60, telefona ~20 cm; konuşma üstüne konuşma gürültüsü), aynı 21 cümle, telefon → WhatsApp (AAC 48 kHz). İlk "ikinci konuşmacı" kümesi ElevenLabs ile metinden sese üretilmişti; gerçek bir kişi olmadığı için **K4 yapay ses** olarak ayrıldı. Gerçek ikinci kişi (K3) telefonla 20 kayıt okudu: plandaki 16–20 numaralı 5 cümle ve 15 farklı cümle (`data/kisisel/K3_cumleler.md`, MP4). Dosyalar cümle adıyla adlandırıldı; eşleşme `--adlardan` ile otomatik.
- **Kayıt kalitesi:** Cümle aralarındaki arka plan düzeyi K1 ve K2'de neredeyse aynı (−57,2 ve −56,8 dBFS); K3'te ~9 dB daha yüksek (−48,1 dBFS), K4'te en düşük (−59,9 dBFS). Yorum: Telefonun ses kaydedicisi ve/veya WhatsApp, K2'deki belgesel sesini büyük ölçüde bastırıyor.
- **Sonuç (D8, temiz, CER):** K1 %14,7 · K2 %14,4 · K3 %19,8 · K4 %11,1. Ortak 5 cümlede: %10,7 · %12,3 · %22,5 · %4,8. Sınırlı cümle modunda (K3 için 36 aday) temizde tüm kümelerde hepsi doğru; 10 dB'de K2 ve K4 21/21, K3 20/20, K1 20/21.
- **Belgesel sızdı mı?** Hayır: K2'de 21 cümlede toplam 2 fazla kelime, tahmin/referans uzunluk oranı 0,98. Modelin gürültü dayanıklılığı mı, cihazın gürültü bastırması mı olduğu bu deneyle ayrılamıyor; bu yüzden gürültü dayanıklılığı yapay gürültü testleriyle (20/10/0 dB) ayrıca ölçüldü.
- **İkinci konuşmacı ve yapay ses:** Gerçek ikinci konuşmacı en zor küme (K1'e göre +5,1 puan, bağımsız bootstrap p = 0,04); yapay ses en kolay (−3,5 puan, anlamlı değil). Ders: sistemi yalnız sentetik sesle sınamak başarımı olduğundan iyi gösterir. 80 Mel modelleri (D1/D4/D5) K3 ve K4'te de %57–84 CER ile başarısız; kanal uyumsuzluğu tüm telefon/MP3 kayıtlarında geçerli.
- **Pangram:** K2 ve K4'te D8'in en zor cümlesi (%28–30 CER); eğitimde görülmüş olmasının bir avantajı yok.

---

## Aşama 7 – İstatistik, harf analizi ve rapor (7 Aralık 2026)

- **Eşleştirilmiş bootstrap (2000 tekrar, cümle düzeyinde):** Tüm tasarım kararlarının etkisi anlamlı (p < 0,001): CNN −4,7 puan [−5,6; −3,8]; 40 Mel 20 dB'de −29,4 [−30,7; −28,0]; gürültüyle eğitim 20 dB'de −20,2 [−21,3; −19,2]; tam veri + büyük model −14,3 [−15,3; −13,3].
- **Kişisel kümeler:** K1→K2 −0,2 [−4,8; +4,1] ve K1→K4 −3,5 [−7,9; +1,1] anlamlı değil (21 cümle küçük bir örneklem); K1→K3 +5,1 [+0,3; +9,9] (bağımsız bootstrap, cümleler farklı).
- **Harf analizi (D8, CV testi):** En zor harfler p (%47; en çok k ve b ile karışıyor), ğ (%45, hatalarının %41'i silme), h, f, v (%41–42); en kolaylar ş, a, s. En sık karışmalar e↔i, a↔e. Boşluk hatalarının %60'ı silme (kelime birleşmesi).
- **Sözlük dışı kelimeler:** K1–K4'te eğitim metinlerinde hiç geçmeyen 62 kelimenin %23'ü, geçenlerin %47'si tam doğru: model kelimeleri harf harf kuruyor.
- **Rapor:** Kapak, içindekiler (sayfa numaraları PDF'ten otomatik), 6 numaralı denklem, 7 şekil, 6 tablo, 19 kaynak (hepsi metinde atıflı). Biçim: TNR 12 (tablolar ve şekil yazıları dahil), tek satır aralığı; kapak ve içindekiler hariç 10 sayfa. Yönergedeki bağlantının gerçek hedefi PDF'ten çıkarıldı (GitHub deposu) ve [14] olarak eklendi.

---

## Aşama 8 – Rapor son biçim ve sürüm 1.0 (7 Aralık 2026)

- **Rapor:** Model mimarisi şekli (katman katman tensör boyutları) ve Gantt biçiminde proje takvimi eklendi; takvim tablosu kaldırıldı, boş Ekim–Kasım dönemi kesik eksenle kısaltıldı. Teslim tarihi 27 Aralık, teslime hazır 25 Aralık olarak planlandı.
- **Etkileşim:** İçindekiler başlıklara, metindeki [n] atıfları kaynakçaya bağlandı; 19 kaynağın başlıkları doi / yayın sayfasına gömülü bağlantı. Ham adresler metinden çıkarıldı.
- **Depo:** README tüm sonuçlarla güncellendi; sunum ve canlı demo senaryosu (`docs/DEMO.md`) yazıldı; demo çıktıları (kişisel ses) `.gitignore`'a eklendi.
- **Sürüm 1.0:** Kalan süre (8–25 Aralık) raporun gözden geçirilmesi ve sunum provasına ayrıldı.

---

## Aşama 9 – Teslim tarihinin güncellenmesi ve rapor düzeltmeleri (14 Aralık 2026)

- **Takvim:** Ön raporun teslim tarihi 15 Aralık 2026 olarak güncellendi (Aşama 8'deki plan: teslim 27 Aralık, teslime hazır 25 Aralık). Gantt şemasının satırları korunarak kalan işler 8–14 Aralık aralığına sıkıştırıldı: rapor gözden geçirme 8–11, sunum ve demo provası 12, son kontrol 13, yedek gün 14 Aralık. Bu tarihten önceki sürüm kayıtlarındaki "27 Aralık" ifadeleri o günkü planı yansıtır.
- **Deney numaraları:** Raporda model deneyleri D1–D6 olarak ardışık numaralandı (depo kodları: D1, D3, D4, D5, D9, D8). Klasör adları ve önceki sürüm kayıtları değişmedi; eşleme rapordaki Tablo 3'te ve `analiz/rapor_sekilleri.py` içindeki `RAPOR_KODU` sözlüğünde.
- **Rapor düzeltmeleri:** K3/K4 CER karışıklığı ve Denklem (2) atfı düzeltildi; konuşmacı bağımsızlığı ve K2 (gürültü bastırması) sınırlılıkları açıkça yazıldı; çöp adam karikatürü rapordan çıkarıldı (sunumda kullanılabilir); "3.1. Kilometre Taşları ve Tarihleri" eklendi; [14], [15], [17] kaynaklarına URL, yıl ve erişim tarihi eklendi.
- **Biçim:** Tüm metin (kapak, içindekiler, sayfa numaraları dahil) Times New Roman 12 punto, tek satır aralığı; PDF'e gerçek Times New Roman gömülü; kapak ve içindekiler hariç 10 sayfa. Rapor şekillerindeki yazılar da Times New Roman.
- **Depo temizliği:** Raporda yer almayan dosyalar kaldırıldı: çöp adam karikatürü (`docs/karikaturler/`), kullanılmayan Whisper karşılaştırma betiği (`whisper_referans.py`, depo kodu D7) ve hiç çalıştırılmayan Colab başlangıç defteri (`Baslangic.ipynb`). İlgili anlatımlar README, CALISTIR, DEMO, TEKNIK_NOTLAR ve DOGRULAMA dosyalarından çıkarıldı; dosyalar sürüm geçmişinde duruyor.
