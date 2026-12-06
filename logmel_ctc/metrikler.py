# Tanıma başarımı ölçütleri
from .metin import normallestir


# İki dizi (karakter dizisi ya da kelime listesi) arasındaki Levenshtein uzaklığı
def duzenleme_uzakligi(a, b):
    satir = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        sonraki = [i]
        for j, y in enumerate(b, 1):
            sonraki.append(min(sonraki[-1] + 1, satir[j] + 1, satir[j - 1] + (x != y)))
        satir = sonraki
    return satir[-1]


# Referans ve tahmin listelerinden {'wer', 'cer'} döndürür (0..1, 1'i aşabilir)
def olcumler(referanslar, tahminler):
    if len(referanslar) != len(tahminler) or not referanslar:
        raise ValueError('Eşit sayıda ve boş olmayan referans/tahmin gerekli')
    referanslar, tahminler = [normallestir(x) for x in referanslar], [normallestir(x) for x in tahminler]
    if any(not r for r in referanslar):
        raise ValueError('Boş referans metin')
    return {'wer': sum(duzenleme_uzakligi(a.split(), b.split()) for a, b in zip(referanslar, tahminler)) / sum(len(x.split()) for x in referanslar),
            'cer': sum(duzenleme_uzakligi(a, b) for a, b in zip(referanslar, tahminler)) / sum(len(x) for x in referanslar)}
