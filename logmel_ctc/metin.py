# Türkçe metin işleme
import re

ALFABE = " abcçdefgğhıijklmnoöprsştuüvyz"
VOCAB = ['<blank>'] + list(ALFABE)
BOS_SEMBOL = 0


# Büyük harfleri Türkçe kurala göre küçültür, harf dışı karakterleri ve fazla boşlukları siler
def normallestir(yazi):
    yazi = yazi.translate(str.maketrans({'I': 'ı', 'İ': 'i'})).lower()
    yazi = re.sub(r"[^a-zçğıöşü ]", '', yazi)
    return ' '.join(yazi.split())


# Metni sembol indekslerine çevirir
def kodla(yazi):
    yazi = normallestir(yazi)
    desteklenmeyen = set(yazi) - set(ALFABE)
    if desteklenmeyen:
        raise ValueError(f'Sözlük dışı karakter: {desteklenmeyen}')
    if not yazi:
        raise ValueError('Boş referans metin')
    return [VOCAB.index(c) for c in yazi]
