# CTC çıktısını metne çevirme ve uzunluk koşulu
from .metin import VOCAB, BOS_SEMBOL, kodla


# Çerçeve bazlı sembol indekslerini metne çevirir (tekrar birleştirme + boş silme)
def coz(ids):
    sonuc, onceki = [], None
    for deger in ids:
        deger = int(deger)
        if deger != onceki and deger != BOS_SEMBOL:
            sonuc.append(VOCAB[deger])
        onceki = deger
    return ''.join(sonuc).strip()


# Hedef sembol dizisi için CTC'nin gerektirdiği en az çıkış çerçevesi
def en_az_cerceve(hedef):
    return len(hedef) + sum(a == b for a, b in zip(hedef, hedef[1:]))


# Zaman seyreltmesinden sonra kalan çerçeveler metni taşımaya yetiyor mu?
def ctc_sigar_mi(cerceve_sayisi, yazi, carpan=1):
    return -(-cerceve_sayisi // carpan) >= en_az_cerceve(kodla(yazi))
