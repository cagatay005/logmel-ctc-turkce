# README için sade (renksiz) işlem akışı çizeneği
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

KLASOR = Path(__file__).resolve().parent
SATIR1 = ['Ses\n16 kHz', 'Çerçeveleme\n25 ms / 10 ms', 'Hann penceresi\n+ 512 FFT', 'Mel filtre bankası\n40 bant', 'log\n10·log10']
SATIR2 = ['CNN\nfrekans örüntüleri', 'BiLSTM\nzaman bağlamı', 'CTC\nhizalamasız çözme', 'Metin']
G, Y, ARA = 2.0, 0.9, 0.55   # kutu genişliği, yüksekliği, kutular arası boşluk


def kutu(ax, x, y, yazi):
    ax.add_patch(FancyBboxPatch((x, y), G, Y, boxstyle='round,pad=0.02,rounding_size=0.08', fc='white', ec='black', lw=1.2))
    ax.text(x + G / 2, y + Y / 2, yazi, ha='center', va='center', fontsize=10.5, linespacing=1.25)


def ok(ax, a, b):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle='-|>', mutation_scale=14, color='black', lw=1.2, shrinkA=0, shrinkB=0))


def ciz():
    fig, ax = plt.subplots(figsize=(13, 3.6))
    y1, y2 = 1.6, 0.0
    for i, s in enumerate(SATIR1):
        x = i * (G + ARA); kutu(ax, x, y1, s)
        if i:
            ok(ax, (x - ARA, y1 + Y / 2), (x, y1 + Y / 2))
    bas = (len(SATIR1) - len(SATIR2)) * (G + ARA) / 2   # ikinci satır ortalı
    for i, s in enumerate(SATIR2):
        x = bas + i * (G + ARA); kutu(ax, x, y2, s)
        if i:
            ok(ax, (x - ARA, y2 + Y / 2), (x, y2 + Y / 2))
    # log kutusundan CNN kutusuna dirsekli ok
    son = (len(SATIR1) - 1) * (G + ARA) + G / 2; orta = (y1 + y2 + Y) / 2
    ax.plot([son, son, bas + G / 2], [y1, orta, orta], color='black', lw=1.2)
    ok(ax, (bas + G / 2, orta), (bas + G / 2, y2 + Y))
    ax.text(son + 0.1, orta + 0.08, 'log-Mel', fontsize=9.5, style='italic')
    ax.set_xlim(-0.1, len(SATIR1) * (G + ARA) - ARA + 0.1); ax.set_ylim(-0.1, y1 + Y + 0.1)
    ax.set_aspect('equal'); ax.axis('off')
    fig.savefig(KLASOR / 'akis_cizenegi.png', dpi=150, bbox_inches='tight', facecolor='white'); plt.close(fig)


if __name__ == '__main__':
    ciz()
