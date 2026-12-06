# Eğitim döngüsü
import hashlib
import json
import random
import time
from pathlib import Path

import numpy as np

from .ctc import ctc_sigar_mi
from .degerlendirme import tahmin_et
from .gurultu import gurultu_ekle
from .logmel import logmel
from .metin import VOCAB, normallestir
from .metrikler import olcumler
from .model import _TUTULANLAR, parametre_say, model_olustur
from .ses import SR, ses_oku
from .veri import batch_olustur, oznitelik_istatistikleri, manifest


def dogrulama_kaybi(model, ogeler, ortalama, std, cihaz, olcut, batch_size=16):
    import torch
    model.eval(); toplam = 0.0; n = 0
    with torch.no_grad():
        for s in range(0, len(ogeler), batch_size):
            x, boylar, y, y_uzunluklar = batch_olustur(ogeler[s:s + batch_size], ortalama, std, cihaz, carpan=model.carpan)
            toplam += float(olcut(model(x, boylar), y, model.cikis_uzunluklari(boylar), y_uzunluklar)) * len(boylar); n += len(boylar)
    return toplam / n


def egitim_egrisi_ciz(gecmis, yol, baslik=''):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    e = [h['epoch'] for h in gecmis]
    fig, ax = plt.subplots(1, 2, figsize=(11, 4), layout='constrained')
    ax[0].plot(e, [h['loss'] for h in gecmis], marker='o', label='eğitim')
    ax[0].plot(e, [h['val_loss'] for h in gecmis], marker='o', label='doğrulama')
    ax[0].set(xlabel='Dönem', ylabel='CTC kaybı', title='Kayıp eğrisi'); ax[0].legend(); ax[0].grid(alpha=.3)
    ax[1].plot(e, [100 * h['wer'] for h in gecmis], marker='o', label='WER')
    ax[1].plot(e, [100 * h['cer'] for h in gecmis], marker='o', label='CER')
    ax[1].set(xlabel='Dönem', ylabel='Hata oranı (%)', title='Doğrulama hata oranları'); ax[1].legend(); ax[1].grid(alpha=.3)
    if baslik:
        fig.suptitle(baslik)
    fig.savefig(yol, dpi=150); plt.close(fig)


