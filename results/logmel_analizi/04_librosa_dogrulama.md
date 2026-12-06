# Log-Mel uygulamasının librosa ile doğrulanması

librosa 1.0.1, NumPy 2.5.4, 61 kayıt (K1 + Common Voice test).

| | Filtre bankası en büyük fark | Çerçeve sayıları | Karşılaştırılan hücre | En büyük fark (dB) | Ortalama fark (dB) | %99 dilim (dB) | librosa varsayılanlarıyla ort. fark (dB) |
|---|---|---|---|---|---|---|---|
| 40 Mel | 0.0e+00 | aynı | 680,515 | 7.6e-06 | 5.9e-07 | 3.8e-06 | 22.1 |
| 80 Mel | 0.0e+00 | aynı | 1,360,911 | 7.6e-06 | 6.6e-07 | 7.6e-06 | 19.4 |

Eşdeğer ayarlarda kalan fark yalnız kayan nokta yuvarlamasından gelir (librosa hesabı float32 yapar).
librosa varsayılanları (center=True, Slaney Mel, Slaney normalleştirme) ise dB cinsinden belirgin biçimde farklı sonuç verir ve yaklaşık 3 fazla çerçeve üretir (kenar doldurması).
