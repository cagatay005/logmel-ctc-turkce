# Log-Mel parametrelerinin etkisi
import csv
import json
import sys
import time
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK))
import numpy as np

from logmel_ctc.gurultu import gurultu_ekle
from logmel_ctc.logmel import cercevele, logmel, periyodik_hann, guc_spektrumu, guc_db
from logmel_ctc.ses import SR, ses_oku

CIKTI = KOK / 'results/logmel_analizi'
CV = KOK / 'data/commonvoice_5k/manifest.csv'
ORNEK_KAYIT = KOK / 'data/kisisel/K1_sessiz/K1_sessiz_16.wav'
TIKLAMALAR = (0.15, 0.165)
PENCERELER = [(160, 256, '10 ms'), (400, 512, '25 ms'), (800, 1024, '50 ms')]


def dosyalar(bolum, n):
    satirlar = [r for r in csv.DictReader(open(CV, encoding='utf-8-sig')) if r['split'] == bolum]
    yollar = [p for p in (CV.parent / r['path'] for r in satirlar) if p.exists()]
    return yollar[::max(1, len(yollar) // n)][:n]


def yapay():
    t = np.arange(int(0.6 * SR)) / SR
    y = 0.3 * np.sin(2 * np.pi * 1000 * t) + 0.3 * np.sin(2 * np.pi * 1120 * t)
    y[: int(0.3 * SR)] = 0                                              # ilk yarı: yalnız tıklar
    for c in TIKLAMALAR:
        y[int(c * SR)] += 1.0
    return y.astype(np.float32)


# egri[i] ve egri[j] tepeleri arasındaki en düşük noktanın, küçük tepeye göre derinliği (dB)
def cukur_db(egri, i, j):
    alt, ust = min(i, j), max(i, j)
    return float(min(egri[i], egri[j]) - egri[alt:ust + 1].min())


def denge_grafigi():
    y = yapay(); sonuc_sozlugu = []
    for win, nfft, etiket in PENCERELER:
        # Frekans: tonlu bölgenin ortalama spektrumu
        P = guc_spektrumu(cercevele(y[int(0.3 * SR):], win, 16), nfft).mean(0)
        f = np.fft.rfftfreq(nfft, 1 / SR); db = guc_db(P)
        i, j = np.argmin(abs(f - 1000)), np.argmin(abs(f - 1120))
        if i == j:
            f_cukur = 0.0
        else:
            bant = slice(min(i, j) - 2, max(i, j) + 3)
            pk = np.argsort(db[bant])[-2:] + bant.start
            f_cukur = cukur_db(db, *pk) if abs(pk[0] - pk[1]) > 1 else 0.0
        # Zaman: tık bölgesinin çerçeve enerjisi, 1 ms adımla
        e = guc_db((cercevele(y[: int(0.3 * SR)], win, 16) ** 2).sum(1))
        tc = (np.arange(len(e)) * 16 + win / 2) / SR
        a, b = np.argmin(abs(tc - TIKLAMALAR[0])), np.argmin(abs(tc - TIKLAMALAR[1]))
        t_cukur = cukur_db(e, a, b)
        sonuc_sozlugu.append({'pencere': etiket, 'ornek': win, 'fft': nfft, 'frekans_cozunurlugu_hz': SR / win,
                              'zaman_cozunurlugu_ms': 1000 * win / SR, 'ton_cukuru_db': round(f_cukur, 1), 'tik_cukuru_db': round(t_cukur, 1),
                              'tonlar_ayrildi': bool(f_cukur > 3), 'tiklar_ayrildi': bool(t_cukur > 3)})
    return y, sonuc_sozlugu


def maliyet():
    y = np.random.default_rng(0).normal(size=10 * SR).astype(np.float32) * .1
    satirlar = []
    for win, hop, n, nfft in [(400, 160, 80, 512), (400, 160, 40, 512), (400, 320, 80, 512), (160, 160, 80, 256), (800, 160, 80, 1024)]:
        t0 = time.perf_counter()
        for _ in range(5):
            x = logmel(y, n, hop, win, nfft)
        sn = (time.perf_counter() - t0) / 5
        satirlar.append({'pencere_ms': win / 16, 'adim_ms': hop / 16, 'mel': n, 'fft': nfft, 'cerceve_s': round(len(x) / 10, 1),
                         'deger_s': round(len(x) * n / 10), 'hesap_ms_ses_s': round(1000 * sn / 10, 2)})
    return satirlar


def gurultu_dayanikliligi(egit, test):
    cikti = {}
    for n in (40, 64, 80, 128):
        X = np.concatenate([logmel(ses_oku(p), n) for p in egit]); sd = X.std(0)
        ok = sd > 1e-6                     # 512 FFT'de 128 bantta boş filtre var (std = 0); hesaba katılmaz
        cikti[n] = {'bos_bant': int((~ok).sum())}
        for snr in (20, 10, 0):
            d = []
            for k, p in enumerate(test):
                y = ses_oku(p)
                d.append((np.abs(logmel(gurultu_ekle(y, snr, 42 + k), n) - logmel(y, n)) / np.where(ok, sd, 1))[:, ok])
            d = np.concatenate(d)
            cikti[n][snr] = {'ort_z': float(d.mean()), 'medyan_z': float(np.median(d)), 'z_gt_1_orani': float(np.mean(d > 1))}
    return cikti


def ana():
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    CIKTI.mkdir(parents=True, exist_ok=True)
    y, denge = denge_grafigi()
    ex = ses_oku(ORNEK_KAYIT) if ORNEK_KAYIT.exists() else ses_oku(dosyalar('test', 1)[0])
    fig, ax = plt.subplots(2, 3, figsize=(15, 7.5), layout='constrained')
    for k, (win, nfft, etiket) in enumerate(PENCERELER):
        S = guc_db(guc_spektrumu(cercevele(y, win, 16), nfft))
        a = ax[0, k]
        a.imshow(S.T, origin='lower', aspect='auto', extent=[0, len(S) * 16 / SR, 0, SR / 2], cmap='magma', vmin=S.max() - 70)
        a.set(ylim=(700, 1400), title=f'{etiket} pencere — tonlar: {"ayrık" if denge[k]["tonlar_ayrildi"] else "birleşik"}, '
              f'tıklar: {"ayrık" if denge[k]["tiklar_ayrildi"] else "birleşik"}', xlabel='Zaman (s)', ylabel='Frekans (Hz)')
        [a.axvline(c, color='w', lw=.4, ls=':') for c in TIKLAMALAR]
        S2 = guc_db(guc_spektrumu(cercevele(ex, win, 160), nfft))
        a = ax[1, k]
        a.imshow(S2.T, origin='lower', aspect='auto', extent=[0, len(S2) * .01, 0, SR / 2], cmap='magma', vmin=S2.max() - 80)
        a.set(ylim=(0, 4000), title=f'Gerçek kayıt, {etiket} ({SR / win:.0f} Hz / {1000 * win / SR:.0f} ms)',
              xlabel='Zaman (s)', ylabel='Frekans (Hz)')
    fig.suptitle('Zaman–frekans ödünleşimi: üstte 1000+1120 Hz tonlar (0,3 s sonrası) ve 15 ms arayla iki tık; altta "Bugün hava oldukça güzel"')
    fig.savefig(CIKTI / '03_pencere_uzunlugu.png', dpi=140); plt.close(fig)

    egit, test = dosyalar('train', 150), dosyalar('test', 40)
    dayaniklilik = gurultu_dayanikliligi(egit, test)
    fig, ax = plt.subplots(figsize=(7.5, 4.2), layout='constrained')
    for n, d in dayaniklilik.items():
        ax.plot(['20 dB', '10 dB', '0 dB'], [d[s]['ort_z'] for s in (20, 10, 0)], 'o-', label=f'{n} Mel' + (f" ({d['bos_bant']} boş bant hariç)" if d['bos_bant'] else ''))
    ax.set(ylabel='Ortalama |Δ log-Mel| / eğitim std', title='Gürültünün log-Mel özniteliklerini bozması (40 CV test kaydı)')
    ax.legend(); ax.grid(alpha=.3)
    fig.savefig(CIKTI / '03_gurultu_bozulmasi.png', dpi=140); plt.close(fig)

    maliyetler = maliyet()
    (CIKTI / '03_parametreler.json').write_text(json.dumps({'zaman_frekans': denge, 'maliyet': maliyetler, 'gurultu_bozulmasi': dayaniklilik},
                                                           indent=2, ensure_ascii=False), encoding='utf-8')
    md = ['# Log-Mel parametre taraması', '', '## 1) Pencere uzunluğu: zaman–frekans ödünleşimi', '',
          'Yapay sinyal: 1000 Hz + 1120 Hz tonlar (120 Hz ara) ve 15 ms arayla iki tık. Çukur derinliği > 3 dB ise iki olay ayrılmış sayılır.', '',
          '| Pencere | Frekans çözünürlüğü (Hz) | Zaman çözünürlüğü (ms) | Ton çukuru (dB) | Tık çukuru (dB) | Tonlar | Tıklar |', '|---|---|---|---|---|---|---|']
    md += [f"| {r['pencere']} | {r['frekans_cozunurlugu_hz']:.0f} | {r['zaman_cozunurlugu_ms']:.0f} | {r['ton_cukuru_db']} | {r['tik_cukuru_db']} | "
           f"{'ayrık' if r['tonlar_ayrildi'] else 'birleşik'} | {'ayrık' if r['tiklar_ayrildi'] else 'birleşik'} |" for r in denge]
    md += ['', '## 2) Maliyet (10 s ses, NumPy, tek çekirdek)', '', '| Pencere (ms) | Adım (ms) | Mel | FFT | Çerçeve/s | Değer/s | Hesap (ms / ses s) |', '|---|---|---|---|---|---|---|']
    md += [f"| {r['pencere_ms']:g} | {r['adim_ms']:g} | {r['mel']} | {r['fft']} | {r['cerceve_s']} | {r['deger_s']} | {r['hesap_ms_ses_s']} |" for r in maliyetler]
    md += ['', '## 3) Gürültünün öznitelikleri bozması', '', f'{len(test)} CV test kaydı, eğitim std\'si {len(egit)} eğitim kaydından. Değerler: ortalama |Δ| / std (z birimi).', '',
           '| Mel | 20 dB | 10 dB | 0 dB | 20 dB\'de \\|Δ\\|>1 std hücre |', '|---|---|---|---|---|']
    md += [f"| {n} | {d[20]['ort_z']:.2f} | {d[10]['ort_z']:.2f} | {d[0]['ort_z']:.2f} | %{100 * d[20]['z_gt_1_orani']:.0f} |" for n, d in dayaniklilik.items()]
    (CIKTI / '03_parametreler.md').write_text('\n'.join(md) + '\n', encoding='utf-8')
    print('\n'.join(md))


if __name__ == '__main__':
    ana()
