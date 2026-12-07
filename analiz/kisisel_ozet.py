# Kişisel kayıt sonuçlarının özeti
import csv
import json
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK))
from logmel_ctc.metin import normallestir
from logmel_ctc.metrikler import duzenleme_uzakligi, olcumler

SONUC_KLASORU = KOK / 'results/deneyler'
CIKTI = KOK / 'results/kisisel'
MODELLER = ['D1_temel', 'D3_40mel', 'D4_20ms', 'D5_cnnsiz', 'D9_gurultulu_egitim', 'D8_gelistirilmis']
ADLAR = {'D1_temel': 'D1 (80 Mel)', 'D3_40mel': 'D3 (40 Mel)', 'D4_20ms': 'D4 (20 ms)', 'D5_cnnsiz': 'D5 (CNN\'siz)',
         'D9_gurultulu_egitim': 'D9 (D3 + gürültüyle eğitim)', 'D8_gelistirilmis': 'D8 (nihai)'}
KUMELER = {'K1_sessiz': 'K1 sessiz oda', 'K2_gurultulu': 'K2 gürültülü ortam', 'K3_ikinci_konusmaci': 'K3 ikinci konuşmacı', 'K4_yapay_ses': 'K4 yapay ses (ElevenLabs)',
           'K1_lp7500': 'K1, 7,5 kHz üstü kesilmiş'}
PANGRAM = '_21.wav'


def yukle(model, k_kumesi):
    d = SONUC_KLASORU / model / f'kisisel_{k_kumesi}'
    if not (d / 'metrics.json').exists():
        return None, None
    m = json.loads((d / 'metrics.json').read_text(encoding='utf-8'))
    satirlar = list(csv.DictReader(open(d / 'predictions.csv', encoding='utf-8-sig')))
    return {s['condition']: s for s in m['summary']}, satirlar


# Sözlük düzeltmesi
def sozluk_etkisi(satirlar):
    duzeltilmis = bozulan = 0
    for r in satirlar:
        referans, tahmin, szl = r['reference'].split(), r['hypothesis'].split(), r.get('hypothesis_lex', '').split()
        if len(tahmin) != len(szl):
            continue
        for k, (h, l) in enumerate(zip(tahmin, szl)):
            if h == l or k >= len(referans):
                continue
            duzeltilmis += duzenleme_uzakligi(l, referans[k]) < duzenleme_uzakligi(h, referans[k]); bozulan += duzenleme_uzakligi(l, referans[k]) > duzenleme_uzakligi(h, referans[k])
    return duzeltilmis, bozulan


