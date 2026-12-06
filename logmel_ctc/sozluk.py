# Sözlükle son düzeltme (dil modeli yerine basit bir sonradan işleme)
import csv
from collections import Counter
from pathlib import Path

from .metin import normallestir
from .metrikler import duzenleme_uzakligi


class Sozluk:
    def __init__(self, sayilar, en_buyuk_uzaklik=2):
        self.sayilar = dict(sayilar); self.en_buyuk_uzaklik = en_buyuk_uzaklik; self.silinenler = {}
        for w in self.sayilar:
            for d in self._silinenler(w, en_buyuk_uzaklik):
                self.silinenler.setdefault(d, []).append(w)

    @staticmethod
    def _silinenler(kelime, derinlik):
        cikti = {kelime}; uc_noktalar = {kelime}
        for _ in range(derinlik):
            uc_noktalar = {w[:i] + w[i + 1:] for w in uc_noktalar for i in range(len(w)) if len(w) > 1}
            cikti |= uc_noktalar
        return cikti

    @classmethod
    def manifestten(cls, yol, bilinmeyen_konusmaci_kabul=True):
        with Path(yol).open(encoding='utf-8-sig', newline='') as f:
            satirlar = [r for r in csv.DictReader(f) if r['split'] == 'train']
        return cls(Counter(w for r in satirlar for w in normallestir(r['text']).split()))

    def kaydet(self, yol):
        Path(yol).write_text(''.join(f'{w}\t{c}\n' for w, c in sorted(self.sayilar.items(), key=lambda x: -x[1])), encoding='utf-8')

    @classmethod
    def yukle(cls, yol):
        sayilar = {}
        for satir_metni in Path(yol).read_text(encoding='utf-8').splitlines():
            w, c = satir_metni.split('\t'); sayilar[w] = int(c)
        return cls(sayilar)

    def kelime(self, w):
        if w in self.sayilar or len(w) < 3:
            return w
        limit_degeri = 1 if len(w) <= 5 else self.en_buyuk_uzaklik
        en_iyi = None
        for d in self._silinenler(w, limit_degeri):
            for aday in self.silinenler.get(d, ()):
                if abs(len(aday) - len(w)) > limit_degeri:
                    continue
                uzaklik = duzenleme_uzakligi(w, aday)
                if uzaklik <= limit_degeri:
                    anahtar = (uzaklik, -self.sayilar[aday])
                    if en_iyi is None or anahtar < en_iyi[0]:
                        en_iyi = (anahtar, aday)
        return en_iyi[1] if en_iyi else w

    def __call__(self, yazi):
        return ' '.join(self.kelime(w) for w in yazi.split())
