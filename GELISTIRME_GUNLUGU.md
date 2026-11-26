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
