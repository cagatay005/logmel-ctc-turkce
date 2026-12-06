# Manifest okuma, veri sızıntısı denetimi ve batch hazırlama
import csv
import hashlib
from pathlib import Path

import numpy as np

from .ctc import en_az_cerceve
from .gurultu import spec_augment
from .metin import kodla
from .ses import ses_oku

BOLMELER = ('train', 'val', 'test', 'personal')


# Manifesti okur; bölmeler arasında aynı konuşmacı veya aynı ses varsa hata verir
def manifest(yol, bilinmeyen_konusmaci_kabul=False):
    yol = Path(yol)
    with yol.open(encoding='utf-8-sig', newline='') as f:
        satirlar = list(csv.DictReader(f))
    if not satirlar:
        raise ValueError('Manifest boş')
    gerekli = {'path', 'text', 'speaker', 'split'}
    if not gerekli.issubset(satirlar[0]):
        raise ValueError(f'Gerekli sütunlar: {gerekli}')
    konusmacilar, ozetler = {}, {}
    for r in satirlar:
        if r['split'] not in BOLMELER or not r['speaker'].strip():
            raise ValueError('Geçersiz split veya boş konuşmacı')
        r['file'] = str((yol.parent / r['path']).resolve())
        kodla(r['text'])
        parmak_izi = hashlib.sha256(ses_oku(r['file']).tobytes()).hexdigest()
        kontroller = [(parmak_izi, ozetler)]
        if r['speaker'] == 'unknown':
            if not bilinmeyen_konusmaci_kabul:
                raise ValueError('Konuşmacı kimliği eksik. Kaynak sınırlılığını kabul ederek --allow-unknown-speakers kullanın.')
        else:
            kontroller.append((r['speaker'], konusmacilar))
        for anahtar, gorulen in kontroller:
            if anahtar in gorulen and gorulen[anahtar] != r['split']:
                raise ValueError('Bölmeler arasında ortak konuşmacı veya aynı ses var')
            gorulen[anahtar] = r['split']
    return satirlar


# Eğitim özniteliklerinin Mel bandı başına ortalama ve standart sapması (artımlı, float64)
def oznitelik_istatistikleri(oznitelikler, n_mels):
    toplam = np.zeros(n_mels); toplam2 = np.zeros(n_mels); sayi = 0
    for x in oznitelikler:
        x64 = x.astype(np.float64); toplam += x64.sum(0); toplam2 += (x64 * x64).sum(0); sayi += len(x)
    ortalama = (toplam / sayi).astype(np.float32)
    std = np.maximum(np.sqrt(np.maximum(toplam2 / sayi - ortalama.astype(np.float64) ** 2, 0)), 1e-5).astype(np.float32)
    return ortalama, std


# [(logmel, metin)] -> (x [B,T,M], uzunluklar, birleşik hedefler, hedef uzunlukları)
def batch_olustur(ogeler, ortalama, std, cihaz, rng=None, carpan=1):
    import torch
    from torch.nn.utils.rnn import pad_sequence
    oznitelikler = [(x.astype(np.float32) - ortalama) / std for x, _ in ogeler]
    if rng is not None:
        oznitelikler = [spec_augment(x, rng) for x in oznitelikler]
    xs = [torch.tensor(x, dtype=torch.float32) for x in oznitelikler]
    ys = [kodla(t) for _, t in ogeler]
    for x, y in zip(xs, ys):
        if -(-len(x) // carpan) < en_az_cerceve(y):
            raise ValueError('CTC için ses çerçevesi sayısı yetersiz')
    return (pad_sequence(xs, batch_first=True).to(cihaz), torch.tensor([len(x) for x in xs]),
            torch.tensor(sum(ys, []), dtype=torch.long).to(cihaz), torch.tensor([len(y) for y in ys]))


# Tahmin için yalnız öznitelik batch'i
def yalniz_oznitelik(oznitelikler, ortalama, std, cihaz):
    import torch
    from torch.nn.utils.rnn import pad_sequence
    xs = [torch.tensor((x.astype(np.float32) - ortalama) / std, dtype=torch.float32) for x in oznitelikler]
    return pad_sequence(xs, batch_first=True).to(cihaz), torch.tensor([len(x) for x in xs])
