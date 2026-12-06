# Log-Mel çıkarımının adım adım görselleştirilmesi ve Mel filtre bankası / FFT çözünürlüğü analizi
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK))
import numpy as np

from logmel_ctc.logmel import (cercevele, hz_to_mel, logmel, mel_merkezleri, mel_filtre_bankasi, mel_to_hz,
                               periyodik_hann, guc_spektrumu, guc_db)
from logmel_ctc.ses import SR, sesi_yukle

CIKTI = KOK / 'results/logmel_analizi'
VARSAYILAN = KOK / 'data/kisisel/K1_sessiz/K1_sessiz_16.wav'   # "Bugün hava oldukça güzel"
WIN, HOP, NFFT = 400, 160, 512


def adim_adim(yol):
    import matplotlib.pyplot as plt
    y = sesi_yukle(yol); t = np.arange(len(y)) / SR
    cerceveler = cercevele(y, WIN, HOP)
    enerji = (cerceveler ** 2).mean(1); k = int(np.argmax(enerji))           # en yüksek enerjili çerçeve (sesli harf)
    cerceve = cerceveler[k]; w = periyodik_hann(WIN)
    P = guc_spektrumu(cerceve[None], NFFT)[0]; frekans = np.fft.rfftfreq(NFFT, 1 / SR)
    filtreler = mel_filtre_bankasi(80, NFFT)
    S = guc_db(guc_spektrumu(cerceveler, NFFT))                         # doğrusal spektrogram
    L80, L40 = logmel(y, 80), logmel(y, 40)
    sure = len(cerceveler) * HOP / SR

    fig = plt.figure(figsize=(14, 11), layout='constrained')
    g = fig.add_gridspec(4, 3)
    a = fig.add_subplot(g[0, :])
    a.plot(t, y, lw=.5, color='0.3'); a.axvspan(k * HOP / SR, (k * HOP + WIN) / SR, color='tab:red', alpha=.35)
    a.set(title=f'1) Dalga biçimi x[n], 16 kHz — kırmızı: incelenen 25 ms çerçeve (#{k}, t = {k * HOP / SR:.2f} s)',
          xlabel='Zaman (s)', ylabel='Genlik', xlim=(0, t[-1]))
    a = fig.add_subplot(g[1, 0])
    n = np.arange(WIN) / SR * 1000
    a.plot(n, cerceve, lw=.8, label='çerçeve'); a.plot(n, cerceve * w, lw=.8, label='çerçeve × Hann')
    a.plot(n, w * np.abs(cerceve).max(), 'k--', lw=.7, label='Hann (ölçekli)')
    a.set(title='2) Çerçeveleme + periyodik Hann penceresi', xlabel='Çerçeve içi zaman (ms)', ylabel='Genlik'); a.legend(fontsize=7)
    a = fig.add_subplot(g[1, 1])
    a.plot(frekans, guc_db(P), lw=.8, color='tab:blue')
    ax2 = a.twinx(); ax2.plot(frekans, filtreler[::4].T, lw=.6, color='tab:orange', alpha=.8); ax2.set_ylim(0, 1.05); ax2.set_yticks([])
    a.set(title='3) |FFT|² (512 nokta) + Mel üçgen filtreleri (her 4. filtre)', xlabel='Frekans (Hz)', ylabel='Güç (dB)')
    a = fig.add_subplot(g[1, 2])
    e = P @ filtreler.T
    a.bar(np.arange(80), guc_db(e), width=1, color='tab:green')
    a.set(title='4) E[b] = Σ P[k]·H_b[k], sonra 10·log10', xlabel='Mel bandı', ylabel='dB')
    a = fig.add_subplot(g[2, :2])
    im = a.imshow(S.T, origin='lower', aspect='auto', extent=[0, sure, 0, SR / 2], cmap='magma', vmin=S.max() - 90)
    a.set(title='5) Doğrusal frekanslı spektrogram (257 kutu): bilgi düşük frekanslarda sıkışık', xlabel='Zaman (s)', ylabel='Frekans (Hz)')
    fig.colorbar(im, ax=a, label='dB')
    a = fig.add_subplot(g[2, 2])
    mels = np.linspace(0, hz_to_mel(SR / 2), 200)
    a.plot(mel_to_hz(mels), mels, color='tab:purple')
    a.set(title='Mel ölçeği: m = 2595·log10(1 + f/700)', xlabel='Frekans (Hz)', ylabel='Mel'); a.grid(alpha=.3)
    for hucre, (L, nm) in zip([g[3, :2], g[3, 2]], [(L80, 80), (L40, 40)]):
        a = fig.add_subplot(hucre)
        im = a.imshow(L.T, origin='lower', aspect='auto', extent=[0, sure, 0, nm], cmap='magma', vmin=L.max() - 90)
        a.set(title=f'6) Log-Mel, {nm} bant ({L.shape[0]} × {nm})', xlabel='Zaman (s)', ylabel='Mel bandı')
    fig.suptitle(f'Log-Mel çıkarımı adım adım — "{Path(yol).name}"  (25 ms pencere, 10 ms adım, 512 FFT)', fontsize=13)
    fig.savefig(CIKTI / '01_adim_adim.png', dpi=140); plt.close(fig)
    return {'cerceve': k, 'cerceve_sayisi': len(cerceveler), 'sure_s': len(y) / SR}


