# Rapor şekilleri
import csv
import json
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
CIKTI = KOK / 'results/rapor'
# Raporda deneyler ardışık numaralanır (D1–D6); depodaki klasör adları değişmez.
RAPOR_KODU = {'D1_temel': 'D1', 'D3_40mel': 'D2', 'D4_20ms': 'D3', 'D5_cnnsiz': 'D4', 'D9_gurultulu_egitim': 'D5', 'D8_gelistirilmis': 'D6'}
MODELLER = [('D1_temel', 'D1 (80 Mel)', '#bbbbbb', '--'), ('D5_cnnsiz', 'D4 (CNN\'siz)', '#999999', ':'),
          ('D3_40mel', 'D2 (40 Mel)', '#5b8bd0', '-'), ('D9_gurultulu_egitim', 'D5 (D2 + gürültüyle eğitim)', '#e08b2c', '-'),
          ('D8_gelistirilmis', 'D6 (nihai)', '#2f8a4a', '-')]


def yazi_tipi():
    # Şekillerdeki yazılar da rapor gövdesiyle aynı yazı tipinde (Times New Roman; eksik simgeler için DejaVu)
    import matplotlib
    matplotlib.rcParams['font.family'] = ['Times New Roman', 'DejaVu Serif', 'DejaVu Sans']
    matplotlib.rcParams['mathtext.fontset'] = 'stix'
KOSULLAR = [('temiz', 'Temiz'), ('20dB', '20 dB'), ('10dB', '10 dB'), ('0dB', '0 dB')]
KUMELER = [('K1_sessiz', 'K1\nsessiz oda'), ('K2_gurultulu', 'K2\nbelgesel açık'), ('K3_ikinci_konusmaci', 'K3\nikinci konuşmacı'), ('K4_yapay_ses', 'K4\nyapay ses')]


def ana():
    yazi_tipi()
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


# Nihai model (depo: D8, rapor: D6) mimarisi
def mimari():
    yazi_tipi()
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
    bloklar = [('Log-Mel\ngirdi', 'T × 40', '#dbe8f7'), ('Evrişim 3×3\n32 kanal\n+ ReLU', 'T × 40 × 32', '#fbe3cf'),
              ('Havuz\n(frekans ÷2)', 'T × 20 × 32', '#fbe3cf'), ('Evrişim 3×3\n32 kanal\nzaman adımı 2', 'T/2 × 20 × 32', '#fbe3cf'),
              ('Havuz\n(frekans ÷2)', 'T/2 × 10 × 32', '#fbe3cf'), ('Düzleştir', 'T/2 × 320', '#fff2c6'),
              ('BiLSTM\n3 katman\n256 + 256', 'T/2 × 512', '#e5d9f2'), ('Dropout 0,3\nDoğrusal\n+ log-softmax', 'T/2 × 31', '#d6eed9'),
              ('CTC kaybı /\naçgözlü\nçözme', 'metin', '#eeeeee')]
    fig, ax = plt.subplots(figsize=(13, 2.2)); ax.set_xlim(0, len(bloklar) * 1.45); ax.set_ylim(-0.75, 1.1); ax.axis('off')
    for i, (ad, boyut, renk) in enumerate(bloklar):
        x = i * 1.45
        ax.add_patch(FancyBboxPatch((x + 0.05, 0.05), 1.15, 0.9, boxstyle='round,pad=0.02,rounding_size=0.08', fc=renk, ec='#555', lw=1))
        ax.text(x + 0.625, 0.5, ad, ha='center', va='center', fontsize=8.8, linespacing=1.1)
        ax.text(x + 0.625, -0.22, boyut, ha='center', va='center', fontsize=9, color='#2a5ca8', weight='bold')
        if i < len(bloklar) - 1:
            ax.add_patch(FancyArrowPatch((x + 1.22, 0.5), (x + 1.48, 0.5), arrowstyle='-|>', mutation_scale=10, color='#444'))
    ax.text(0, -0.62, 'T: 10 ms\'lik çerçeve sayısı. Toplam 4 363 135 parametre; 31 sınıf = 29 Türkçe harf + boşluk + CTC boş sembolü. '
            'Temel model (D1/D2): 16 ve 32 kanallı iki evrişim, zaman seyreltmesi yok, 2 × 128 BiLSTM.', fontsize=8.5, color='#444')
    fig.savefig(CIKTI / 'mimari.png', dpi=200, bbox_inches='tight'); plt.close(fig)


