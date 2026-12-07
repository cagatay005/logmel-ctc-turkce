# İstatistiksel anlamlılık ve harf analizi

Eşleştirilmiş bootstrap, 2000 tekrar, cümle düzeyinde. Fark = B − A (CER puanı).

## Common Voice testi

| Etken | A → B | Koşul | CER A | CER B | Fark | %95 GA | p |
|---|---|---|---|---|---|---|---|
| CNN katmanı | D5 → D1 | temiz | 47,8 | 43,1 | -4,7 | [-5,6; -3,8] | p < 0,001 |
| 40 Mel (80 yerine) | D1 → D3 | temiz | 43,1 | 40,6 | -2,5 | [-3,3; -1,6] | p < 0,001 |
| 40 Mel (80 yerine) | D1 → D3 | 20dB | 90,4 | 61,1 | -29,4 | [-30,7; -28,0] | p < 0,001 |
| Gürültüyle eğitim | D3 → D9 | temiz | 40,6 | 38,9 | -1,7 | [-2,6; -0,9] | p < 0,001 |
| Gürültüyle eğitim | D3 → D9 | 20dB | 61,1 | 40,8 | -20,2 | [-21,3; -19,2] | p < 0,001 |
| Gürültüyle eğitim | D3 → D9 | 0dB | 83,1 | 58,1 | -24,9 | [-25,9; -24,0] | p < 0,001 |
| Tam veri + büyük model | D9 → D8 | temiz | 38,9 | 24,6 | -14,3 | [-15,3; -13,3] | p < 0,001 |
| Tam veri + büyük model | D9 → D8 | 20dB | 40,8 | 26,8 | -14,1 | [-15,0; -13,1] | p < 0,001 |

## Kişisel kayıtlar (D8, temiz)

K2 ve K4 K1 ile aynı 21 cümleyi içerir (eşleştirilmiş); K3 farklı cümleler içerdiğinden bağımsız bootstrap.

| A → B | Yöntem | CER A | CER B | Fark | %95 GA | p |
|---|---|---|---|---|---|---|
| K1_sessiz → K2_gurultulu | eşleştirilmiş | 14,7 | 14,4 | -0,2 | [-4,8; 4,1] | p = 0,950 |
| K1_sessiz → K4_yapay_ses | eşleştirilmiş | 14,7 | 11,1 | -3,5 | [-7,9; 1,1] | p = 0,134 |
| K1_sessiz → K3_ikinci_konusmaci | bağımsız | 14,7 | 19,8 | 5,1 | [0,3; 9,9] | p = 0,041 |

## Harf analizi (D8, CV testi, temiz; 15271 referans karakter)

Toplam: 2302 değiştirme, 1126 silme, 327 ekleme.

| Grup | N | Hata oranı (S+D)/N | Silme payı |
|---|---|---|---|
| Ünlü | 5815 | %20,2 | %28,8 |
| Patlamalı | 2664 | %24,0 | %25,0 |
| Sürtünmeli | 1157 | %23,5 | %26,1 |
| Akıcı | 3683 | %23,8 | %32,8 |
| ğ | 132 | %44,7 | %40,7 |
| Boşluk | 1820 | %22,4 | %60,3 |

**En zor harfler:** p %47,4, ğ %44,7, h %41,5, f %41,5, v %40,5, c %38,5

**En kolay harfler:** ç %19,4, b %19,3, ş %17,0, a %13,1, s %10,4

**En sık karışanlar (söylenen→yazılan):** e→i (65), i→e (60), e→a (53), a→e (41), n→m (38), a→ı (38), m→n (37), l→n (36), d→l (35), r→l (34), k→t (32), o→a (29)

## Sözlük dışı kelimeler (D8, K1–K4, temiz)

Eğitim metinlerinde geçen kelimeler: 209/447 tam doğru (%46,8). Hiç geçmeyenler: 14/62 tam doğru (%22,6).
