# Kanal uyumsuzluğu analizi
import csv
import json
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK))
import numpy as np

from logmel_ctc.logmel import cercevele, logmel, mel_merkezleri, guc_spektrumu
from logmel_ctc.ses import SR, ses_oku, ses_yaz

K1 = KOK / 'data/kisisel/K1_sessiz.csv'
CV = KOK / 'data/commonvoice_5k/manifest.csv'
LP = KOK / 'data/kisisel/deney/K1_lp7500.csv'
CIKTI = KOK / 'results/kanal_analizi'
MODELLER = [('D1_temel', 80), ('D4_20ms', 80), ('D5_cnnsiz', 80), ('D3_40mel', 40)]
KESIM_HZ = 7500


def dosyalar(manifest, bolum, n=None):
    satirlar = [r for r in csv.DictReader(open(manifest, encoding='utf-8-sig')) if r['split'] == bolum]
    yollar = [manifest.parent / r['path'] for r in satirlar]
    yollar = [p for p in yollar if p.exists()]
    if n and len(yollar) > n:
        yollar = yollar[::len(yollar) // n][:n]
    return yollar


def hazirla():
    satirlar = list(csv.DictReader(open(K1, encoding='utf-8-sig')))
    yeni = []
    for r in satirlar:
        y = ses_oku(K1.parent / r['path'])
        Y = np.fft.rfft(y); Y[np.fft.rfftfreq(len(y), 1 / SR) > KESIM_HZ] = 0
        ad = Path(r['path']).stem + f'_lp{KESIM_HZ}.wav'
        ses_yaz(LP.parent / f'K1_lp{KESIM_HZ}' / ad, np.fft.irfft(Y, n=len(y)).astype(np.float32))
        yeni.append({'path': f'K1_lp{KESIM_HZ}/{ad}', 'text': r['text'], 'speaker': r['speaker'], 'split': r['split']})
    with LP.open('w', encoding='utf-8-sig', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(yeni[0])); w.writeheader(); w.writerows(yeni)
    print(f'{len(yeni)} kayıt: {LP}')


def ortalama_spektrum_db(yollar):
    P = np.concatenate([guc_spektrumu(cercevele(ses_oku(p))) for p in yollar])
    return 10 * np.log10(P.mean(0) + 1e-20)


def bant_z(egit, test, n_mels):
    X = np.concatenate([logmel(ses_oku(p), n_mels) for p in egit]); mu, sd = X.mean(0), X.std(0)
    Z = (np.concatenate([logmel(ses_oku(p), n_mels) for p in test]) - mu) / sd
    return Z, sd


def cer(yol):
    if not yol.exists():
        return None
    return next(s['cer'] for s in json.loads(yol.read_text(encoding='utf-8'))['summary'] if s['condition'] == 'temiz')


def analiz():
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    CIKTI.mkdir(parents=True, exist_ok=True)
    egit, test, k1 = dosyalar(CV, 'train', 150), dosyalar(CV, 'test', 60), dosyalar(K1, 'personal')
    frekans = np.fft.rfftfreq(512, 1 / SR)
    spektrumlar = {'Common Voice eğitim': ortalama_spektrum_db(egit), 'Common Voice test': ortalama_spektrum_db(test), 'K1 (telefon, sessiz oda)': ortalama_spektrum_db(k1)}
    bantlar = [(0, 1000), (1000, 3000), (3000, 6000), (6000, 7000), (7000, 7500), (7500, 8000)]
    bant_db = {ad: {f'{a}-{b}': float(10 * np.log10(np.mean(10 ** (s[(frekans >= a) & (frekans < b)] / 10)))) for a, b in bantlar}
               for ad, s in spektrumlar.items()}
    zinfo = {}
    fig, ax = plt.subplots(1, 2, figsize=(13, 4.6), layout='constrained')
    for ad, s in spektrumlar.items():
        ax[0].plot(frekans / 1000, s, label=ad, lw=1.4)
    ax[0].axvspan(KESIM_HZ / 1000, 8, color='tab:red', alpha=.08)
    ax[0].set(xlabel='Frekans (kHz)', ylabel='Ortalama güç (dB)', title='Ortalama güç spektrumu: 7,5 kHz üstünde 40 dB fark')
    ax[0].legend(); ax[0].grid(alpha=.3)
    for n, stil in [(80, 'o-'), (40, 's-')]:
        Z, sd = bant_z(egit, k1, n)
        c = mel_merkezleri(n); m = Z.mean(0)
        tepe = c > 7000
        zinfo[n] = {'ust_bant_sayisi': int(tepe.sum()), 'ust_bant_ort_z': float(m[tepe].mean()), 'ust_bant_max_z': float(m[tepe].max()),
                    'ust_bant_egitim_std_db': float(sd[tepe].mean()), 'diger_bant_egitim_std_db': float(sd[~tepe].mean()),
                    'ust_bant_asiri_uc_orani': float(np.mean(np.abs(Z[:, tepe]) > 4)), 'tum_asiri_uc_orani': float(np.mean(np.abs(Z) > 4))}
        ax[1].plot(c / 1000, m, stil, ms=3, lw=1, label=f'{n} Mel')
    ax[1].axhline(0, color='k', lw=.8); ax[1].axhspan(-1, 1, color='tab:green', alpha=.08)
    ax[1].set(xlabel='Mel bandı merkez frekansı (kHz)', ylabel='K1 ortalama z (eğitim ist. ile)',
              title='K1 kayıtlarının eğitim dağılımından sapması'); ax[1].legend(); ax[1].grid(alpha=.3)
    fig.savefig(CIKTI / 'spektrum_ve_sapma.png', dpi=150); plt.close(fig)

    ozet = {r['deney']: float(r['test_temiz_CER']) for r in csv.DictReader(open(KOK / 'results/deneyler/ozet.csv', encoding='utf-8-sig'))}
    satirlar = []
    for ad, n in MODELLER:
        d = KOK / 'results/deneyler' / ad
        satirlar.append({'model': ad, 'mel': n, 'cv_test': ozet.get(ad), 'k1': cer(d / 'kisisel_K1_sessiz/metrics.json'),
                         'k1_lp': cer(d / f'kisisel_K1_lp{KESIM_HZ}/metrics.json')})
    fig, ax = plt.subplots(figsize=(9, 4.2), layout='constrained')
    x = np.arange(len(satirlar)); w = .27
    for k, (anahtar, etk) in enumerate([('cv_test', 'Common Voice test'), ('k1', 'K1 orijinal'), ('k1_lp', 'K1, 7,5 kHz üstü kesilmiş')]):
        degerler = [100 * r[anahtar] if r[anahtar] is not None else np.nan for r in satirlar]
        b = ax.bar(x + (k - 1) * w, degerler, w, label=etk)
        ax.bar_label(b, fmt='%.0f', fontsize=8)
    ax.set_xticks(x, [f"{r['model']}\n({r['mel']} Mel)" for r in satirlar])
    ax.set(ylabel='CER (%)', title='Üst frekansları kesmek 80 Mel modellerini iyileştiriyor, 40 Mel\'i etkilemiyor')
    ax.legend(); ax.grid(axis='y', alpha=.3)
    fig.savefig(CIKTI / 'kesme_deneyi.png', dpi=150); plt.close(fig)

    (CIKTI / 'ozet.json').write_text(json.dumps({'bant_enerjileri_db': bant_db, 'z_ozeti': zinfo, 'cer': satirlar,
                                                 'dosya_sayisi': {'cv_egitim': len(egit), 'cv_test': len(test), 'k1': len(k1)}},
                                                indent=2, ensure_ascii=False), encoding='utf-8')
    yuzde = lambda v: '–' if v is None else f'{100 * v:.1f}'
    md = ['# Kanal uyumsuzluğu analizi', '',
          f'Kaynak: {len(egit)} Common Voice eğitim, {len(test)} test kaydı ve 21 K1 kaydı. Betik: `analiz/kanal_uyumsuzlugu.py`.', '',
          '## Bant enerjileri (ortalama güç, dB)', '', '| Kaynak | ' + ' | '.join(f'{a / 1000:g}–{b / 1000:g} kHz' for a, b in bantlar) + ' |',
          '|---|' + '---|' * len(bantlar)]
    md += [f'| {ad} | ' + ' | '.join(f'{v:.1f}' for v in d.values()) + ' |' for ad, d in bant_db.items()]
    md += ['', '## K1 kayıtlarının log-Mel sapması (eğitim ortalaması/std ile z-skoru)', '',
           '| | 7 kHz üstü bant | Bu bantlarda eğitim std (dB) | Diğer bantlarda std (dB) | Ortalama z | En büyük z | \\|z\\|>4 hücre (üst bantlar) |',
           '|---|---|---|---|---|---|---|']
    md += [f"| {n} Mel | {z['ust_bant_sayisi']} | {z['ust_bant_egitim_std_db']:.1f} | {z['diger_bant_egitim_std_db']:.1f} | {z['ust_bant_ort_z']:.1f} | "
           f"{z['ust_bant_max_z']:.1f} | %{100 * z['ust_bant_asiri_uc_orani']:.0f} |" for n, z in zinfo.items()]
    md += ['', '## Neden-sonuç denetimi: 7,5 kHz üstünü kesmek', '', '| Model | Mel | CV test CER | K1 CER | K1 kesilmiş CER | Değişim |', '|---|---|---|---|---|---|']
    fark = lambda r: '–' if None in (r['k1'], r['k1_lp']) else f"{100 * (r['k1_lp'] - r['k1']):+.1f}"
    md += [f"| {r['model']} | {r['mel']} | {yuzde(r['cv_test'])} | {yuzde(r['k1'])} | {yuzde(r['k1_lp'])} | {fark(r)} |" for r in satirlar]
    (CIKTI / 'ozet.md').write_text('\n'.join(md) + '\n', encoding='utf-8')
    print('\n'.join(md))


if __name__ == '__main__':
    {'hazirla': hazirla, 'analiz': analiz}[sys.argv[1] if len(sys.argv) > 1 else 'analiz']()
