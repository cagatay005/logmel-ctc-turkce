# Proje karikatürleri
import math
import shutil
import subprocess
from pathlib import Path

CIKTI = Path(__file__).resolve().parent
W, H = 520, 400            # bir karenin boyutu
FONT = "'Comic Relief', 'Comic Sans MS', 'DejaVu Sans', sans-serif"


def kacis(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


# Çöp adam
def cubuk(x, y, s=1.0, sol_kol=(-140, -40), sag_kol=(-40, 30), bacak=(-110, -70), agiz='smile', gozler='dot', ek=''):
    def parca(ac, uzunluk, ox, oy):
        a = math.radians(ac)
        return ox + uzunluk * s * math.cos(a), oy - uzunluk * s * math.sin(a)
    boyun = (x, y - 70 * s); head = (x, y - 92 * s)
    sh = (x, y - 58 * s)
    al = parca(-sol_kol[0] if False else sol_kol[0], 34, *sh); al2 = parca(sol_kol[1], 30, *al)
    ar = parca(sag_kol[0], 34, *sh); ar2 = parca(sag_kol[1], 30, *ar)
    ll = parca(bacak[0], 52, x, y); lr = parca(bacak[1], 52, x, y)
    p = [f'<g stroke="#222" stroke-width="{4 * s:.1f}" stroke-linecap="round" stroke-linejoin="round" fill="none">',
         f'<circle cx="{head[0]}" cy="{head[1]}" r="{22 * s}" fill="white"/>',
         f'<line x1="{boyun[0]}" y1="{boyun[1]}" x2="{x}" y2="{y}"/>',
         f'<polyline points="{sh[0]},{sh[1]} {al[0]:.1f},{al[1]:.1f} {al2[0]:.1f},{al2[1]:.1f}"/>',
         f'<polyline points="{sh[0]},{sh[1]} {ar[0]:.1f},{ar[1]:.1f} {ar2[0]:.1f},{ar2[1]:.1f}"/>',
         f'<line x1="{x}" y1="{y}" x2="{ll[0]:.1f}" y2="{ll[1]:.1f}"/><line x1="{x}" y1="{y}" x2="{lr[0]:.1f}" y2="{lr[1]:.1f}"/>']
    hx, hy = head
    if gozler == 'dot':
        p += [f'<circle cx="{hx - 7 * s}" cy="{hy - 5 * s}" r="{2.2 * s}" fill="#222" stroke="none"/>',
              f'<circle cx="{hx + 7 * s}" cy="{hy - 5 * s}" r="{2.2 * s}" fill="#222" stroke="none"/>']
    elif gozler == 'wide':
        p += [f'<circle cx="{hx - 8 * s}" cy="{hy - 5 * s}" r="{5 * s}" stroke-width="{2 * s}"/>',
              f'<circle cx="{hx + 8 * s}" cy="{hy - 5 * s}" r="{5 * s}" stroke-width="{2 * s}"/>',
              f'<circle cx="{hx - 8 * s}" cy="{hy - 5 * s}" r="{1.6 * s}" fill="#222"/><circle cx="{hx + 8 * s}" cy="{hy - 5 * s}" r="{1.6 * s}" fill="#222"/>']
    elif gozler == 'tired':
        p += [f'<line x1="{hx - 12 * s}" y1="{hy - 5 * s}" x2="{hx - 3 * s}" y2="{hy - 5 * s}" stroke-width="{2.5 * s}"/>',
              f'<line x1="{hx + 3 * s}" y1="{hy - 5 * s}" x2="{hx + 12 * s}" y2="{hy - 5 * s}" stroke-width="{2.5 * s}"/>']
    if agiz == 'smile':
        p.append(f'<path d="M{hx - 9 * s},{hy + 6 * s} Q{hx},{hy + 15 * s} {hx + 9 * s},{hy + 6 * s}" stroke-width="{2.5 * s}"/>')
    elif agiz == 'open':
        p.append(f'<ellipse cx="{hx}" cy="{hy + 9 * s}" rx="{6 * s}" ry="{5 * s}" fill="#222" stroke="none"/>')
    elif agiz == 'flat':
        p.append(f'<line x1="{hx - 8 * s}" y1="{hy + 9 * s}" x2="{hx + 8 * s}" y2="{hy + 9 * s}" stroke-width="{2.5 * s}"/>')
    elif agiz == 'wavy':
        p.append(f'<path d="M{hx - 10 * s},{hy + 10 * s} q{3 * s},-{5 * s} {5 * s},0 t{5 * s},0 t{5 * s},0 t{5 * s},0" stroke-width="{2.3 * s}"/>')
    p.append(ek + '</g>')
    return ''.join(p), ar2, al2


# Konuşma (veya düşünce) balonu
def balon(x, y, w, h, yazi, kuyruk, buyukluk=17, dusunce=False, renk='#222'):
    metin_satirlari = yazi.split('\n')
    t = [f'<g font-family="{FONT}" font-size="{buyukluk}" fill="{renk}">']
    if dusunce:
        t.append(f'<ellipse cx="{x + w / 2}" cy="{y + h / 2}" rx="{w / 2}" ry="{h / 2}" fill="white" stroke="#222" stroke-width="2.5"/>')
        for k, r in enumerate((9, 6, 4)):
            cx = x + w / 2 + (kuyruk[0] - x - w / 2) * (0.55 + 0.17 * k); cy = y + h + (kuyruk[1] - y - h) * (0.35 + 0.25 * k)
            t.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r}" fill="white" stroke="#222" stroke-width="2"/>')
    else:
        bx = x + w * 0.35
        t.append(f'<path d="M{bx},{y + h - 2} L{kuyruk[0]},{kuyruk[1]} L{bx + 26},{y + h - 2}" fill="white" stroke="#222" stroke-width="2.5" stroke-linejoin="round"/>')
        t.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="18" fill="white" stroke="#222" stroke-width="2.5"/>')
        t.append(f'<rect x="{bx + 2}" y="{y + h - 6}" width="22" height="8" fill="white"/>')
    y0 = y + h / 2 - (len(metin_satirlari) - 1) * buyukluk * 0.62
    for i, satir_metni in enumerate(metin_satirlari):
        t.append(f'<text x="{x + w / 2}" y="{y0 + i * buyukluk * 1.24:.1f}" text-anchor="middle" dominant-baseline="middle">{kacis(satir_metni)}</text>')
    t.append('</g>')
    return ''.join(t)


