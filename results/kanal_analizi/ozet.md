# Kanal uyumsuzluğu analizi

Kaynak: 150 Common Voice eğitim, 40 test kaydı ve 21 K1 kaydı. Betik: `analiz/kanal_uyumsuzlugu.py`.

## Bant enerjileri (ortalama güç, dB)

| Kaynak | 0–1 kHz | 1–3 kHz | 3–6 kHz | 6–7 kHz | 7–7.5 kHz | 7.5–8 kHz |
|---|---|---|---|---|---|---|
| Common Voice eğitim | 8.5 | -5.7 | -12.7 | -15.9 | -23.2 | -79.0 |
| Common Voice test | 11.2 | -4.1 | -14.3 | -19.5 | -25.2 | -71.4 |
| K1 (telefon, sessiz oda) | 8.4 | -14.4 | -20.2 | -23.7 | -24.4 | -33.9 |

## K1 kayıtlarının log-Mel sapması (eğitim ortalaması/std ile z-skoru)

| | 7 kHz üstü bant | Bu bantlarda eğitim std (dB) | Diğer bantlarda std (dB) | Ortalama z | En büyük z | \|z\|>4 hücre (üst bantlar) |
|---|---|---|---|---|---|---|
| 80 Mel | 3 | 13.0 | 18.9 | 4.6 | 11.5 | %29 |
| 40 Mel | 1 | 20.1 | 18.5 | 0.8 | 0.8 | %0 |

## Neden-sonuç denetimi: 7,5 kHz üstünü kesmek

| Model | Mel | CV test CER | K1 CER | K1 kesilmiş CER | Değişim |
|---|---|---|---|---|---|
| D1_temel | 80 | 43.0 | 78.7 | 63.9 | -14.8 |
| D4_20ms | 80 | 41.9 | 71.8 | 49.5 | -22.3 |
| D5_cnnsiz | 80 | 47.7 | 66.0 | 52.8 | -13.2 |
| D3_40mel | 40 | 40.6 | 31.2 | 31.5 | +0.3 |