# Gantt şeması
def takvim():
    yazi_tipi()
    import datetime as dt
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.dates as mdates
    import matplotlib.pyplot as plt
    D = lambda s: dt.date(2026, int(s.split('.')[1]), int(s.split('.')[0]))
    bugun = D('13.12')   # 14.12 (yedek gün) henüz planlanan
    gorevler = [('Log-Mel, model kodu, pilot kayıtlar, D1–D4', '25.10', '26.10'), ('GitHub deposu, geliştirme günlüğü', '26.11', '26.11'),
             ('K1 kayıtları (sessiz oda)', '28.11', '28.11'), ('Modüler kod, testler, log-Mel ve kanal analizi', '06.12', '06.12'),
             ('D5 ve D6 eğitimleri, sınırlı cümle demosu', '06.12', '07.12'), ('K2–K4 kayıtları, değerlendirme, rapor taslağı', '07.12', '07.12'),
             ('Rapor gözden geçirme', '08.12', '11.12'), ('Sunum ve canlı demo provası', '12.12', '12.12'), ('Son kontrol, sürüm 1.0', '13.12', '13.12'),
             ('Yedek süre', '14.12', '14.12')]
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 3.2), sharey=True, gridspec_kw={'width_ratios': [1.5, 5.5], 'wspace': 0.04})
    araliklar = [(D('23.10'), D('01.11')), (D('24.11'), D('19.12'))]
    for ax, (alt, ust) in zip((a1, a2), araliklar):
        for i, (ad, a, b) in enumerate(gorevler):
            baslangic, bitis = D(a), D(b) + dt.timedelta(days=1)
            if bitis < alt or baslangic > ust:
                continue
            bitti = D(b) <= bugun
            ax.barh(i, (bitis - baslangic).days, left=baslangic, height=0.55, color='#2f6fb0' if bitti else '#ffffff', edgecolor='#2f6fb0',
                    hatch=None if bitti else '////', lw=1)
            sol = i == len(gorevler) - 1   # son satırın etiketi teslim çizgileriyle çakışmasın diye çubuğun soluna
            ax.text((baslangic - dt.timedelta(days=0.5)) if sol else (bitis + dt.timedelta(days=0.5)), i, f'{a}' + (f'–{b}' if a != b else '') + (' ✓' if bitti else ''), va='center',
                    fontsize=8.5, color='#222' if bitti else '#2f6fb0', ha='right' if sol else 'left')
        ax.set_xlim(alt, ust); ax.grid(axis='x', alpha=.3)
        ax.xaxis.set_major_formatter(mdates.DateFormatter('%d.%m')); ax.tick_params(axis='x', labelsize=8)
    a1.xaxis.set_major_locator(mdates.DayLocator(bymonthday=[25])); a2.xaxis.set_major_locator(mdates.WeekdayLocator(byweekday=0))
    a1.spines['right'].set_visible(False); a2.spines['left'].set_visible(False); a2.tick_params(axis='y', length=0)
    for ax, x in ((a1, 1), (a2, 0)):   # kırık eksen işaretleri
        ax.plot([x - .015 * (1 if x else 0) * 6, x + .015 * (0 if x else 1)], [-.02, .02], transform=ax.transAxes, color='k', lw=1, clip_on=False)
    a1.set_yticks(range(len(gorevler)), [t[0] for t in gorevler], fontsize=9); a1.set_ylim(len(gorevler) - 0.4, -1.7)
    a2.axvline(D('15.12'), color='#2f8a4a', ls='--', lw=1.2); a2.text(D('15.12') - dt.timedelta(days=0.3), -1.3, 'teslime hazır 14.12', color='#2f8a4a', fontsize=8.5, ha='right', va='center')
    a2.axvline(D('15.12') + dt.timedelta(days=0.5), color='#c0392b', ls='--', lw=1.2); a2.text(D('15.12') + dt.timedelta(days=0.8), -0.65, 'teslim 15.12', color='#c0392b', fontsize=8.5, ha='left', va='center')
    fig.savefig(CIKTI / 'takvim.png', dpi=200, bbox_inches='tight'); plt.close(fig)



# Kesme deneyi (results/kanal_analizi/ozet.json'daki ölçümlerden, rapor numaralarıyla)
def kesme():
    yazi_tipi()
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    import numpy as np
    satirlar = json.loads((KOK / 'results/kanal_analizi/ozet.json').read_text(encoding='utf-8'))['cer']
    aciklama = {'D1_temel': 'temel', 'D4_20ms': '20 ms', 'D5_cnnsiz': "CNN'siz", 'D3_40mel': '40 Mel'}
    fig, ax = plt.subplots(figsize=(9, 4.2), layout='constrained')
    x = np.arange(len(satirlar)); w = .27
    for k, (anahtar, etk) in enumerate([('cv_test', 'Common Voice test'), ('k1', 'K1 özgün'), ('k1_lp', 'K1, 7,5 kHz üstü kesilmiş')]):
        b = ax.bar(x + (k - 1) * w, [100 * r[anahtar] for r in satirlar], w, label=etk)
        ax.bar_label(b, fmt='%.0f', fontsize=9)
    ax.set_xticks(x, [f"{RAPOR_KODU[r['model']]} – {aciklama[r['model']]}\n({r['mel']} Mel)" for r in satirlar], fontsize=10)
    ax.set(ylabel='CER (%)', title="Üst frekansları kesmek 80 Mel modellerini iyileştiriyor, 40 Mel'i etkilemiyor")
    ax.legend(); ax.grid(axis='y', alpha=.3)
    fig.savefig(CIKTI / 'kesme_deneyi.png', dpi=200); plt.close(fig)


if __name__ == '__main__':
    ana()
    mimari()
    takvim()
    kesme()
