# Kişisel kayıt planı (K1–K4)

K1, K2 ve K4'te **aynı 21 cümle** okunur; böylece aradaki fark metinden değil, ortamdan ve sesten gelir. K3'ü okuyan ikinci kişi bu listeden 5 cümleyi (16–20) ve 15 farklı cümleyi okudu; listesi `data/kisisel/K3_cumleler.md` dosyasındadır.

| Küme | Ortam | Kim | Kayıt sayısı | Durum |
|---|---|---|---|---|
| K1 | Sessiz oda | Mustafa | 21 | Tamamlandı, 28 Kasım 2026, 19:50–19:57 |
| K2 | Gerçek gürültülü ortam: bilgisayardan belgesel (konuşma üstüne konuşma) | Mustafa | 21 | Tamamlandı, 7 Aralık 2026 |
| K3 | Telefon kaydı | Onayı alınmış ikinci bir kişi | 20 (5 ortak + 15 farklı cümle) | Tamamlandı, 7 Aralık 2026 (telefon, MP4) |
| K4 | Stüdyo temizliğinde yapay ses | ElevenLabs metinden sese (gerçek kişi değil) | 21 | Tamamlandı, 7 Aralık 2026 (MP3, 44,1 kHz) |

**Kayıt koşulları (K1'de kullanılan):** Telefonun ses kaydedicisi, her cümle ayrı dosya, telefon ağızdan yaklaşık 20 cm uzakta. Dosyalar bilgisayara WhatsApp üzerinden aktarıldı (AAC, 48 kHz tek kanal). WhatsApp sesi yeniden sıkıştırır; bu da raporda kayıt koşulu olarak belirtilir.

**K2 ortamı:** Bilgisayardan belgesel oynatıldı; ses düzeyi yaklaşık %60, bilgisayar ile telefon arası yaklaşık 20 cm. Gürültü türü: anlatıcı konuşması ve arka plan müziği, yani konuşma üstüne konuşma (beyaz gürültüden daha zorlayıcı). Kayıt K1 ile aynı yoldan alındı: telefonun ses kaydedicisi → WhatsApp.

**Dosya sırası:** WhatsApp dosya adları kayıt sırasını vermiyor. K1 kayıtları tek tek dinlenip cümle adıyla yeniden adlandırıldı; eşleşme tablosu (orijinal WhatsApp adlarıyla birlikte) `data/kisisel/eslesme/K1_eslesme.csv` dosyasındadır. Alternatif olarak `--eslestir MODEL` seçeneği her kaydı eğitilmiş modelle metne çevirip en yakın cümleye atar.

## Cümleler

1. Sabah kahvaltısında peynir ve zeytin yedim.
2. Şehir dışına çıkmadan önce valizimi hazırladım.
3. Bugün hava tahmin edilenden daha soğuk.
4. Yeni açılan kafede güzel bir kahve içtik.
5. Bilim insanları yeni bir araştırma yayınladı.
6. Arkadaşımın bilgisayarında bir sorun oluştu.
7. Akşam eve giderken markete uğrayacağım.
8. Fotoğraf çekmek için güzel bir manzara buldum.
9. Bazen küçük değişiklikler büyük sonuçlar doğurur.
10. Üniversitede farklı bölümlerden öğrencilerle tanıştım.
11. Geçen ay yeni bir müzik aleti almaya karar verdim.
12. Bugün yapılacak işlerimi bir listeye yazdım.
13. Sabah güneş ışığı odamın içine doldu.
14. Yeni bir deney yapmak için gerekli malzemeleri topladık.
15. Gelecekte kendi yazılım projelerimi geliştirmek istiyorum.
16. Bugün hava oldukça güzel.
17. Bugün kendime yeni hedefler belirlemek istiyorum.
18. Yarın arkadaşlarımla buluşacağım.
19. Şu anda yeni bir şey öğrenmeye çalışıyorum.
20. Hafta sonu güzel vakit geçirmek istiyorum.
21. Pijamalı hasta yağız şoföre çabucak güvendi.

21\. cümle bir Türkçe pangramdır: alfabenin 29 harfinin hepsini içerir. Harf bazında hata analizi için seçildi.

## Dönüştürme

```powershell
python kayitlari_hazirla.py $HOME\Downloads\kayitlar --kosul K1_sessiz --konusmaci mustafa --eslesme data/kisisel/eslesme/K1_eslesme.csv
python kayitlari_hazirla.py <K2 klasörü> --kosul K2_gurultulu --konusmaci mustafa --eslestir results/deneyler/D3_40mel/best.pt
python kayitlari_hazirla.py <K3 klasörü> --kosul K3_ikinci_konusmaci --konusmaci konusmaci2 --adlardan --cumleler data/kisisel/K3_cumleler.md
python kayitlari_hazirla.py <K4 klasörü> --kosul K4_yapay_ses --konusmaci elevenlabs --adlardan
```

Kayıtlar dosya adına göre sıralıysa (ör. "Ses 261025_194237.m4a") `--eslestir` yerine sıra kullanılabilir. Sonra `data/kisisel/*.csv` dosyalarını aç: her satırdaki metin, o dosyada **gerçekten söylenen** cümle olmalı.

Daha önce alınan 3 pilot kayıt (`data/ilk_kayitlar/`, 25 Ekim) ayrı tutulur; raporda "pilot" olarak geçer.