def filtre_bankasi():
    import matplotlib.pyplot as plt
    frekans = np.fft.rfftfreq(NFFT, 1 / SR)
    fig, ax = plt.subplots(1, 3, figsize=(15, 4), layout='constrained')
    for a, n in zip(ax[:2], (40, 80)):
        b = mel_filtre_bankasi(n, NFFT)
        a.plot(frekans, b.T, lw=.7); a.set(title=f'{n} bantlı Mel filtre bankası (512 FFT)', xlabel='Frekans (Hz)', ylabel='Ağırlık')
        a.axvspan(7200, 8000, color='tab:red', alpha=.08)
    a = ax[2]
    for n in (40, 64, 80, 128):
        c = mel_merkezleri(n); kenarlar = mel_to_hz(np.linspace(0, hz_to_mel(SR / 2), n + 2))
        a.plot(c[:25], (kenarlar[2:] - kenarlar[:-2])[:25], 'o-', ms=3, label=f'{n} bant')
    for nfft, ls in ((512, '--'), (1024, ':')):
        a.axhline(2 * SR / nfft, color='k', ls=ls, lw=.9, label=f'2 × kutu aralığı ({nfft} FFT)')
    a.set(title='Alt frekanslarda filtre genişliği', xlabel='Filtre merkezi (Hz)', ylabel='Filtre tabanı genişliği (Hz)', ylim=(0, 300))
    a.legend(fontsize=7); a.grid(alpha=.3)
    fig.savefig(CIKTI / '02_filtre_bankasi.png', dpi=140); plt.close(fig)
    metin_satirlari = ['# Mel bandı sayısı ve FFT çözünürlüğü', '',
                       'Kutu aralığı = 16000 / FFT. "Tek kutulu": yalnız bir FFT kutusundan beslenen filtre. "Boş": hiçbir kutuya denk gelmeyen filtre.', '',
                       '| Mel bandı | FFT | Kutu aralığı (Hz) | İlk filtre tabanı (Hz) | Tek kutulu filtre | Boş filtre |', '|---|---|---|---|---|---|']
    for n in (40, 64, 80, 96, 128):
        for nfft in (512, 1024):
            b = mel_filtre_bankasi(n, nfft); kenarlar = mel_to_hz(np.linspace(0, hz_to_mel(SR / 2), n + 2))
            metin_satirlari.append(f'| {n} | {nfft} | {SR / nfft:.2f} | {kenarlar[2] - kenarlar[0]:.1f} | {int(((b > 0).sum(1) <= 1).sum())} | {int((b.sum(1) == 0).sum())} |')
    (CIKTI / '02_fft_cozunurlugu.md').write_text('\n'.join(metin_satirlari) + '\n', encoding='utf-8')
    print('\n'.join(metin_satirlari))


if __name__ == '__main__':
    import matplotlib
    matplotlib.use('Agg')
    CIKTI.mkdir(parents=True, exist_ok=True)
    print(adim_adim(sys.argv[1] if len(sys.argv) > 1 else VARSAYILAN))
    filtre_bankasi()
