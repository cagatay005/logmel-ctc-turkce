# Canlı demo (transcribe), ses analizi (analyze) ve sözlük üretimi (lexicon) komutları
import json
from pathlib import Path

import numpy as np

from .logmel import logmel
from .metin import normallestir
from .metrikler import olcumler
from .ses import SR, sesi_yukle, ses_kaydet
from .sozluk import Sozluk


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
