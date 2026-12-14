# İstatistiksel anlamlılık, harf düzeyinde hata analizi ve sözlük dışı kelimeler
import csv
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK))
import numpy as np

SONUC_KLASORU = KOK / 'results/deneyler'
CIKTI = KOK / 'results/istatistik'
GRUPLAR = {'Ünlü': 'aeıioöuü', 'Patlamalı': 'pbtdkgçc', 'Sürtünmeli': 'fvszşjh', 'Akıcı': 'lrmny', 'ğ': 'ğ', 'Boşluk': ' '}
B = 2000


# Levenshtein hizalaması
def hizala(referans, tahmin):
    n, m = len(referans), len(tahmin)
    d = np.zeros((n + 1, m + 1), dtype=np.int32); d[:, 0] = np.arange(n + 1); d[0, :] = np.arange(m + 1)
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            d[i, j] = min(d[i - 1, j] + 1, d[i, j - 1] + 1, d[i - 1, j - 1] + (referans[i - 1] != tahmin[j - 1]))
    cikti, i, j = [], n, m
    while i or j:
        if i and j and d[i, j] == d[i - 1, j - 1] + (referans[i - 1] != tahmin[j - 1]):
            cikti.append((referans[i - 1], tahmin[j - 1])); i -= 1; j -= 1
        elif i and d[i, j] == d[i - 1, j] + 1:
            cikti.append((referans[i - 1], None)); i -= 1
        else:
            cikti.append((None, tahmin[j - 1])); j -= 1
    return cikti[::-1]


def hatalar(referans, tahmin):
    return sum(1 for r, h in hizala(referans, tahmin) if r != h)


# Tahminleri okur: {dosya adı: {koşul: (hata, referans uzunluğu)}} ve ham satırlar
def yukle(model, sub='test'):
    satirlar = list(csv.DictReader(open(SONUC_KLASORU / model / sub / 'predictions.csv', encoding='utf-8-sig')))
    dogruluk = defaultdict(lambda: defaultdict(list))
    for r in satirlar:
        dogruluk[Path(r['path']).name][r['condition']].append((hatalar(r['reference'], r['hypothesis']), len(r['reference'])))
    return {k: {c: (np.mean([e for e, _ in v]), v[0][1]) for c, v in cs.items()} for k, cs in dogruluk.items()}, satirlar


# b - a (puan, CER) farkı için eşleştirilmiş bootstrap
def eslestirilmis(a, b, kosul, rng, anahtar=lambda k: k):
    ka = {anahtar(k): v for k, v in a.items()}; kb = {anahtar(k): v for k, v in b.items()}
    ortak = sorted(set(ka) & set(kb))
    ea = np.array([ka[k][kosul][0] for k in ortak]); eb = np.array([kb[k][kosul][0] for k in ortak])
    na = np.array([ka[k][kosul][1] for k in ortak]); nb = np.array([kb[k][kosul][1] for k in ortak])
    gozlem = 100 * (eb.sum() / nb.sum() - ea.sum() / na.sum())
    idx = rng.integers(0, len(ortak), size=(B, len(ortak)))
    farklar = 100 * (eb[idx].sum(1) / nb[idx].sum(1) - ea[idx].sum(1) / na[idx].sum(1))
    alt, ust = np.percentile(farklar, [2.5, 97.5])
    p = min(1.0, 2 * min(np.mean(farklar <= 0), np.mean(farklar >= 0)))
    return {'n': len(ortak), 'cer_a': 100 * ea.sum() / na.sum(), 'cer_b': 100 * eb.sum() / nb.sum(), 'fark': gozlem, 'ga': [alt, ust], 'p': p}


