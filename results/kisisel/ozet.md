# Kişisel kayıtlarda sonuçlar

CER / WER (%), düşük olan iyi. Gürültülü koşullar: kayda yapay beyaz gürültü (tohum 42).

## K1 sessiz oda

| Model | temiz CER | 20dB CER | 10dB CER | 0dB CER | temiz WER | temiz CER (sözlükle) |
|---|---|---|---|---|---|---|
| D1 (80 Mel) | 78.7 | 89.6 | 90.7 | 89.7 | 100.0 | 78.8 |
| D3 (40 Mel) | 31.2 | 65.2 | 72.7 | 81.3 | 92.1 | 32.5 |
| D4 (20 ms) | 71.8 | 99.8 | 99.7 | 98.7 | 100.0 | 71.7 |
| D5 (CNN'siz) | 66.0 | 91.3 | 96.1 | 98.1 | 103.2 | 66.0 |
| D9 (D3 + gürültüyle eğitim) | 34.4 | 37.5 | 45.6 | 61.5 | 93.7 | 36.1 |
| D8 (nihai) | 14.7 | 18.3 | 28.0 | 47.2 | 62.7 | 15.0 |

## K1, 7,5 kHz üstü kesilmiş

| Model | temiz CER | temiz WER | temiz CER (sözlükle) |
|---|---|---|---|
| D1 (80 Mel) | 63.9 | 100.8 | – |
| D3 (40 Mel) | 31.5 | 92.1 | – |
| D4 (20 ms) | 49.5 | 104.0 | – |
| D5 (CNN'siz) | 52.8 | 103.2 | – |

## Sınırlı cümle modu (transcribe --cumleler)

Model çıktısı 21 cümlenin en yakınına (CER) eşlenir. Tablo: doğru cümle bulunan kayıt sayısı. "Emin değilim" yanıtları yanlış sayılır.

**K1 sessiz oda**

| Model | temiz | 20 dB | 10 dB | 0 dB |
|---|---|---|---|---|
| D1 (80 Mel) | 0/21 | 0/21 | 0/21 | 0/21 |
| D3 (40 Mel) | 20/21 | 1/21 | 0/21 | 0/21 |
| D4 (20 ms) | 0/21 | 0/21 | 0/21 | 0/21 |
| D5 (CNN'siz) | 0/21 | 0/21 | 0/21 | 0/21 |
| D9 (D3 + gürültüyle eğitim) | 21/21 | 17/21 | 12/21 | 0/21 |
| D8 (nihai) | 21/21 | 21/21 | 20/21 | 13/21 |

## D8 ve pangram

21. cümle ("Pijamalı hasta yağız şoföre çabucak güvendi") tam Common Voice eğitim verisinde birebir geçiyor. D8 bu veriyle eğitildiği için sonuç pangram dahil ve hariç verilir.

| Koşul | CER (dahil) | CER (hariç) | WER (dahil) | WER (hariç) |
|---|---|---|---|---|
| temiz | 14.7 | 14.8 | 62.7 | 63.3 |
| 20dB | 18.3 | 18.3 | 69.8 | 70.0 |
| 10dB | 28.0 | 27.0 | 79.4 | 79.2 |
| 0dB | 47.2 | 46.9 | 96.0 | 95.8 |

## D8 — K1 sessiz oda, cümle cümle (temiz)

Sözlük düzeltmesi: 8 kelimeyi iyileştirdi, 13 kelimeyi bozdu.

| # | CER | Söylenen | Model çıktısı | Sözlükle |
|---|---|---|---|---|
| 01 | 31 | sabah kahvaltısında peynir ve zeytin yedim | fabaka olsında peynemezeytin yedim | tabaka altında peynemezeytin yedim |
| 02 | 24 | şehir dışına çıkmadan önce valizimi hazırladım | eyirdişine çıkmadan önceva dizim azırladım | eyirdişine çıkmadan önce bizim hazırladım |
| 03 | 32 | bugün hava tahmin edilenden daha soğuk | bugün hal tamnedlenden das oldu | bugün hal tamnedlenden da oldu |
| 04 | 15 | yeni açılan kafede güzel bir kahve içtik | yeni açılan kafede güzel mek ave içtiki | yeni açılan kafese güzel pek ve içtiği |
| 05 | 18 | bilim insanları yeni bir araştırma yayınladı | benim insanları yeni ve araştırmayayımadı | benim insanları yeni ve araştırmayayımadı |
| 06 | 12 | arkadaşımın bilgisayarında bir sorun oluştu | arkadaşman bilgi sayarımda bir soru oluştu | arkadaştan bilgi hayatımda bir soru olmuştu |
| 07 | 8 | akşam eve giderken markete uğrayacağım | akşameve giderken markete orayacağım | akşameve giderken markete arayacağım |
| 08 | 11 | fotoğraf çekmek için güzel bir manzara buldum | otora çekme için güzel ber manzara buldum | otora çekme için güzel bir manzara buldum |
| 09 | 6 | bazen küçük değişiklikler büyük sonuçlar doğurur | bazen küçük değişiklikler büyük tonuşlar doğrur | bazen küçük değişiklikler büyük sonuçlar doğru |
| 10 | 21 | üniversitede farklı bölümlerden öğrencilerle tanıştım | münüversete de farlı berimlerden öğrencelerle kanlıştım | münüversete de farklı vehimlerden öğrencelerle çalıştım |
| 11 | 24 | geçen ay yeni bir müzik aleti almaya karar verdim | veçenaiyini bir müzikaret lmaya karar vardı | veçenaiyini bir müzikaret olmaya karar vardı |
| 12 | 5 | bugün yapılacak işlerimi bir listeye yazdım | bugün yapılacak işlerime bir isteye yazdım | bugün yapılacak işlerine bir isteye yazdım |
| 13 | 22 | sabah güneş ışığı odamın içine doldu | sabak güne şeşi odamı içinedoldu | sabah güne şeyi adamı içinedoldu |
| 14 | 7 | yeni bir deney yapmak için gerekli malzemeleri topladık | yeni bir dene yapmak için gerekli mazemelere topladıd | yeni bir dene yapmak için gerekli malzemeleri topladı |
| 15 | 9 | gelecekte kendi yazılım projelerimi geliştirmek istiyorum | gelecekte kendi yazanın rojelerimi geleştirmek istiyorum | gelecekte kendi yazarın rojelerimi geliştirme istiyorum |
| 16 | 12 | bugün hava oldukça güzel | bu gün hava oldukça güzeldi | bu gün hava oldukça güzeldi |
| 17 | 21 | bugün kendime yeni hedefler belirlemek istiyorum | bu gün kendime yenin defver ben öndemek istiyorum | bu gün kendime senin defter ben ödemek istiyorum |
| 18 | 3 | yarın arkadaşlarımla buluşacağım | yarın arkadaşlarımna buluşacağım | yarın arkadaşlarına buluşacağım |
| 19 | 7 | şu anda yeni bir şey öğrenmeye çalışıyorum | çağanda yeni bir şey öğrenmeye çalışıyorum | çağında yeni bir şey öğrenmeye çalışıyorum |
| 20 | 7 | hafta sonu güzel vakit geçirmek istiyorum | afta sonru güzel vakt geçirmek istiyorum | ata sonra güzel vakit geçirmek istiyorum |
| 21 | 12 | pijamalı hasta yağız şoföre çabucak güvendi | picamalı hasta yağız refere çabacak güvendi | pijamalı hasta yağız sefere çabucak güvendi |