def egit(args):
    import torch
    random.seed(args.seed); np.random.seed(args.seed); torch.manual_seed(args.seed)
    torch.set_num_threads(min(4, torch.get_num_threads()))
    satirlar = manifest(args.manifest, args.allow_unknown_speakers)
    alt_kumeler = {s: [r for r in satirlar if r['split'] == s] for s in ['train', 'val']}
    if not all(alt_kumeler.values()):
        raise ValueError('train ve val kayıtları gerekli')
    t0 = time.time()
    # Büyük veride (D8) öznitelikler float16 saklanır, bellek yarıya iner; hesaplar float32 yapılır.
    sakla = np.float16 if args.big else np.float32
    veriler = {}; dosyalar = {}
    for s, rr in alt_kumeler.items():
        veriler[s] = []; dosyalar[s] = []
        for i, r in enumerate(rr, 1):
            veriler[s].append((logmel(ses_oku(r['file']), args.mels, args.hop).astype(sakla), r['text'])); dosyalar[s].append(r['file'])
            if i % 5000 == 0:
                print(f'{s}: {i}/{len(rr)} öznitelik hazır', flush=True)
    oznitelik_suresi = time.time() - t0
    ortalama, std = oznitelik_istatistikleri((x for x, _ in veriler['train']), args.mels)
    cihaz = 'cuda' if torch.cuda.is_available() else 'cpu'
    model = model_olustur(args.mels, not args.no_cnn, args.big).to(cihaz)
    opt = torch.optim.Adam(model.parameters(), lr=args.lr)
    scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(opt, mode='min', factor=0.5, patience=2) if args.sched else None
    atilan = 0
    for s in veriler:
        tut = [ctc_sigar_mi(len(x), t, model.carpan) for x, t in veriler[s]]
        atilan += len(tut) - sum(tut)
        veriler[s] = [d for d, k in zip(veriler[s], tut) if k]; dosyalar[s] = [f for f, k in zip(dosyalar[s], tut) if k]
    if atilan:
        print(f'Uyarı: CTC uzunluk koşulunu sağlamayan {atilan} kayıt çıkarıldı', flush=True)
    olcut = torch.nn.CTCLoss(blank=0, zero_infinity=False)
    _TUTULANLAR.extend([model, opt, scheduler, olcut])
    rng = np.random.default_rng(args.seed) if args.specaug else None
    gurultu_artirma = getattr(args, 'noise_aug', False)
    g_rng = np.random.default_rng(args.seed + 1)
    gurultu_alt, gurultu_ust = getattr(args, 'noise_snr', (0.0, 30.0))
    gurultu_olasiligi = getattr(args, 'noise_prob', 0.5)

    def gurultu_ile(ogeler, yollar):
        cikti = []
        for (x, t), f in zip(ogeler, yollar):
            if g_rng.random() < gurultu_olasiligi:
                snr = g_rng.uniform(gurultu_alt, gurultu_ust)
                y = gurultu_ekle(ses_oku(f), snr, int(g_rng.integers(2 ** 31)))
                x = logmel(y, args.mels, args.hop)
            cikti.append((x, t))
        return cikti
    cikti = Path(args.out); cikti.mkdir(parents=True, exist_ok=True)
    gecmis = []; en_iyi = (float('inf'), float('inf')); iyilesmeyen = 0; t_egitim = time.time()
    print(f'Cihaz: {cihaz} | parametre: {parametre_say(model):,} | eğitim: {len(veriler["train"])} | doğrulama: {len(veriler["val"])}', flush=True)
    for epoch in range(1, args.epochs + 1):
        t_donem = time.time(); model.train(); kayiplar = []
        if gurultu_artirma:
            siralama = list(range(len(veriler['train']))); random.shuffle(siralama)
            veriler['train'] = [veriler['train'][i] for i in siralama]; dosyalar['train'] = [dosyalar['train'][i] for i in siralama]
        else:
            random.shuffle(veriler['train'])
        for baslangic in range(0, len(veriler['train']), args.batch):
            ogeler = veriler['train'][baslangic:baslangic + args.batch]
            if gurultu_artirma:
                ogeler = gurultu_ile(ogeler, dosyalar['train'][baslangic:baslangic + args.batch])
            x, boylar, y, y_uzunluklar = batch_olustur(ogeler, ortalama, std, cihaz, rng, model.carpan)
            opt.zero_grad(); kayip = olcut(model(x, boylar), y, model.cikis_uzunluklari(boylar), y_uzunluklar)
            if not torch.isfinite(kayip):
                raise ValueError('CTC kaybı sonlu değil')
            kayip.backward(); torch.nn.utils.clip_grad_norm_(model.parameters(), 5); opt.step(); kayiplar.append(float(kayip.detach()))
        tahmin = tahmin_et(model, veriler['val'], ortalama, std, cihaz)
        puan = olcumler([t for _, t in veriler['val']], tahmin)
        dkayip = dogrulama_kaybi(model, veriler['val'], ortalama, std, cihaz, olcut)
        if scheduler:
            scheduler.step(puan['cer'])
        satir = {'epoch': epoch, 'loss': float(np.mean(kayiplar)), 'val_loss': dkayip, **puan, 'lr': opt.param_groups[0]['lr'],
                 'seconds': round(time.time() - t_donem, 1), 'example_ref': normallestir(veriler['val'][0][1]), 'example_hyp': tahmin[0]}
        gecmis.append(satir); print({k: (round(v, 4) if isinstance(v, float) else v) for k, v in satir.items()}, flush=True)
        anahtar = (round(puan['cer'], 6), dkayip)
        if anahtar < en_iyi:
            en_iyi = anahtar; iyilesmeyen = 0
            torch.save({'state': model.state_dict(), 'mean': ortalama.tolist(), 'std': std.tolist(), 'mels': args.mels, 'hop': args.hop,
                        'cnn': not args.no_cnn, 'big': args.big, 'vocab': VOCAB, 'seed': args.seed, 'epoch': epoch}, cikti / 'best.pt')
        else:
            iyilesmeyen += 1
        (cikti / 'history.json').write_text(json.dumps(gecmis, indent=2, ensure_ascii=False), encoding='utf-8')
        if epoch >= args.min_epochs and iyilesmeyen >= args.patience:
            print('Erken durdurma', flush=True); break
    mimari_adi = 'Büyük CNN-BiLSTM' if args.big else ('CNN-BiLSTM' if not args.no_cnn else 'BiLSTM')
    egitim_egrisi_ciz(gecmis, cikti / 'egitim_egrisi.png', f'{cikti.name}: {args.mels} Mel, {args.hop / 16:.0f} ms adım, {mimari_adi}-CTC')
    en_iyi_satir = min(gecmis, key=lambda h: (round(h['cer'], 6), h['val_loss']))
    calisma_bilgisi = {'torch': str(torch.__version__), 'numpy': np.__version__, 'device': cihaz,
                       'gpu': torch.cuda.get_device_name(0) if cihaz == 'cuda' else None,
                       'train': len(veriler['train']), 'val': len(veriler['val']),
                       'train_minutes': round(sum(len(x) for x, _ in veriler['train']) * args.hop / SR / 60, 2),
                       'parameters': parametre_say(model), 'mels': args.mels, 'hop': args.hop, 'cnn': not args.no_cnn, 'big': args.big,
                       'sched': args.sched, 'dropped': atilan, 'specaug': args.specaug,
                       'noise_aug': gurultu_artirma, 'noise_prob': gurultu_olasiligi if gurultu_artirma else None,
                       'noise_snr': [gurultu_alt, gurultu_ust] if gurultu_artirma else None,
                       'lr': args.lr, 'batch': args.batch, 'seed': args.seed, 'epochs_run': len(gecmis), 'best_epoch': en_iyi_satir['epoch'],
                       'best_val_wer': en_iyi_satir['wer'], 'best_val_cer': en_iyi_satir['cer'],
                       'feature_seconds': round(oznitelik_suresi, 1), 'train_seconds': round(time.time() - t_egitim, 1),
                       'allow_unknown_speakers': args.allow_unknown_speakers,
                       'manifest_sha256': hashlib.sha256(Path(args.manifest).read_bytes()).hexdigest()}
    (cikti / 'run.json').write_text(json.dumps(calisma_bilgisi, indent=2), encoding='utf-8'); print(calisma_bilgisi)
