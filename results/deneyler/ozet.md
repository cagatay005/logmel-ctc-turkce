Hata oranları yüzde (%) olarak verilmiştir.

| deney | aciklama | parametre | donem | en_iyi_donem | egitim_dk | val_CER | test_temiz_WER | test_temiz_CER | test_RTF | test_temiz_WER_sozluk | test_temiz_CER_sozluk | test_20dB_WER | test_20dB_CER | test_10dB_WER | test_10dB_CER | test_0dB_WER | test_0dB_CER | manifest_WER | manifest_CER | manifest_WER_sozluk |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| D1_temel | CNN-BiLSTM-CTC, 80 Mel, 10 ms | 1196511 | 22 | 17 | 63.0 | 36.7 | 97.0 | 43.0 | 0.003656254988603176 | 93.0 | 44.2 | 100.0 | 90.4 | 100.0 | 90.7 | 100.0 | 90.9 | 100.0 | 85.9 | 100.0 |
| D3_40mel | CNN-BiLSTM-CTC, 40 Mel, 10 ms | 868831 | 28 | 23 | 45.0 | 34.9 | 95.7 | 40.6 | 0.002408312993175238 | 91.8 | 42.1 | 101.5 | 61.0 | 101.0 | 74.0 | 100.4 | 83.1 | 100.0 | 41.3 | 100.0 |
| D4_20ms | CNN-BiLSTM-CTC, 80 Mel, 20 ms | 1196511 | 29 | 24 | 38.5 | 35.0 | 95.6 | 41.9 | 0.001953777386719991 | 91.3 | 43.5 | 100.0 | 97.5 | 100.0 | 99.5 | 100.0 | 99.5 | 100.0 | 79.3 | 100.0 |
| D5_cnnsiz | BiLSTM-CTC, 80 Mel, 10 ms | 618271 | 40 | 37 | 171.6 | 40.5 | 97.9 | 47.7 | 0.009133291613327767 | 94.4 | 49.2 | 100.0 | 88.3 | 100.0 | 95.6 | 100.0 | 98.1 | 100.0 | 75.0 | 100.0 |
| D9_gurultulu_egitim | D3 + gürültüyle eğitim (SNR 0–30 dB) | 868831 | 40 | 39 | 98.0 | 32.9 | 92.2 | 38.8 | 0.002285935654116586 | 87.8 | 39.7 | 94.0 | 40.8 | 97.2 | 45.8 | 99.4 | 58.1 | 84.6 | 39.1 | 84.6 |
| D8_gelistirilmis | Büyük CNN-BiLSTM-CTC, 40 Mel, tam veri, gürültüyle eğitim, LR azaltma | 4363135 | 40 | 40 | 199.1 | 17.4 | 71.2 | 24.6 | 0.0019731347415194844 | 64.4 | 25.9 | 74.0 | 26.8 | 80.5 | 32.7 | 91.6 | 47.1 | 69.2 | 14.1 | 46.2 |
