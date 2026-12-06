# Mel bandı sayısı ve FFT çözünürlüğü

Kutu aralığı = 16000 / FFT. "Tek kutulu": yalnız bir FFT kutusundan beslenen filtre. "Boş": hiçbir kutuya denk gelmeyen filtre.

| Mel bandı | FFT | Kutu aralığı (Hz) | İlk filtre tabanı (Hz) | Tek kutulu filtre | Boş filtre |
|---|---|---|---|---|---|
| 40 | 512 | 31.25 | 91.6 | 0 | 0 |
| 40 | 1024 | 15.62 | 91.6 | 0 | 0 |
| 64 | 512 | 31.25 | 56.4 | 1 | 0 |
| 64 | 1024 | 15.62 | 56.4 | 0 | 0 |
| 80 | 512 | 31.25 | 44.9 | 3 | 0 |
| 80 | 1024 | 15.62 | 44.9 | 0 | 0 |
| 96 | 512 | 31.25 | 37.3 | 9 | 0 |
| 96 | 1024 | 15.62 | 37.3 | 0 | 0 |
| 128 | 512 | 31.25 | 27.9 | 26 | 1 |
| 128 | 1024 | 15.62 | 27.9 | 1 | 0 |