def dizustu(x, y, ekran, renk='#1d3b2a', yazi_rengi='#7CFC9A', buyukluk=15, etiket='CNN-BiLSTM-CTC'):
    metin_satirlari = ekran.split('\n')
    s = [f'<g><rect x="{x}" y="{y}" width="170" height="104" rx="8" fill="#333" stroke="#222" stroke-width="3"/>',
         f'<rect x="{x + 8}" y="{y + 8}" width="154" height="84" rx="4" fill="{renk}"/>',
         f'<path d="M{x - 18},{y + 104} L{x + 188},{y + 104} L{x + 176},{y + 118} L{x - 6},{y + 118} Z" fill="#555" stroke="#222" stroke-width="3"/>',
         f'<text x="{x + 85}" y="{y + 135}" text-anchor="middle" font-family="DejaVu Sans" font-size="11" fill="#555">{etiket}</text>']
    y0 = y + 50 - (len(metin_satirlari) - 1) * buyukluk * 0.62
    s += [f'<text x="{x + 85}" y="{y0 + i * buyukluk * 1.25:.1f}" text-anchor="middle" dominant-baseline="middle" font-family="DejaVu Sans Mono" '
          f'font-size="{buyukluk}" fill="{yazi_rengi}">{kacis(l)}</text>' for i, l in enumerate(metin_satirlari)]
    return ''.join(s) + '</g>'


def telefon(x, y, aci=0):
    return (f'<g transform="rotate({aci} {x} {y})"><rect x="{x - 9}" y="{y - 17}" width="18" height="34" rx="4" fill="#444" stroke="#222" stroke-width="2"/>'
            f'<rect x="{x - 6}" y="{y - 12}" width="12" height="22" rx="1.5" fill="#9fd3ff"/></g>')


