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

## K2 gürültülü ortam

| Model | temiz CER | 20dB CER | 10dB CER | 0dB CER | temiz WER | temiz CER (sözlükle) |
|---|---|---|---|---|---|---|
| D1 (80 Mel) | 77.5 | 88.8 | 89.4 | 88.0 | 100.0 | 77.5 |
| D3 (40 Mel) | 28.4 | 53.5 | 71.2 | 79.5 | 90.5 | 29.7 |
| D4 (20 ms) | 67.7 | 98.0 | 99.7 | 98.7 | 100.0 | 67.7 |
| D5 (CNN'siz) | 66.2 | 88.3 | 96.0 | 98.1 | 107.9 | 67.4 |
| D9 (D3 + gürültüyle eğitim) | 31.2 | 34.3 | 37.6 | 54.1 | 92.9 | 32.1 |
| D8 (nihai) | 14.4 | 17.1 | 21.7 | 38.6 | 57.1 | 15.0 |

## K3 ikinci konuşmacı

| Model | temiz CER | 20dB CER | 10dB CER | 0dB CER | temiz WER | temiz CER (sözlükle) |
|---|---|---|---|---|---|---|
| D1 (80 Mel) | 84.1 | 92.5 | 92.5 | 90.4 | 100.0 | 84.1 |
| D3 (40 Mel) | 37.6 | 64.7 | 74.5 | 81.4 | 103.1 | 39.1 |
| D4 (20 ms) | 71.4 | 96.2 | 99.8 | 99.3 | 100.0 | 71.6 |
| D5 (CNN'siz) | 72.1 | 88.8 | 96.6 | 98.5 | 100.0 | 72.5 |
| D9 (D3 + gürültüyle eğitim) | 35.1 | 39.8 | 47.7 | 59.1 | 98.5 | 35.5 |
| D8 (nihai) | 19.8 | 24.4 | 32.1 | 48.8 | 65.6 | 19.9 |

## K4 yapay ses (ElevenLabs)

| Model | temiz CER | 20dB CER | 10dB CER | 0dB CER | temiz WER | temiz CER (sözlükle) |
|---|---|---|---|---|---|---|
| D1 (80 Mel) | 69.5 | 92.3 | 91.7 | 92.9 | 100.0 | 69.5 |
| D3 (40 Mel) | 22.8 | 43.2 | 74.4 | 84.1 | 86.5 | 25.5 |
| D4 (20 ms) | 61.5 | 98.2 | 99.9 | 99.7 | 100.8 | 62.4 |
| D5 (CNN'siz) | 57.3 | 87.7 | 95.8 | 98.0 | 105.6 | 58.3 |
| D9 (D3 + gürültüyle eğitim) | 26.8 | 29.4 | 35.0 | 52.9 | 92.9 | 29.3 |
| D8 (nihai) | 11.1 | 12.3 | 18.2 | 39.7 | 46.8 | 13.7 |

## K1, 7,5 kHz üstü kesilmiş

| Model | temiz CER | temiz WER | temiz CER (sözlükle) |
|---|---|---|---|
| D1 (80 Mel) | 63.9 | 100.8 | – |
| D3 (40 Mel) | 31.5 | 92.1 | – |
| D4 (20 ms) | 49.5 | 104.0 | – |
| D5 (CNN'siz) | 52.8 | 103.2 | – |

## Sınırlı cümle modu (transcribe --cumleler)

Model çıktısı aday listesindeki en yakın cümleye (CER) eşlenir: K3 için 36, diğer kümeler için 21 cümle. Tablo: doğru cümle bulunan kayıt sayısı. "Emin değilim" yanıtları yanlış sayılır.

**K1 sessiz oda**

| Model | temiz | 20 dB | 10 dB | 0 dB |
|---|---|---|---|---|
| D1 (80 Mel) | 0/21 | 0/21 | 0/21 | 0/21 |
| D3 (40 Mel) | 20/21 | 1/21 | 0/21 | 0/21 |
| D4 (20 ms) | 0/21 | 0/21 | 0/21 | 0/21 |
| D5 (CNN'siz) | 0/21 | 0/21 | 0/21 | 0/21 |
| D9 (D3 + gürültüyle eğitim) | 21/21 | 17/21 | 12/21 | 0/21 |
| D8 (nihai) | 21/21 | 21/21 | 20/21 | 13/21 |

**K2 gürültülü ortam**

| Model | temiz | 20 dB | 10 dB | 0 dB |
|---|---|---|---|---|
| D1 (80 Mel) | 0/21 | 0/21 | 0/21 | 0/21 |
| D3 (40 Mel) | 21/21 | 8/21 | 0/21 | 0/21 |
| D4 (20 ms) | 1/21 | 0/21 | 0/21 | 0/21 |
| D5 (CNN'siz) | 1/21 | 0/21 | 0/21 | 0/21 |
| D9 (D3 + gürültüyle eğitim) | 21/21 | 21/21 | 19/21 | 6/21 |
| D8 (nihai) | 21/21 | 21/21 | 21/21 | 18/21 |

**K3 ikinci konuşmacı**

| Model | temiz | 20 dB | 10 dB | 0 dB |
|---|---|---|---|---|
| D1 (80 Mel) | 0/20 | 0/20 | 0/20 | 0/20 |
| D3 (40 Mel) | 18/20 | 1/20 | 0/20 | 0/20 |
| D4 (20 ms) | 1/20 | 0/20 | 0/20 | 0/20 |
| D5 (CNN'siz) | 0/20 | 0/20 | 0/20 | 0/20 |
| D9 (D3 + gürültüyle eğitim) | 19/20 | 16/20 | 11/20 | 4/20 |
| D8 (nihai) | 20/20 | 20/20 | 20/20 | 12/20 |

**K4 yapay ses (ElevenLabs)**

| Model | temiz | 20 dB | 10 dB | 0 dB |
|---|---|---|---|---|
| D1 (80 Mel) | 0/21 | 0/21 | 0/21 | 0/21 |
| D3 (40 Mel) | 21/21 | 18/21 | 0/21 | 0/21 |
| D4 (20 ms) | 2/21 | 0/21 | 0/21 | 0/21 |
| D5 (CNN'siz) | 4/21 | 0/21 | 0/21 | 0/21 |
| D9 (D3 + gürültüyle eğitim) | 21/21 | 21/21 | 21/21 | 8/21 |
| D8 (nihai) | 21/21 | 21/21 | 21/21 | 19/21 |

## Ortak 5 cümle (16–20), D8, temiz

K3 farklı cümleler de içerdiği için kümeler bu 5 ortak cümlede ayrıca karşılaştırılır.

| Küme | CER | WER |
|---|---|---|
| K1 sessiz oda | 10.7 | 57.7 |
| K2 gürültülü ortam | 12.3 | 46.2 |
| K3 ikinci konuşmacı | 22.5 | 65.4 |
| K4 yapay ses (ElevenLabs) | 4.8 | 30.8 |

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

## D8 — K2 gürültülü ortam, cümle cümle (temiz)

Sözlük düzeltmesi: 14 kelimeyi iyileştirdi, 10 kelimeyi bozdu.

| # | CER | Söylenen | Model çıktısı | Sözlükle |
|---|---|---|---|---|
| 01 | 19 | sabah kahvaltısında peynir ve zeytin yedim | sabahkavaksında peyenir vezeyti yedim | sabahkavaksında peynir vezeyti yedim |
| 02 | 4 | şehir dışına çıkmadan önce valizimi hazırladım | şehir dışına çıkmadan önce vadizime hazırladım | şehir dışına çıkmadan önce dizime hazırladım |
| 03 | 16 | bugün hava tahmin edilenden daha soğuk | bugün havatamin edelenden dahazsoğl | bugün havatamin gelenden dahazsoğl |
| 04 | 22 | yeni açılan kafede güzel bir kahve içtik | yeni açılan kafede güzellikavecdik | yeni açılan kalede güzellikavecdik |
| 05 | 2 | bilim insanları yeni bir araştırma yayınladı | belim insanları yeni bir araştırma yayınladı | benim insanları yeni bir araştırma yayınladı |
| 06 | 5 | arkadaşımın bilgisayarında bir sorun oluştu | arkadaşının bilgi sayarında bir sorun oluştu | arkadaşının bilgi hayatında bir sorun olmuştu |
| 07 | 5 | akşam eve giderken markete uğrayacağım | akşam eve giderken markede urayacağım | akşam eve giderken markete arayacağım |
| 08 | 22 | fotoğraf çekmek için güzel bir manzara buldum | hotoaraf çekme için güzelle nanzara buldu o | fotoğraf çekme için güzelle manzara buldu o |
| 09 | 8 | bazen küçük değişiklikler büyük sonuçlar doğurur | mazen küçük değişiklikler büyk sonuclar doğrur | bazen küçük değişiklikler büyük sonuçlar doğru |
| 10 | 23 | üniversitede farklı bölümlerden öğrencilerle tanıştım | önüversikede farkkı öönlerden öğrencelerle anaşlım | önüversikede farklı günlerden öğrencelerle adaşım |
| 11 | 14 | geçen ay yeni bir müzik aleti almaya karar verdim | geçen aiyeni bir mezi kalete almaya karar verdin | geçen yeni bir bezi kaleme almaya karar verdin |
| 12 | 19 | bugün yapılacak işlerimi bir listeye yazdım | bugün yapılacak içlerimeleri isteye yazdımı | bugün yapılacak içlerimeleri isteye yazdığı |
| 13 | 22 | sabah güneş ışığı odamın içine doldu | sabah yüneçlişe odamı içine doldu | sabah yüneçlişe adamı içine doldu |
| 14 | 11 | yeni bir deney yapmak için gerekli malzemeleri topladık | yeni bir denen yapmak için gerekli mazemeleri topladırkadı | yeni bir denen yapmak için gerekli malzemeleri topladırkadı |
| 15 | 18 | gelecekte kendi yazılım projelerimi geliştirmek istiyorum | gelecekde kendi yazının prajelerimi gerirtirmek istiyormasa | gelecekte kendi yapının prajelerimi gerirtirmek istiyormasa |
| 16 | 4 | bugün hava oldukça güzel | bugün hava oldukça güzell | bugün hava oldukça güzel |
| 17 | 15 | bugün kendime yeni hedefler belirlemek istiyorum | bugün kendime yeneedefler verinemek istiyorum | bugün kendime yeneedefler verilecek istiyorum |
| 18 | 6 | yarın arkadaşlarımla buluşacağım | yarın arkadaşlarımda buluşacağı | yarın arkadaşlarımla buluşacağım |
| 19 | 17 | şu anda yeni bir şey öğrenmeye çalışıyorum | şağınla yeni bir şey öğrenmeye çalışıyorum at | kadınla yeni bir şey öğrenmeye çalışıyorum at |
| 20 | 15 | hafta sonu güzel vakit geçirmek istiyorum | afta sonu güzel vakit geçirmek isteyorum olu | ata sonu güzel vakit geçirmek istiyorum onu |
| 21 | 30 | pijamalı hasta yağız şoföre çabucak güvendi | tecamalaazıta yağsofere çabucak güvendi | tecamalaazıta yağsofere çabucak güvendi |

## D8 — K3 ikinci konuşmacı, cümle cümle (temiz)

Sözlük düzeltmesi: 18 kelimeyi iyileştirdi, 20 kelimeyi bozdu.

| # | CER | Söylenen | Model çıktısı | Sözlükle |
|---|---|---|---|---|
| 16 | 8 | bugün hava oldukça güzel | bugün avı oldukça güzel | bugün adı oldukça güzel |
| 17 | 17 | bugün kendime yeni hedefler belirlemek istiyorum | bugünfendime yenedeflar bendirlemek istiyorum | bugünfendime yenedeflar belirlemek istiyorum |
| 18 | 9 | yarın arkadaşlarımla buluşacağım | yarın arkadaşlarında buluşacağim | yarın arkadaşlarından buluşacağım |
| 19 | 40 | şu anda yeni bir şey öğrenmeye çalışıyorum | şu anda yeni biki ödameti dişorum | şu anda yeni iki ödemeyi diyorum |
| 20 | 29 | hafta sonu güzel vakit geçirmek istiyorum | dasana güzealvakip getimek istiyorum | hasana güzealvakip getirmek istiyorum |
| 22 | 11 | bir plan yapmadan önce bütün ayrıntıları düşünmemeye çalışırım | bir plan yapmadan enci bitin ayrıntırlır düşünmemeye çalışırım | bir plan yapmadan genci bitkin ayrıntılı düşünmeye çalışırım |
| 23 | 25 | bazen karar vermek düşündüğümden daha zor olabiliyor | badan karar vermek düşününden dazıroğubiliyor | bazan karar vermek düşünürden dazıroğubiliyor |
| 24 | 22 | çocukken en sevdiğim şey arkadaşlarımla dışarıda oynamaktı | çocukgel ensediğimki arkadaşlanını dışarda oynamaktı | çocukken ensediğimki arkadaşlarını dışarıda oynamak |
| 25 | 29 | bir şey başardığımda kendimle gurur duyuyorum | bir şey başardım ve kennimle dorunduyorm | bir şey başardın ve benimle dorunduyorm |
| 26 | 17 | son zamanlarda daha fazla kitap okumak istiyorum | son lamanlarda daha fazlikte bokumak isiyorum | son zamanlarda daha fizikte okumak istiyorum |
| 27 | 17 | geçen gün uzun zamandır görmediğim biriyle karşılaştım | geçen gün uzun lamanlır görmediğim bilini kaçlaştım | geçen gün uzun zamanlar görmediğim birini yaklaştım |
| 28 | 23 | yağmurlu havalarda dışarıda vakit geçirmek hoşuma gidiyor | yamurla habalar de dişadavıgit geçirme koşuma gidiyor | yumurta havalar de dişadavıgit geçirmek hoşuma gidiyor |
| 29 | 12 | insanların farklı düşüncelere sahip olması bence çok kötü | insanları fadlı düşünceleri sahipb olması bendi çok kötü | insanları adlı düşünceleri sahip olması bendi çok kötü |
| 30 | 19 | akşamları biraz müzik dinleyerek dinlenmeyi seviyorum | akşamları biran müzikdinlerek nilen meseviyorum | akşamları biran müzikdinlerek bilen seviyorum |
| 31 | 12 | bugün yapmam gereken birkaç işi henüz tamamlayamadım | bu gen yapmam gereken birkaç işi henü sanamlayamadımı | bu ben yapmam gereken birkaç işi henüz sanamlayamadımı |
| 32 | 21 | yeni bir mekan keşfetmek her zaman hoşuma gider | yene bir mekalkeiş etmek her zamanlaşıma gide | yere bir mekalkeiş etmek her zamanlama gider |
| 33 | 40 | gelecekte görmek istediğim birçok farklı yer var | gezcidli görmek idedim bir sepfakbi yerı va | gezcidli görmek dedim bir sepfakbi yer va |
| 34 | 16 | bir yere yetişmem gerektiğinde genellikle geç kalıyorum | bir yeledişmam gerektiğinle genellikle geç kalıyor | bir yeledişmam gerektiğini genellikle geç kalıyor |
| 35 | 15 | sabah uyandığımda ilk iş olarak telefonuma bakıyorum | saba uyandımda git iş olarak telefanıma bakıyorum | sana yanımda git iş olarak telefanıma bakıyorum |
| 36 | 12 | bazen küçük şeyler bile günümü güzelleştirebiliyor | bazen içi şeyler bile gönümü üzelleştirebiliyor | bazen içi şeyler bile önümü üzelleştirebiliyor |

## D8 — K4 yapay ses (ElevenLabs), cümle cümle (temiz)

Sözlük düzeltmesi: 10 kelimeyi iyileştirdi, 16 kelimeyi bozdu.

| # | CER | Söylenen | Model çıktısı | Sözlükle |
|---|---|---|---|---|
| 01 | 24 | sabah kahvaltısında peynir ve zeytin yedim | sabak avolksında peynirmeze ytin yedim | sabah avolksında peynirmeze itin yedim |
| 02 | 2 | şehir dışına çıkmadan önce valizimi hazırladım | şeyir dışına çıkmadan önce valizimi hazırladım | şeyi dışına çıkmadan önce valiliği hazırladım |
| 03 | 8 | bugün hava tahmin edilenden daha soğuk | bugün havatahmin edilenden daha solk | bugün havatahmin dilinden daha soluk |
| 04 | 18 | yeni açılan kafede güzel bir kahve içtik | iyini açılan kafede güzel mikave iştik | işini açılan kafese güzel ilave işti |
| 05 | 2 | bilim insanları yeni bir araştırma yayınladı | bilim insanları yeni bir alaştırma yayınladı | bilim insanları yeni bir araştırma yayınladı |
| 06 | 14 | arkadaşımın bilgisayarında bir sorun oluştu | arkadaşımın bir yiyarında bir soru oluştu | arkadaşımın bir civarında bir soru olmuştu |
| 07 | 5 | akşam eve giderken markete uğrayacağım | akşım ele giderken markete uğrayacağım | akşam ele giderken markete uğrayacağımı |
| 08 | 9 | fotoğraf çekmek için güzel bir manzara buldum | sotaraf çekmek için güzel bir mazara buldum | taraf ekmek için güzel bir pazara buldum |
| 09 | 15 | bazen küçük değişiklikler büyük sonuçlar doğurur | bağzan küçük değişdikler büyük sonuşlar doğrur | bazan küçük değişdikler büyük sonuçlar doğru |
| 10 | 9 | üniversitede farklı bölümlerden öğrencilerle tanıştım | önüvertede farklı bölümlerden öğrencilerle talıştım | önüvertede farklı bölümlerden öğrenciler çalıştım |
| 11 | 18 | geçen ay yeni bir müzik aleti almaya karar verdim | yacanay yeni bir müz galet almaya karar verdim | bacanak yeni bir yüz gayet almaya karar verdim |
| 12 | 19 | bugün yapılacak işlerimi bir listeye yazdım | bugün yapılca giçlerim bilişteye yazdım | bugün yapılsa dilerim bilişteye yazdım |
| 13 | 19 | sabah güneş ışığı odamın içine doldu | sabah güneşişi odamı içne doldu | sabah güneşin adamı içine doldu |
| 14 | 9 | yeni bir deney yapmak için gerekli malzemeleri topladık | yeni bildenen yapmak için gerekli mazemeleri toplalık | yeni bilmeden yapmak için gerekli malzemeleri topladı |
| 15 | 9 | gelecekte kendi yazılım projelerimi geliştirmek istiyorum | gelecekde kendi yazılın poycelerimi geliştirmek istiyorum | gelecekte kendi yazılı poycelerimi geliştirme istiyorum |
| 16 | 4 | bugün hava oldukça güzel | bugün haba oldukça güzel | bugün hala oldukça güzel |
| 17 | 4 | bugün kendime yeni hedefler belirlemek istiyorum | bugün kendime yeninedefler belirlemek istiyorum | bugün kendime yeninedefler belirlemek istiyorum |
| 18 | 9 | yarın arkadaşlarımla buluşacağım | yarın arkadaşlarımmı buluşcağım | yarın arkadaşlarım buluşacağım |
| 19 | 5 | şu anda yeni bir şey öğrenmeye çalışıyorum | şuandaa yeni bir şey öğrenmeye çalışıyorum | şundan yeni bir şey öğrenmeye çalışıyorum |
| 20 | 2 | hafta sonu güzel vakit geçirmek istiyorum | hafta sona güzel vakit geçirmek istiyorum | hafta sona güzel vakit geçirmek istiyorum |
| 21 | 28 | pijamalı hasta yağız şoföre çabucak güvendi | bü yamalı hastayaz yopara çabucak güvende | bü yaralı hastaya para çabucak güvende |