# b - a farkı için bağımsız (eşleştirilmemiş) bootstrap: iki küme ayrı ayrı yeniden örneklenir
def bagimsiz(a, b, kosul, rng):
    ea = np.array([v[kosul][0] for v in a.values()]); na = np.array([v[kosul][1] for v in a.values()])
    eb = np.array([v[kosul][0] for v in b.values()]); nb = np.array([v[kosul][1] for v in b.values()])
    ia = rng.integers(0, len(ea), size=(B, len(ea))); ib = rng.integers(0, len(eb), size=(B, len(eb)))
    farklar = 100 * (eb[ib].sum(1) / nb[ib].sum(1) - ea[ia].sum(1) / na[ia].sum(1))
    alt, ust = np.percentile(farklar, [2.5, 97.5])
    p = min(1.0, 2 * min(np.mean(farklar <= 0), np.mean(farklar >= 0)))
    return {'n': [len(ea), len(eb)], 'cer_a': 100 * ea.sum() / na.sum(), 'cer_b': 100 * eb.sum() / nb.sum(),
            'fark': 100 * (eb.sum() / nb.sum() - ea.sum() / na.sum()), 'ga': [alt, ust], 'p': p}


def harfler(satirlar):
    istatistik = defaultdict(Counter); guven = Counter(); eklenen = 0
    for r in satirlar:
        for a, h in hizala(r['reference'], r['hypothesis']):
            if a is None:
                eklenen += 1; continue
            istatistik[a]['N'] += 1
            if h is None:
                istatistik[a]['D'] += 1
            elif h != a:
                istatistik[a]['S'] += 1; guven[(a, h)] += 1
    return istatistik, guven, eklenen


# Kelime düzeyinde hizalama
def kelime_hizala(referans, tahmin):
    return [(r, r == h) for r, h in hizala(referans.split(), tahmin.split()) if r is not None]


