# İnternetten hazırlanan veri

Kaynak: [Common Voice 17 Türkçe açık kopyası](https://huggingface.co/datasets/ysdede/commonvoice_17_tr_fixed). Veri kartındaki lisans CC0-1.0. Kaynak sürüm bilgisi `source_card.json` içinde.

| Bölme | Kayıt | Dakika |
|---|---:|---:|
| train | 499 | 20.60 |
| val | 79 | 3.48 |
| test | 79 | 3.58 |

Bu alt küme hızlı geliştirme ve eğitim hattı kontrolü içindir. Yüksek doğruluklu genel Türkçe tanıma modeli için yeterli olduğu iddia edilmez.

Konuşmacı kimlikleri kaynakta yoktur. Kaynağın özgün bölmeleri korunmuştur; konuşmacı ayrılığı doğrulanamaz. `unknown` alanı gerçek bir kişi kimliği değildir. Aynı dosya ve aynı metnin bölmeler arasında tekrarları kontrol edildi. Kullanıcının üç kaydı bu veriye katılmadı; kişisel test olarak ayrı duruyor.

İndirilen 660 adaydan metin/süre filtrelerine uyan 657 kayıt seçildi. İndirme hatası yok. WAV biçimi 16 kHz, tek kanal PCM16. Kaynak, dosya SHA256 özeti, özgün metin ve kullanılan metin `provenance.json` ile `manifest.csv` dosyalarında belgelenmiştir.
