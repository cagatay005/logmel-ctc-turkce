# İlk gerçek ses kayıtları

Üç orijinal M4A kayıt değiştirilmeden analiz için 16 kHz, tek kanal PCM16 WAV kopyaları üretildi. Kaynaklar 48 kHz tek kanaldır.

| Kayıt | Süre (s) | Tepe (dBFS) | RMS (dBFS) |
|---|---:|---:|---:|
| 194237 | 3.264 | -4.79 | -25.59 |
| 194250 | 2.987 | -6.28 | -25.34 |
| 194258 | 2.944 | -6.52 | -24.81 |

Dönüştürülmüş kayıtlarda tam dijital ölçeğe yaklaşan örnek (mutlak genlik ≥ 0,999) bulunmadı. Bu, kaynak kayıtta hiçbir bozulma olmadığını kanıtlamaz. Grafiklerde başlangıç ve bitişte düşük enerjili bölümler görülüyor; şimdilik kırpılmadı.

Her kayıt için 40 ve 80 Mel bantlı analiz üretildi. Gürültü karşılaştırmasında 80 Mel, 25 ms pencere, 10 ms adım ve tüm panellerde aynı renk ölçeği kullanıldı. Orijinal kayıt tamamen gürültüsüz kabul edilmez. SNR orijinal kaydın tüm süre üzerindeki gücüne göre tanımlıdır. Gürültü artırıldıkça düşük enerjili alanların üzeri örtülüyor; bu görsel etki tek başına tanıma başarımı ölçümü değildir.

20/10/0 dB ve 42/43/44 tohumları için toplam 27 SNR kontrolü yapıldı; hedeflerden sapma 0,001 dB altında. Grafik yalnızca 42 tohumunu gösterir. Gürültülü sinyaller kayan noktalı bellekte analiz edildi; kırpılarak WAV dosyasına yazılmadı.

## Doğrulanmış metinler

Metinler kullanıcı tarafından doğrulandı. Kullanılacak dosya: `data/ilk_kayitlar/manifest.csv`.

| Kayıt | Doğru metin |
|---|---|
| 194237 | bugün hava oldukça güzel |
| 194250 | proje için ses kayıtları alıyorum |
| 194258 | projemin güzel olacağına inanıyorum |

Üç kayıt için dosya okuma, Türkçe karakter sözlüğü ve CTC uzunluk koşulları doğrulandı. Kayıtlar `personal` bölmesinde tutuluyor.

## Sonraki aşama

Eğitilmiş konuşma modeli bulunmadığından WER/CER henüz hesaplanmadı. Bu kayıtlar kişisel dış test içindir; train/val/test diye üçe bölmek aynı konuşmacının bölmeler arasında bulunmasına neden olur. Transkripsiyonlu ayrı eğitim ve doğrulama verileri hazırlanmalıdır.
