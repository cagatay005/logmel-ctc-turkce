# Kişisel kayıt kümelerinin (K1–K4) ses kalitesi karşılaştırması (yalnız NumPy)
import csv
import json
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK))
import numpy as np

from logmel_ctc.logmel import cercevele, guc_spektrumu
from logmel_ctc.ses import SR, ses_oku

KUMELER = {'K1_sessiz': 'K1 sessiz oda (Mustafa)', 'K2_gurultulu': 'K2 gürültülü ortam (Mustafa)', 'K3_ikinci_konusmaci': 'K3 ikinci konuşmacı',
           'K4_yapay_ses': 'K4 yapay ses (ElevenLabs)'}
BANTLAR = [(0, 1000), (1000, 3000), (3000, 6000), (6000, 7500), (7500, 8000)]
CIKTI = KOK / 'results/kisisel'


def istatistikler(yol):
    y = ses_oku(yol)
    e = 10 * np.log10((cercevele(y) ** 2).mean(1) + 1e-12)
    P = guc_spektrumu(cercevele(y)).mean(0); f = np.fft.rfftfreq(512, 1 / SR)
    return {'sure_s': len(y) / SR, 'tepe_dbfs': 20 * np.log10(np.abs(y).max() + 1e-12), 'rms_dbfs': 10 * np.log10(np.mean(y * y) + 1e-12),
            'kirpma': float(np.mean(np.abs(y) >= 0.999)), 'snr_db': float(np.percentile(e, 90) - np.percentile(e, 10)),
            'arka_plan_dbfs': float(np.percentile(e, 10)),
            **{f'bant_{a}_{b}': float(10 * np.log10(P[(f >= a) & (f < b)].mean() + 1e-20)) for a, b in BANTLAR}}


def ana():
    CIKTI.mkdir(parents=True, exist_ok=True)
    sonuc = {}
    for k in KUMELER:
        m = KOK / 'data/kisisel' / f'{k}.csv'
        if not m.exists():
            continue
        satirlar = list(csv.DictReader(open(m, encoding='utf-8-sig')))
        S = [istatistikler(m.parent / r['path']) for r in satirlar if (m.parent / r['path']).exists()]
        sonuc[k] = {anahtar: float(np.mean([s[anahtar] for s in S])) for anahtar in S[0]} | {'n': len(S), 'snr_min': min(s['snr_db'] for s in S),
                                                                                             'snr_max': max(s['snr_db'] for s in S)}
    md = ['# Kişisel kayıtların ses kalitesi', '', 'Ortalamalar. Tahmini SNR: çerçeve enerjisinin %90 ve %10 dilimleri arasındaki fark (kaba ölçü).', '',
          '| Küme | Kayıt | Süre (s) | RMS (dBFS) | Tepe (dBFS) | Arka plan (dBFS) | Tahmini SNR (dB) | SNR aralığı | Kırpılma |', '|---|---|---|---|---|---|---|---|---|']
    for k, r in sonuc.items():
        md.append(f"| {KUMELER[k]} | {r['n']} | {r['sure_s']:.2f} | {r['rms_dbfs']:.1f} | {r['tepe_dbfs']:.1f} | {r['arka_plan_dbfs']:.1f} | "
                  f"{r['snr_db']:.1f} | {r['snr_min']:.0f}–{r['snr_max']:.0f} | %{100 * r['kirpma']:.2f} |")
    md += ['', '## Bant enerjileri (ortalama güç, dB)', '', '| Küme | ' + ' | '.join(f'{a / 1000:g}–{b / 1000:g} kHz' for a, b in BANTLAR) + ' |',
           '|---|' + '---|' * len(BANTLAR)]
    md += [f'| {KUMELER[k]} | ' + ' | '.join(f"{r[f'bant_{a}_{b}']:.1f}" for a, b in BANTLAR) + ' |' for k, r in sonuc.items()]
    (CIKTI / 'kalite.md').write_text('\n'.join(md) + '\n', encoding='utf-8')
    (CIKTI / 'kalite.json').write_text(json.dumps(sonuc, indent=2, ensure_ascii=False), encoding='utf-8')
    print('\n'.join(md))


if __name__ == '__main__':
    ana()
