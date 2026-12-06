# Kullanım durumu (use-case) çizeneği
import math
from pathlib import Path

CIKTI = Path(__file__).resolve().parent
MAVI, YESIL, TURUNCU = ('#e8f1ff', '#3f6fb0'), ('#eef8ee', '#3f8a52'), ('#fff3e0', '#b07a1e')
KULLANIM_DURUMLARI = {  # anahtar: (etiket, x, y, renk)
    'duman': ('Duman testi çalıştır', 30, 56, MAVI), 'deney': ('Deney serisini çalıştır\n(D1–D9)', 30, 48, MAVI),
    'egit': ('Modeli eğit', 30, 40, MAVI), 'test': ('Modeli test et\n(temiz + 20/10/0 dB)', 30, 30, MAVI),
    'analiz': ('Log-Mel parametre\nanalizi yap', 30, 20, MAVI), 'kayit': ('Kişisel kayıt ekle\n(K1–K4)', 30, 11, MAVI),
    'veri': ('Eğitim verisini hazırla', 30, 2, MAVI),
    'gegit': ('Gürültüyle eğit', 58, 55.5, TURUNCU), 'sizinti': ('Sızıntı denetimi', 58, 47.5, YESIL), 'gurultu': ('Gürültü ekle (SNR)', 58, 39.5, YESIL),
    'logmel': ('Log-Mel çıkar', 58, 31.5, YESIL), 'ctc': ('CTC ile çöz', 58, 23.5, YESIL), 'olc': ('WER / CER hesapla', 58, 15.5, YESIL),
    'sozluk': ('Sözlükle düzelt', 58, 2, TURUNCU),
    'mikrofon': ('Mikrofondan konuşmayı\nmetne çevir', 85, 33, MAVI), 'dosya': ('Ses dosyasını\nmetne çevir', 85, 22, MAVI),
}
AKTORLER = {'arastirmaci': ('Araştırmacı\n(öğrenci)', 3, 33), 'cv': ('Common Voice\n«dış sistem»', 3, 3), 'kullanici': ('Demo kullanıcısı', 109, 27)}
ILISKILER = [('arastirmaci', u) for u in ('duman', 'deney', 'egit', 'test', 'analiz', 'kayit', 'veri')] + \
        [('cv', 'veri'), ('kullanici', 'mikrofon'), ('kullanici', 'dosya')]
ICERIR = [('egit', 'sizinti'), ('egit', 'logmel'), ('test', 'sizinti'), ('test', 'gurultu'), ('test', 'logmel'), ('test', 'ctc'),
           ('test', 'olc'), ('analiz', 'logmel'), ('mikrofon', 'logmel'), ('mikrofon', 'ctc'), ('dosya', 'logmel'), ('dosya', 'ctc'),
           ('deney', 'egit'), ('deney', 'test')]
GENISLETIR = [('gegit', 'egit'), ('sozluk', 'test'), ('sozluk', 'mikrofon')]
A, B = 10.5, 3.3   # elips yarı eksenleri


def kenar_noktasi(x, y, tx, ty):
    t = math.atan2((ty - y) / B, (tx - x) / A)
    return x + A * math.cos(t), y + B * math.sin(t)


def ana():
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    from matplotlib.patches import Circle, Ellipse, FancyArrowPatch, FancyBboxPatch
    fig, ax = plt.subplots(figsize=(15, 8.6))
    ax.set_xlim(-6, 116); ax.set_ylim(-5, 66); ax.set_aspect('equal'); ax.axis('off')
    ax.add_patch(FancyBboxPatch((17, -2.5), 81, 63, boxstyle='round,pad=0,rounding_size=2', fc='#fcfcfc', ec='#444', lw=1.5, zorder=0))
    ax.text(57.5, 59, 'logmel-ctc-turkce', ha='center', fontsize=12, weight='bold')
    for k, (etk, x, y, (fc, ec)) in KULLANIM_DURUMLARI.items():
        ax.add_patch(Ellipse((x, y), 2 * A, 2 * B, fc=fc, ec=ec, lw=1.3, zorder=3))
        ax.text(x, y, etk, ha='center', va='center', fontsize=8.8, zorder=4, linespacing=1.15)
    for k, (etk, x, y) in AKTORLER.items():
        ax.add_patch(Circle((x, y + 3.6), 0.9, fill=False, lw=1.5, zorder=3))
        ax.plot([x, x], [y + 2.7, y - 0.3], 'k', lw=1.5); ax.plot([x - 1.7, x + 1.7], [y + 1.8, y + 1.8], 'k', lw=1.5)
        ax.plot([x, x - 1.3], [y - 0.3, y - 2.6], 'k', lw=1.5); ax.plot([x, x + 1.3], [y - 0.3, y - 2.6], 'k', lw=1.5)
        ax.text(x, y - 3.3, etk, ha='center', va='top', fontsize=9.5, weight='bold')
    for a, u in ILISKILER:
        _, ax_, ay = AKTORLER[a]; _, ux, uy, _ = KULLANIM_DURUMLARI[u]
        sx = ax_ + (2.2 if ux > ax_ else -2.2)
        ex, ey = kenar_noktasi(ux, uy, sx, ay + 1)
        ax.plot([sx, ex], [ay + 1, ey], color='#333', lw=1.1, zorder=2)

    def kesikli(a, b, renk, yaricap=0.0):
        _, xa, ya, _ = KULLANIM_DURUMLARI[a]; _, xb, yb, _ = KULLANIM_DURUMLARI[b]
        if xa == xb:   # aynı sütun: sağdan kavisle bağla
            p0, p1, yaricap = (xa + A * .92, ya - B * .5), (xb + A * .92, yb + B * .5), -0.45 if ya > yb else 0.45
        else:
            p0, p1 = kenar_noktasi(xa, ya, xb, yb), kenar_noktasi(xb, yb, xa, ya)
        ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle='-|>', mutation_scale=11, color=renk, lw=1.1, ls=(0, (4, 3)),
                                     connectionstyle=f'arc3,rad={yaricap}', zorder=2))
    for a, b in ICERIR:
        kesikli(a, b, YESIL[1], yaricap=0.25 if a == 'deney' and b == 'test' else 0)
    for a, b in GENISLETIR:
        kesikli(a, b, TURUNCU[1])
    tutamaclar = [Line2D([], [], color='#333', lw=1.2, label='aktör ilişkisi'),
                  Line2D([], [], color=YESIL[1], ls='--', lw=1.2, label='«include»: her seferinde dahil'),
                  Line2D([], [], color=TURUNCU[1], ls='--', lw=1.2, label='«extend»: isteğe bağlı (--noise-aug, --lexicon)')]
    ax.legend(handles=tutamaclar, loc='upper center', bbox_to_anchor=(0.5, 0.02), ncol=3, fontsize=9, frameon=False)
    fig.savefig(CIKTI / 'usecase_cizenegi.png', dpi=170, bbox_inches='tight'); fig.savefig(CIKTI / 'usecase_cizenegi.svg', bbox_inches='tight')
    plt.close(fig)


if __name__ == '__main__':
    ana()