def panel(i, baslik, govde, aciklama):
    ox, oy = (i % 2) * (W + 24) + 24, (i // 2) * (H + 24) + 24
    return (f'<g transform="translate({ox},{oy})"><rect x="0" y="0" width="{W}" height="{H}" rx="10" fill="#fffdf7" stroke="#222" stroke-width="3.5"/>'
            f'<rect x="0" y="0" width="{W}" height="38" rx="10" fill="#222"/><rect x="0" y="20" width="{W}" height="18" fill="#222"/>'
            f'<text x="16" y="26" font-family="{FONT}" font-size="19" font-weight="bold" fill="white">{i + 1}. {kacis(baslik)}</text>'
            f'{govde}'
            f'<rect x="10" y="{H - 52}" width="{W - 20}" height="42" rx="6" fill="#fff3cf" stroke="#c9a040" stroke-width="1.5"/>'
            f'<text x="{W / 2}" y="{H - 31}" text-anchor="middle" dominant-baseline="middle" font-family="{FONT}" font-size="15" fill="#333">{kacis(aciklama)}</text></g>')


def olustur():
    # 1) Sessiz oda: D3 gerçek çıktısı
    adam, sag_el, _ = cubuk(120, 262, sag_kol=(-20, 70), sol_kol=(-115, -80), agiz='open')
    b1 = adam + telefon(sag_el[0] + 4, sag_el[1] - 8, -15)
    b1 += balon(28, 56, 220, 62, 'Bugün hava\noldukça güzel.', (118, 150))
    b1 += dizustu(300, 150, 'bu gü hala\nolgukta güzendım', buyukluk=14)
    b1 += balon(290, 52, 210, 70, 'CER %38: harflerin\nçoğu yerinde!', (360, 148), buyukluk=15)
    p1 = panel(0, 'Sessiz oda (K1)', b1, 'D3 (40 Mel) senin sesini ilk kez duyuyor — fena değil.')

    # 2) Gürültü eklenince: aynı kayıt + 20 dB beyaz gürültü (karlı TV metaforu)
    adam2, el2, _ = cubuk(110, 262, sag_kol=(-15, 70), sol_kol=(-120, -80), agiz='open', gozler='tired')
    b2 = adam2 + telefon(el2[0] + 4, el2[1] - 8, -15)
    import random
    rastgele = random.Random(3)
    kar = ''.join(f'<rect x="{208 + rastgele.random() * 100:.1f}" y="{78 + rastgele.random() * 64:.1f}" width="3" height="3" fill="{rastgele.choice(["#fff", "#bbb", "#777"])}"/>'
                  for _ in range(260))
    b2 += ('<g><rect x="200" y="70" width="120" height="84" rx="6" fill="#444" stroke="#222" stroke-width="3"/>'
           f'<rect x="208" y="78" width="104" height="68" fill="#555"/>{kar}<line x1="240" y1="154" x2="225" y2="176" stroke="#222" stroke-width="3"/>'
           '<line x1="280" y1="154" x2="295" y2="176" stroke="#222" stroke-width="3"/></g>'
           f'<text x="262" y="196" text-anchor="middle" font-family="{FONT}" font-size="17" fill="#c0392b">şşşşşşş</text>')
    for k in range(3):
        b2 += f'<path d="M{330 + 14 * k},{90 - 4 * k} q 8,22 0,44" fill="none" stroke="#c0392b" stroke-width="3" stroke-linecap="round"/>'
    b2 += balon(18, 58, 170, 56, 'Bugün hava...', (110, 150))
    b2 += dizustu(320, 175, 'hıziz\nhalğlzısızze', renk='#3b1d1d', yazi_rengi='#ff9c9c', buyukluk=14)
    b2 += balon(370, 54, 135, 56, '20 dB\'de\nCER %75', (420, 172), buyukluk=15)
    p2 = panel(1, 'Gürültü eklenince (20 dB)', b2, 'Gürültüsüz eğitilen model, "şşşş"i harf sanıyor → D9.')

    # 3) CTC boş sembol platosu
    adam3, _, _ = cubuk(130, 262, sag_kol=(-60, -100), sol_kol=(-120, -60), agiz='flat', gozler='tired',
                        ek='<text x="162" y="168" font-family="DejaVu Sans" font-size="18" fill="#555" stroke="none">z z z</text>')
    b3 = adam3
    b3 += dizustu(290, 150, '_ _ _ _ _ _\n_ _ _ _ _ _', buyukluk=17)
    b3 += balon(300, 52, 200, 70, '1. dönem:\nCER %100', (370, 148), buyukluk=16)
    b3 += balon(30, 60, 190, 62, 'Bir şey\nyazacak mı?', (130, 152), buyukluk=15, dusunce=True)
    p3 = panel(2, 'CTC\'nin ilk dönemleri', b3, 'Model önce yalnız "boş" sembol üretir; sabırla bekle (en az 15 dönem).')

    # 4) 80 Mel kanal şoku
    adam4, el4, _ = cubuk(110, 262, sag_kol=(-20, 70), sol_kol=(-120, -80), agiz='open')
    b4 = adam4 + telefon(el4[0] + 4, el4[1] - 8, -15)
    b4 += balon(20, 56, 190, 62, 'Bugün hava\noldukça güzel.', (108, 150))
    b4 += dizustu(300, 150, 'ieeli ieizez', renk='#3b1d1d', yazi_rengi='#ff9c9c', buyukluk=15, etiket='80 Mel model (D1)')
    b4 += balon(250, 50, 255, 82, '7,5 kHz üstünde ses mi?!\nEğitimde hiç görmedim!', (370, 148), buyukluk=15)
    p4 = panel(3, '80 Mel\'in kanal şoku', b4, 'Telefon 7,5 kHz üstünü kaydediyor, Common Voice kesiyor.')

    toplam_g, toplam_y = 2 * W + 72, 2 * H + 72
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{toplam_g}" height="{toplam_y + 34}" viewBox="0 0 {toplam_g} {toplam_y + 34}">'
           f'<rect width="100%" height="100%" fill="white"/>{p1}{p2}{p3}{p4}'
           f'<text x="{toplam_g / 2}" y="{toplam_y + 14}" text-anchor="middle" font-family="DejaVu Sans" font-size="13" fill="#666">'
           f'Ekranlardaki model çıktıları projenin gerçek sonuçlarıdır: "Bugün hava oldukça güzel" (K1_sessiz_16) — D3 temiz ve 20 dB, D1 temiz; 3. kare: duman testi.</text></svg>')
    (CIKTI / 'karikatur.svg').write_text(svg, encoding='utf-8')
    if shutil.which('rsvg-convert'):
        subprocess.run(['rsvg-convert', '-z', '1.6', '-o', str(CIKTI / 'karikatur.png'), str(CIKTI / 'karikatur.svg')], check=True)
    print(CIKTI / 'karikatur.png')


if __name__ == '__main__':
    olustur()
