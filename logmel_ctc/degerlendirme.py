# Tahmin ve değerlendirme
import csv
import json
import time
from pathlib import Path

import numpy as np

from .ctc import coz
from .gurultu import gurultu_ekle
from .logmel import logmel
from .metin import normallestir
from .metrikler import olcumler
from .ses import SR, ses_oku
from .sozluk import Sozluk
from .veri import yalniz_oznitelik, manifest


# Log-Mel listesinden açgözlü CTC çözmesiyle metin tahminleri
def tahmin_et(model, ogeler, ortalama, std, cihaz, batch_size=16):
    import torch
    model.eval(); sonuc = []
    oznitelikler = [it[0] if isinstance(it, tuple) else it for it in ogeler]
    with torch.no_grad():
        for s in range(0, len(oznitelikler), batch_size):
            x, uzunluklar = yalniz_oznitelik(oznitelikler[s:s + batch_size], ortalama, std, cihaz)
            en_iyi = model(x, uzunluklar).argmax(-1).cpu()          # [T, B]
            for b, uzunluk in enumerate(model.cikis_uzunluklari(uzunluklar).tolist()):
                sonuc.append(coz(en_iyi[:uzunluk, b].tolist()))
    return sonuc


def degerlendir(args):
    import torch
    from .model import model_yukle
    torch.set_num_threads(min(4, torch.get_num_threads()))
    model, ck = model_yukle(args.model)
    szl = Sozluk.yukle(args.lexicon) if args.lexicon else None
    cihaz = 'cuda' if torch.cuda.is_available() else 'cpu'; model.to(cihaz)
    ortalama, std = np.array(ck['mean'], dtype=np.float32), np.array(ck['std'], dtype=np.float32)
    satirlar = [r for r in manifest(args.manifest, args.allow_unknown_speakers) if r['split'] == args.split]
    if not satirlar:
        raise ValueError('Seçilen test bölmesi boş')
    ses_verisi = [ses_oku(r['file']) for r in satirlar]; referanslar = [r['text'] for r in satirlar]
    sonuclar = []; tohum_basina = []
    kosul_listesi = [(None, None)] + [(snr, seed) for snr in args.snr for seed in args.seeds]
    for snr, seed in kosul_listesi:
        t0 = time.time()
        ogeler = []
        for i, y in enumerate(ses_verisi):
            if snr is not None:
                y = gurultu_ekle(y, snr, seed * 100000 + i)
            ogeler.append(logmel(y, ck['mels'], ck['hop']))
        tahminler = tahmin_et(model, ogeler, ortalama, std, cihaz)
        gecen = time.time() - t0
        kosul_adi = 'temiz' if snr is None else f'{snr}dB'
        girdi = {'condition': kosul_adi, 'seed': seed, **olcumler(referanslar, tahminler), 'rtf': gecen / (sum(len(y) for y in ses_verisi) / SR)}
        duzeltilmis = [szl(h) for h in tahminler] if szl else None
        if szl:
            m2 = olcumler(referanslar, duzeltilmis); girdi['wer_lex'] = m2['wer']; girdi['cer_lex'] = m2['cer']
        tohum_basina.append(girdi)
        for k, (r, tahmin) in enumerate(zip(satirlar, tahminler)):
            satir = {'path': r['path'], 'reference': normallestir(r['text']), 'hypothesis': tahmin, 'condition': kosul_adi, 'seed': seed,
                     **olcumler([r['text']], [tahmin])}
            if szl:
                m3 = olcumler([r['text']], [duzeltilmis[k]]); satir.update({'hypothesis_lex': duzeltilmis[k], 'wer_lex': m3['wer'], 'cer_lex': m3['cer']})
            sonuclar.append(satir)
    ozet_tablosu = []
    for kosul_adi in dict.fromkeys(p['condition'] for p in tohum_basina):
        ps = [p for p in tohum_basina if p['condition'] == kosul_adi]
        ozet_tablosu.append({'condition': kosul_adi, 'n_seeds': len(ps) if ps[0]['seed'] is not None else 0,
                             'wer': float(np.mean([p['wer'] for p in ps])), 'wer_std': float(np.std([p['wer'] for p in ps])),
                             'cer': float(np.mean([p['cer'] for p in ps])), 'cer_std': float(np.std([p['cer'] for p in ps])),
                             'rtf': float(np.mean([p['rtf'] for p in ps])),
                             **({'wer_lex': float(np.mean([p['wer_lex'] for p in ps])),
                            'cer_lex': float(np.mean([p['cer_lex'] for p in ps]))} if szl else {})})
    cikti = Path(args.out); cikti.mkdir(parents=True, exist_ok=True)
    with (cikti / 'predictions.csv').open('w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(sonuclar[0])); w.writeheader(); w.writerows(sonuclar)
    (cikti / 'metrics.json').write_text(json.dumps({'manifest': str(args.manifest), 'split': args.split, 'n': len(satirlar),
                                                    'audio_minutes': sum(len(y) for y in ses_verisi) / SR / 60,
                                                    'summary': ozet_tablosu, 'per_seed': tohum_basina}, indent=2), encoding='utf-8')
    for s in ozet_tablosu:
        ek = f"   | sözlükle: WER %{100 * s['wer_lex']:.1f}  CER %{100 * s['cer_lex']:.1f}" if szl else ''
        print(f"{s['condition']:>6}: WER %{100 * s['wer']:.1f} (±{100 * s['wer_std']:.1f})  CER %{100 * s['cer']:.1f} (±{100 * s['cer_std']:.1f}){ek}")