def ana():
    CIKTI.mkdir(parents=True, exist_ok=True)
    yuzde = lambda v: '–' if v is None else f'{100 * v:.1f}'
    tablo, veriler = [], {}
    kumeler = [k for k in KUMELER if any((SONUC_KLASORU / m / f'kisisel_{k}' / 'metrics.json').exists() for m in MODELLER)]
    md = ['# Kişisel kayıtlarda sonuçlar', '', 'CER / WER (%), düşük olan iyi. Gürültülü koşullar: kayda yapay beyaz gürültü (tohum 42).', '']
    for k in kumeler:
        kosullar = ['temiz'] if k == 'K1_lp7500' else ['temiz', '20dB', '10dB', '0dB']
        md += [f'## {KUMELER[k]}', '', '| Model | ' + ' | '.join(f'{c} CER' for c in kosullar) + ' | temiz WER | temiz CER (sözlükle) |',
               '|---|' + '---|' * (len(kosullar) + 2)]
        for m in MODELLER:
            s, satirlar = yukle(m, k)
            if s is None:
                continue
            veriler.setdefault(k, {})[m] = {c: {'cer': s[c]['cer'], 'wer': s[c]['wer'], 'cer_lex': s[c].get('cer_lex')} for c in kosullar if c in s}
            md.append(f'| {ADLAR[m]} | ' + ' | '.join(yuzde(s[c]['cer']) if c in s else '–' for c in kosullar) +
                      f" | {yuzde(s['temiz']['wer'])} | {yuzde(s['temiz'].get('cer_lex'))} |")
        md.append('')
    # Sınırlı cümle modu: model çıktısı 21 cümleden en yakınına eşlenince doğru cümle bulunuyor mu?
    from logmel_ctc.demo import en_yakin_cumle, cumleleri_oku
    plan = cumleleri_oku(KOK / 'KAYIT_PLANI.md')
    k3_listesi = cumleleri_oku(KOK / 'data/kisisel/K3_cumleler.md')   # K3: 21 + 15 yeni cümle
    md += ['## Sınırlı cümle modu (transcribe --cumleler)', '',
           'Model çıktısı aday listesindeki en yakın cümleye (CER) eşlenir: K3 için 36, diğer kümeler için 21 cümle. Tablo: doğru cümle bulunan kayıt sayısı. "Emin değilim" yanıtları yanlış sayılır.', '']
    for k in [x for x in kumeler if x != 'K1_lp7500']:
        cumle_listesi = k3_listesi if k == 'K3_ikinci_konusmaci' else plan
        md += [f'**{KUMELER[k]}**', '', '| Model | temiz | 20 dB | 10 dB | 0 dB |', '|---|---|---|---|---|']
        for m in MODELLER:
            s_, satirlar = yukle(m, k)
            if satirlar is None:
                continue
            hucreler = []
            for c in ['temiz', '20dB', '10dB', '0dB']:
                R = [r for r in satirlar if r['condition'] == c and r['seed'] in ('', '42')]   # tüm kümelerde aynı gürültü tohumu
                ok = 0
                for r in R:
                    _, cumle, _, _, emin = en_yakin_cumle(r['hypothesis'], cumle_listesi)
                    ok += bool(emin and normallestir(cumle) == r['reference'])
                hucreler.append(f'{ok}/{len(R)}' if R else '–')
                veriler.setdefault('sinirli_cumle', {}).setdefault(k, {}).setdefault(m, {})[c] = [ok, len(R)]
            md.append(f'| {ADLAR[m]} | ' + ' | '.join(hucreler) + ' |')
        md.append('')
    # Dört kümede ortak 5 cümle (16–20): metin farkı olmadan karşılaştırma
    ortak = ('_16.wav', '_17.wav', '_18.wav', '_19.wav', '_20.wav')
    md += ['## Ortak 5 cümle (16–20), D8, temiz', '', 'K3 farklı cümleler de içerdiği için kümeler bu 5 ortak cümlede ayrıca karşılaştırılır.', '',
           '| Küme | CER | WER |', '|---|---|---|']
    for k in [x for x in kumeler if x != 'K1_lp7500']:
        _, satirlar = yukle('D8_gelistirilmis', k)
        R = [r for r in (satirlar or []) if r['condition'] == 'temiz' and r['path'].endswith(ortak)]
        if R:
            o = olcumler([r['reference'] for r in R], [r['hypothesis'] for r in R])
            md.append(f"| {KUMELER[k]} | {yuzde(o['cer'])} | {yuzde(o['wer'])} |")
            veriler.setdefault('ortak_5', {})[k] = o
    md.append('')
    # D8 pangram dahil / hariç
    s, satirlar = yukle('D8_gelistirilmis', 'K1_sessiz')
    if satirlar:
        md += ['## D8 ve pangram', '', '21. cümle ("Pijamalı hasta yağız şoföre çabucak güvendi") tam Common Voice eğitim verisinde birebir geçiyor. '
               'D8 bu veriyle eğitildiği için sonuç pangram dahil ve hariç verilir.', '', '| Koşul | CER (dahil) | CER (hariç) | WER (dahil) | WER (hariç) |', '|---|---|---|---|---|']
        for c in ['temiz', '20dB', '10dB', '0dB']:
            R = [r for r in satirlar if r['condition'] == c]
            if not R:
                continue
            a = olcumler([r['reference'] for r in R], [r['hypothesis'] for r in R])
            b = olcumler([r['reference'] for r in R if not r['path'].endswith(PANGRAM)], [r['hypothesis'] for r in R if not r['path'].endswith(PANGRAM)])
            md.append(f"| {c} | {yuzde(a['cer'])} | {yuzde(b['cer'])} | {yuzde(a['wer'])} | {yuzde(b['wer'])} |")
            veriler.setdefault('d8_pangram', {})[c] = {'dahil': a, 'haric': b}
        md.append('')
    # Cümle cümle: en iyi model, her küme
    for k in [x for x in kumeler if x != 'K1_lp7500']:
        s, satirlar = yukle('D8_gelistirilmis', k)
        if not satirlar:
            continue
        R = [r for r in satirlar if r['condition'] == 'temiz']
        f, b = sozluk_etkisi(R)
        md += [f'## D8 — {KUMELER[k]}, cümle cümle (temiz)', '', f'Sözlük düzeltmesi: {f} kelimeyi iyileştirdi, {b} kelimeyi bozdu.', '',
               '| # | CER | Söylenen | Model çıktısı | Sözlükle |', '|---|---|---|---|---|']
        for r in sorted(R, key=lambda r: r['path']):
            n = r['path'].rsplit('_', 1)[-1].split('.')[0]
            md.append(f"| {n} | {100 * float(r['cer']):.0f} | {r['reference']} | {r['hypothesis']} | {r.get('hypothesis_lex', '')} |")
        veriler.setdefault('sozluk_etkisi', {})[k] = {'iyilestirdi': f, 'bozdu': b}
        md.append('')
    (CIKTI / 'ozet.md').write_text('\n'.join(md) + '\n', encoding='utf-8')
    (CIKTI / 'ozet.json').write_text(json.dumps(veriler, indent=2, ensure_ascii=False), encoding='utf-8')
    print('\n'.join(md[:40]))
    try:
        import matplotlib
        matplotlib.use('Agg')
        import matplotlib.pyplot as plt
        import numpy as np
    except ImportError:
        return
    ana_kumeler = [k for k in kumeler if k != 'K1_lp7500']
    fig, eksenler = plt.subplots(1, len(ana_kumeler), figsize=(5.5 * len(ana_kumeler), 4.2), layout='constrained', squeeze=False)
    for ax, k in zip(eksenler[0], ana_kumeler):
        for m in MODELLER:
            if m in veriler.get(k, {}):
                v = veriler[k][m]; cs = [c for c in ['temiz', '20dB', '10dB', '0dB'] if c in v]
                ax.plot(cs, [100 * v[c]['cer'] for c in cs], 'o-', label=ADLAR[m], lw=2.2 if m == 'D8_gelistirilmis' else 1.2)
        ax.set(title=KUMELER[k], ylabel='CER (%)', ylim=(0, 105)); ax.grid(alpha=.3)
    eksenler[0][0].legend(fontsize=8)
    fig.suptitle('Kişisel kayıtlar: modellere ve gürültü düzeyine göre CER')
    fig.savefig(CIKTI / 'kisisel_cer.png', dpi=150); plt.close(fig)


if __name__ == '__main__':
    ana()
