# Rapor için özet sonuç şekli
import csv
import json
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
CIKTI = KOK / 'results/rapor'
MODELLER = [('D1_temel', 'D1 (80 Mel)', '#bbbbbb', '--'), ('D5_cnnsiz', 'D5 (CNN\'siz)', '#999999', ':'),
          ('D3_40mel', 'D3 (40 Mel)', '#5b8bd0', '-'), ('D9_gurultulu_egitim', 'D9 (D3 + gürültüyle eğitim)', '#e08b2c', '-'),
          ('D8_gelistirilmis', 'D8 (nihai)', '#2f8a4a', '-')]
KOSULLAR = [('temiz', 'Temiz'), ('20dB', '20 dB'), ('10dB', '10 dB'), ('0dB', '0 dB')]
KUMELER = [('K1_sessiz', 'K1\nsessiz oda'), ('K2_gurultulu', 'K2\nbelgesel açık'), ('K3_ikinci_konusmaci', 'K3\nikinci konuşmacı'), ('K4_yapay_ses', 'K4\nyapay ses')]


def ana():
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    import numpy as np
    ozet = {r['deney']: r for r in csv.DictReader(open(KOK / 'results/deneyler/ozet.csv', encoding='utf-8-sig'))}
    kis = json.loads((KOK / 'results/kisisel/ozet.json').read_text(encoding='utf-8'))
    CIKTI.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(1, 2, figsize=(11, 3.9), layout='constrained', gridspec_kw={'width_ratios': [1.05, 1]})
    for anahtar, ad, renk, ls in MODELLER:
        v = [100 * float(ozet[anahtar][f'test_{c}_CER']) for c, _ in KOSULLAR]
        ax[0].plot([l for _, l in KOSULLAR], v, marker='o', color=renk, ls=ls, lw=2.4 if anahtar == 'D8_gelistirilmis' else 1.6, label=ad)
        ax[0].annotate(f'{v[-1]:.0f}', (3, v[-1]), xytext=(6, 0), textcoords='offset points', va='center', fontsize=8, color=renk)
    ax[0].set(ylabel='CER (%)', ylim=(0, 105), title='(a) Common Voice testi (398 kayıt): beyaz gürültü düzeyine göre')
    ax[0].grid(alpha=.3); ax[0].legend(fontsize=8, loc='upper left')
    goster = [m for m in MODELLER if m[0] != 'D5_cnnsiz']
    x = np.arange(len(KUMELER)); w = 0.8 / len(goster)
    for i, (anahtar, ad, renk, _) in enumerate(goster):
        degerler = [100 * kis[s][anahtar]['temiz']['cer'] for s, _ in KUMELER]
        b = ax[1].bar(x + (i - (len(goster) - 1) / 2) * w, degerler, w, color=renk, label=ad)
        ax[1].bar_label(b, fmt='%.0f', fontsize=7.5, padding=1)
    ax[1].set_xticks(x, [l for _, l in KUMELER]); ax[1].set(ylabel='CER (%)', ylim=(0, 112), title='(b) Kişisel kayıtlar, temiz')
    ax[1].grid(axis='y', alpha=.3); ax[1].legend(fontsize=8, ncol=2, loc='upper center')
    fig.savefig(CIKTI / 'sonuclar.png', dpi=200); plt.close(fig)
    print(CIKTI / 'sonuclar.png')


if __name__ == '__main__':
    ana()
