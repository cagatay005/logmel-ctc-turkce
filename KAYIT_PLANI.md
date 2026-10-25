# Kişisel kayıt planı (K1–K3)

Aynı telefonu kullan, telefonu ağzından yaklaşık 20 cm uzakta tut. Her cümleyi **ayrı dosya** olarak kaydet ve aşağıdaki **sırayla** oku (betik dosyaları ada/zamana göre sıralayıp cümlelerle eşler). Kaydı başlattıktan sonra yarım saniye bekleyip konuş, bitince yarım saniye bekleyip durdur. Yanlış okursan o dosyayı silip tekrar kaydet.

| Küme | Ortam | Kim | Tekrar | Kayıt sayısı | Klasör |
|---|---|---|---|---|---|
| K1 | Sessiz oda (pencere kapalı) | Sen | Her cümle art arda 2 kez | 40 | `ham_kayitlar/K1` |
| K2 | Gerçek gürültülü ortam (TV açık oda, kafe ya da cadde kenarı) | Sen | 1 kez | 20 | `ham_kayitlar/K2` |
| K3 | Sessiz oda | Onayını aldığın ikinci bir kişi | 1 kez | 20 | `ham_kayitlar/K3` |

K2 için ortamı bir cümleyle not et (ör. "televizyon orta seste, 2 m uzakta"); son raporda yazacağız.

## Cümleler

1. Bugün hava oldukça güzel.
2. Sabah erken kalkıp kahvaltı yaptım.
3. Ders çalışmak için kütüphaneye gidiyorum.
4. Bilgisayarımın ses ayarlarını kontrol ettim.
5. Bu proje için kısa ses kayıtları hazırlıyorum.
6. Yarın arkadaşlarımla okulda buluşacağım.
7. Pencereyi kapatınca oda daha sessiz oldu.
8. Kitabımı masanın üzerine bıraktım.
9. Akşam yemeğinden sonra yürüyüş yapacağım.
10. Öğretmenimiz yeni konuyu tahtada anlattı.
11. Telefonun şarjı birazdan bitecek.
12. Yağmur başlayınca şemsiyemi açtım.
13. Küçük çocuk bahçede oyun oynuyor.
14. Tren istasyona zamanında ulaştı.
15. Müzik dinlerken sesi biraz kıstım.
16. Bu sorunun çözümünü tekrar inceleyelim.
17. Ilık çay içmek boğazıma iyi geldi.
18. Işıkları kapatıp odadan çıktım.
19. Şehir merkezine otobüsle gideceğim.
20. Görüşmemizi öğleden sonra yapabiliriz.

## Dönüştürme

```powershell
python kayitlari_hazirla.py ham_kayitlar/K1 --kosul K1_sessiz --konusmaci mustafa --tekrar 2
python kayitlari_hazirla.py ham_kayitlar/K2 --kosul K2_gurultulu --konusmaci mustafa --tekrar 1
python kayitlari_hazirla.py ham_kayitlar/K3 --kosul K3_ikinci_konusmaci --konusmaci konusmaci2 --tekrar 1
```

Sonra `data/kisisel/*.csv` dosyalarını aç: her satırdaki metin, o dosyada **gerçekten söylediğin** cümle olmalı. Farklıysa metni düzelt.

Daha önce alınan 3 pilot kayıt (`data/ilk_kayitlar/`) ayrı tutulur; raporda "pilot" olarak geçer.
