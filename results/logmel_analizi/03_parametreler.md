# Log-Mel parametre taraması

## 1) Pencere uzunluğu: zaman–frekans ödünleşimi

Yapay sinyal: 1000 Hz + 1120 Hz tonlar (120 Hz ara) ve 15 ms arayla iki tık. Çukur derinliği > 3 dB ise iki olay ayrılmış sayılır.

| Pencere | Frekans çözünürlüğü (Hz) | Zaman çözünürlüğü (ms) | Ton çukuru (dB) | Tık çukuru (dB) | Tonlar | Tıklar |
|---|---|---|---|---|---|---|
| 10 ms | 100 | 10 | 0.0 | 100.0 | birleşik | ayrık |
| 25 ms | 40 | 25 | 12.1 | 0.0 | ayrık | birleşik |
| 50 ms | 20 | 50 | 42.4 | 0.0 | ayrık | birleşik |

## 2) Maliyet (10 s ses, NumPy, tek çekirdek)

| Pencere (ms) | Adım (ms) | Mel | FFT | Çerçeve/s | Değer/s | Hesap (ms / ses s) |
|---|---|---|---|---|---|---|
| 25 | 10 | 80 | 512 | 99.8 | 7984 | 0.47 |
| 25 | 10 | 40 | 512 | 99.8 | 3992 | 0.36 |
| 25 | 20 | 80 | 512 | 49.9 | 3992 | 0.23 |
| 10 | 10 | 80 | 256 | 100.0 | 8000 | 0.23 |
| 50 | 10 | 80 | 1024 | 99.6 | 7968 | 0.88 |

## 3) Gürültünün öznitelikleri bozması

40 CV test kaydı, eğitim std'si 150 eğitim kaydından. Değerler: ortalama |Δ| / std (z birimi).

| Mel | 20 dB | 10 dB | 0 dB | 20 dB'de \|Δ\|>1 std hücre |
|---|---|---|---|---|
| 40 | 0.61 | 0.93 | 1.33 | %21 |
| 64 | 0.89 | 1.25 | 1.70 | %22 |
| 80 | 0.92 | 1.29 | 1.73 | %23 |
| 128 | 1.04 | 1.41 | 1.87 | %24 |