def ana():
    CIKTI.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(0)
    M = {m: yukle(m)[0] for m in ['D1_temel', 'D3_40mel', 'D5_cnnsiz', 'D9_gurultulu_egitim', 'D8_gelistirilmis']}
    bilesenler = [('CNN katmanı', 'D5_cnnsiz', 'D1_temel', 'temiz'), ('40 Mel (80 yerine)', 'D1_temel', 'D3_40mel', 'temiz'),
             ('40 Mel (80 yerine)', 'D1_temel', 'D3_40mel', '20dB'), ('Gürültüyle eğitim', 'D3_40mel', 'D9_gurultulu_egitim', 'temiz'),
             ('Gürültüyle eğitim', 'D3_40mel', 'D9_gurultulu_egitim', '20dB'), ('Gürültüyle eğitim', 'D3_40mel', 'D9_gurultulu_egitim', '0dB'),
             ('Tam veri + büyük model', 'D9_gurultulu_egitim', 'D8_gelistirilmis', 'temiz'),
             ('Tam veri + büyük model', 'D9_gurultulu_egitim', 'D8_gelistirilmis', '20dB')]
    sonuc_sozlugu = {'bootstrap_cv': [dict(etken=e, a=a, b=b, kosul=c, **eslestirilmis(M[a], M[b], c, rng)) for e, a, b, c in bilesenler]}
    # Kişisel kümeler: D8, aynı cümle numarası üzerinden eşleştirme
    K = {k: yukle('D8_gelistirilmis', f'kisisel_{k}') for k in ['K1_sessiz', 'K2_gurultulu', 'K3_ikinci_konusmaci', 'K4_yapay_ses']}
    numara = lambda ad: ad.rsplit('_', 1)[-1]
    # K1-K2 ve K1-K4 aynı 21 cümle (eşleştirilmiş); K3 farklı cümleler içerdiğinden K1-K3 bağımsız örneklerle
    sonuc_sozlugu['bootstrap_kisisel'] = [dict(a=a, b=b, kosul='temiz', yontem='eşleştirilmiş', **eslestirilmis(K[a][0], K[b][0], 'temiz', rng, anahtar=numara))
                                          for a, b in [('K1_sessiz', 'K2_gurultulu'), ('K1_sessiz', 'K4_yapay_ses')]]
    sonuc_sozlugu['bootstrap_kisisel'].append(dict(a='K1_sessiz', b='K3_ikinci_konusmaci', kosul='temiz', yontem='bağımsız',
                                                   **bagimsiz(K['K1_sessiz'][0], K['K3_ikinci_konusmaci'][0], 'temiz', rng)))
    # Harf analizi: D8, CV test, temiz
    satirlar = [r for r in yukle('D8_gelistirilmis')[1] if r['condition'] == 'temiz']
    istatistik, guven, eklenen = harfler(satirlar)
    oran_hesapla = lambda c: 100 * (istatistik[c]['S'] + istatistik[c]['D']) / istatistik[c]['N']
    gruplar = {}
    for g, karakterler in GRUPLAR.items():
        N = sum(istatistik[c]['N'] for c in karakterler); S = sum(istatistik[c]['S'] for c in karakterler); D = sum(istatistik[c]['D'] for c in karakterler)
        gruplar[g] = {'N': N, 'S': S, 'D': D, 'oran': 100 * (S + D) / N if N else None}
    harf_listesi = sorted(((c, istatistik[c]['N'], oran_hesapla(c), istatistik[c]['D'] / max(1, istatistik[c]['S'] + istatistik[c]['D'])) for c in istatistik if istatistik[c]['N'] >= 50),
                          key=lambda x: -x[2])
    sonuc_sozlugu['harf'] = {'gruplar': gruplar, 'harfler': [{'harf': c, 'N': n, 'oran': o, 'silme_payi': s} for c, n, o, s in harf_listesi],
                             'en_sik_karisanlar': [{'ref': a, 'tahmin': h, 'sayi': n} for (a, h), n in guven.most_common(12)], 'ekleme': eklenen,
                             'toplam_S': sum(s['S'] for s in istatistik.values()), 'toplam_D': sum(s['D'] for s in istatistik.values()), 'N': sum(s['N'] for s in istatistik.values())}
    # Sözlük dışı kelimeler (kişisel kayıtlar, D8, temiz)
    vocab = {l.split('\t')[0] for l in (SONUC_KLASORU / 'sozluk_commonvoice_full.txt').read_text(encoding='utf-8').splitlines()}
    iv, oov = Counter(), Counter()
    for k, (_, k_satirlari) in K.items():
        for r in (r for r in k_satirlari if r['condition'] == 'temiz'):
            for w, ok in kelime_hizala(r['reference'], r['hypothesis']):
                (iv if w in vocab else oov)['N'] += 1; (iv if w in vocab else oov)['dogru'] += ok
    sonuc_sozlugu['sozluk_disi'] = {'sozlukte': dict(iv), 'sozluk_disi': dict(oov)}
    (CIKTI / 'ozet.json').write_text(json.dumps(sonuc_sozlugu, indent=2, ensure_ascii=False, default=float), encoding='utf-8')

    f = lambda x: f'{x:.1f}'.replace('.', ',')
    p_bicim = lambda p: 'p < 0,001' if p < 0.001 else f'p = {p:.3f}'.replace('.', ',')
    md = ['# İstatistiksel anlamlılık ve harf analizi', '', f'Eşleştirilmiş bootstrap, {B} tekrar, cümle düzeyinde. Fark = B − A (CER puanı).', '',
          '## Common Voice testi', '', '| Etken | A → B | Koşul | CER A | CER B | Fark | %95 GA | p |', '|---|---|---|---|---|---|---|---|']
    md += [f"| {r['etken']} | {r['a'].split('_')[0]} → {r['b'].split('_')[0]} | {r['kosul']} | {f(r['cer_a'])} | {f(r['cer_b'])} | "
           f"{f(r['fark'])} | [{f(r['ga'][0])}; {f(r['ga'][1])}] | {p_bicim(r['p'])} |" for r in sonuc_sozlugu['bootstrap_cv']]
    md += ['', '## Kişisel kayıtlar (D8, temiz)', '', 'K2 ve K4 K1 ile aynı 21 cümleyi içerir (eşleştirilmiş); K3 farklı cümleler içerdiğinden bağımsız bootstrap.', '',
           '| A → B | Yöntem | CER A | CER B | Fark | %95 GA | p |', '|---|---|---|---|---|---|---|']
    md += [f"| {r['a']} → {r['b']} | {r['yontem']} | {f(r['cer_a'])} | {f(r['cer_b'])} | {f(r['fark'])} | [{f(r['ga'][0])}; {f(r['ga'][1])}] | {p_bicim(r['p'])} |"
           for r in sonuc_sozlugu['bootstrap_kisisel']]
    h = sonuc_sozlugu['harf']
    md += ['', f"## Harf analizi (D8, CV testi, temiz; {h['N']} referans karakter)", '',
           f"Toplam: {h['toplam_S']} değiştirme, {h['toplam_D']} silme, {h['ekleme']} ekleme.", '',
           '| Grup | N | Hata oranı (S+D)/N | Silme payı |', '|---|---|---|---|']
    md += [f"| {g} | {v['N']} | %{f(v['oran'])} | %{f(100 * v['D'] / max(1, v['S'] + v['D']))} |" for g, v in h['gruplar'].items()]
    md += ['', '**En zor harfler:** ' + ', '.join(f"{x['harf']} %{f(x['oran'])}" for x in h['harfler'][:6]),
           '', '**En kolay harfler:** ' + ', '.join(f"{x['harf']} %{f(x['oran'])}" for x in h['harfler'][-5:]),
           '', '**En sık karışanlar (söylenen→yazılan):** ' + ', '.join(f"{x['ref']}→{x['tahmin']} ({x['sayi']})" for x in h['en_sik_karisanlar'])]
    sd = sonuc_sozlugu['sozluk_disi']
    md += ['', '## Sözlük dışı kelimeler (D8, K1–K4, temiz)', '',
           f"Eğitim metinlerinde geçen kelimeler: {sd['sozlukte']['dogru']}/{sd['sozlukte']['N']} tam doğru (%{f(100 * sd['sozlukte']['dogru'] / sd['sozlukte']['N'])}). "
           f"Hiç geçmeyenler: {sd['sozluk_disi']['dogru']}/{sd['sozluk_disi']['N']} tam doğru (%{f(100 * sd['sozluk_disi']['dogru'] / sd['sozluk_disi']['N'])})."]
    (CIKTI / 'ozet.md').write_text('\n'.join(md) + '\n', encoding='utf-8')
    print('\n'.join(md))
    try:
        import matplotlib
        matplotlib.use('Agg')
        matplotlib.rcParams['font.family'] = ['Times New Roman', 'DejaVu Serif', 'DejaVu Sans']   # rapor gövdesiyle aynı yazı tipi
        import matplotlib.pyplot as plt
    except ImportError:
        return
    fig, ax = plt.subplots(1, 2, figsize=(11, 3.6), layout='constrained', gridspec_kw={'width_ratios': [1, 1.5]})
    g = h['gruplar']; adlar = list(g)
    S_ = [100 * g[k]['S'] / g[k]['N'] for k in adlar]; D_ = [100 * g[k]['D'] / g[k]['N'] for k in adlar]
    ax[0].bar(adlar, S_, label='değiştirme', color='#5b8bd0'); ax[0].bar(adlar, D_, bottom=S_, label='silme', color='#e08b2c')
    ax[0].set(ylabel='Hata oranı (%)', title='(a) Harf grubuna göre hata (D6, CV testi)'); ax[0].legend(fontsize=8); ax[0].grid(axis='y', alpha=.3)
    ax[0].tick_params(axis='x', labelsize=9)
    hs = h['harfler']
    ax[1].bar(['␣' if x['harf'] == ' ' else x['harf'] for x in hs], [x['oran'] for x in hs], color=['#c0392b' if x['harf'] in 'pğhfv' else '#7f8c8d' for x in hs])
    ax[1].set(ylabel='Hata oranı (%)', title='(b) Harf başına hata, büyükten küçüğe (N ≥ 50)'); ax[1].grid(axis='y', alpha=.3)
    fig.savefig(CIKTI / 'harf_hatalari.png', dpi=200); plt.close(fig)


if __name__ == '__main__':
    ana()
