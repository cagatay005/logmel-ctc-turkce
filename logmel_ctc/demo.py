# Canlı demo (transcribe), ses analizi (analyze) ve sözlük üretimi (lexicon) komutları
import json
import re
from pathlib import Path

import numpy as np

from .logmel import logmel
from .metin import normallestir
from .metrikler import olcumler
from .ses import SR, sesi_yukle, ses_kaydet
from .sozluk import Sozluk


# Numaralı listeden ("1. ...") cümleleri okur
def cumleleri_oku(yol):
    yazi = Path(yol).read_text(encoding='utf-8')
    return [m.group(1).strip().rstrip('.').strip() for m in re.finditer(r'^\s*\d+\.\s+(.+)$', yazi, re.M)]


# En yakın cümleyi bulur; (indeks, cümle, cer, ikinciyle fark, emin_mi) döndürür
def en_yakin_cumle(yazi, cumleler, en_buyuk_cer=0.5, en_az_fark=0.05):
    if not yazi.strip():
        return None, None, 1.0, 0.0, False
    puanlanan = sorted((olcumler([s], [yazi])['cer'], i) for i, s in enumerate(cumleler))
    en_iyi, i = puanlanan[0]
    aralik = puanlanan[1][0] - en_iyi if len(puanlanan) > 1 else 1.0
    return i, cumleler[i], en_iyi, aralik, en_iyi <= en_buyuk_cer and aralik >= en_az_fark


# Dosyayı veya mikrofon kaydını metne çevirir, dalga biçimi + log-Mel görüntüsünü kaydeder
def cevir(args):
    from .degerlendirme import tahmin_et
    from .model import model_yukle
    model, ck = model_yukle(args.model)
    cikti = Path(args.out); cikti.mkdir(parents=True, exist_ok=True)
    y = ses_kaydet(args.record, cikti / 'kayit.wav') if args.record else sesi_yukle(args.audio)
    x = logmel(y, ck['mels'], ck['hop'])
    ham = tahmin_et(model, [x], np.array(ck['mean'], dtype=np.float32), np.array(ck['std'], dtype=np.float32), 'cpu')[0]
    yazi = Sozluk.yukle(args.lexicon)(ham) if args.lexicon else ham
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(2, 1, figsize=(11, 6), layout='constrained')
    ax[0].plot(np.arange(len(y)) / SR, y, lw=.6); ax[0].set(title='Dalga biçimi', xlabel='Zaman (s)', ylabel='Genlik')
    adim_sn = ck['hop'] / SR
    im = ax[1].imshow(x.T, origin='lower', aspect='auto', extent=[0, len(x) * adim_sn, 0, ck['mels']])
    ax[1].set(title=f'Log-Mel ({ck["mels"]} bant)   Tahmin: "{yazi}"', xlabel='Zaman (s)', ylabel='Mel bandı')
    fig.colorbar(im, ax=ax[1], label='dB')
    fig.savefig(cikti / 'demo.png', dpi=150); plt.close(fig)
    (cikti / 'tahmin.txt').write_text(yazi + '\n', encoding='utf-8')
    if args.lexicon:
        print(f'\nModel çıktısı : {ham}')
    print(f'\nTAHMİN: {yazi}')
    if getattr(args, 'cumleler', None):
        cumle_listesi = cumleleri_oku(args.cumleler)
        i, cumle, c, aralik, emin = en_yakin_cumle(ham, cumle_listesi)
        if emin:
            print(f'\nCÜMLE #{i + 1}: {cumle}   (CER %{100 * c:.0f}, en yakın rakiple fark {100 * aralik:.0f} puan)')
        else:
            print(f'\nEmin değilim: listede yeterince benzer cümle yok (en yakın #{(i or 0) + 1}, CER %{100 * c:.0f}).')
        (cikti / 'cumle.txt').write_text(f'{i + 1 if emin else ""}\t{cumle if emin else ""}\t{c:.3f}\t{aralik:.3f}\n', encoding='utf-8')
    if args.reference:
        m = olcumler([args.reference], [yazi])
        print(f"Referans: {normallestir(args.reference)}\nWER %{100 * m['wer']:.1f}  CER %{100 * m['cer']:.1f}")


# Dalga biçimi ile 40 ve 80 Mel bantlı log-Mel görüntüsünü çizer
def analiz_et(args):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    y = sesi_yukle(args.audio); cikti = Path(args.out); cikti.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(3, 1, figsize=(11, 8), layout='constrained')
    ax[0].plot(np.arange(len(y)) / SR, y); ax[0].set(title='Dalga biçimi', xlabel='Zaman (s)', ylabel='Genlik')
    for a, m in zip(ax[1:], [40, 80]):
        x = logmel(y, m); np.save(cikti / f'logmel_{m}.npy', x)
        im = a.imshow(x.T, origin='lower', aspect='auto', extent=[0, (len(x) - 1) * .01, 0, m])
        a.set(title=f'{m} Mel bandı', xlabel='Çerçeve başlangıcı (s)', ylabel='Mel bant indeksi')
        fig.colorbar(im, ax=a, label='dB (ref güç 1)')
    fig.savefig(cikti / 'ses_analizi.png', dpi=160); plt.close(fig)
    (cikti / 'audio_info.json').write_text(json.dumps({'seconds': len(y) / SR, 'sample_rate': SR, 'peak': float(np.max(abs(y))),
                                                       'rms': float(np.sqrt(np.mean(y * y)))}, indent=2), encoding='utf-8')


def sozluk_olustur(args):
    szl = Sozluk.manifestten(args.manifest); szl.kaydet(args.out)
    print(f'{len(szl.sayilar)} kelimelik sözlük (yalnız eğitim metinleri): {args.out}')
