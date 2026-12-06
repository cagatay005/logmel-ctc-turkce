"""D1–D9 deneylerini sırayla çalıştırır ve özet tablo/grafik üretir.

Örnek (önerilen):
    python run_experiments.py --data data/commonvoice_5k/manifest.csv

D8 (geliştirilmiş model) yalnızca data/commonvoice_full/manifest.csv varsa çalışır
(önce: python prepare_full_data.py). Sadece D8 için:  --only D8_gelistirilmis
Her değerlendirme, eğitim metinlerinden üretilen sözlükle düzeltilmiş sonuçları da verir.

Daha önce eğitilmiş bir deneyin best.pt dosyası varsa eğitim atlanır (yarıda kesilirse kaldığı yerden sürer).
Sadece özet üretmek için:  python run_experiments.py --data ... --only-summary
"""
import argparse, csv, glob, json, subprocess, sys, time
from pathlib import Path

KOK = Path(__file__).resolve().parent
DENEYLER = [  # ad, açıklama, ek eğitim argümanları, veri ('base' = --data, 'full' = --full)
    ('D1_temel',   'CNN-BiLSTM-CTC, 80 Mel, 10 ms', [], 'base'),
    ('D3_40mel',   'CNN-BiLSTM-CTC, 40 Mel, 10 ms', ['--mels', '40'], 'base'),
    ('D4_20ms',    'CNN-BiLSTM-CTC, 80 Mel, 20 ms', ['--hop', '320'], 'base'),
    ('D5_cnnsiz',  'BiLSTM-CTC, 80 Mel, 10 ms',     ['--no-cnn'], 'base'),
    ('D9_gurultulu_egitim', 'D3 + gürültüyle eğitim (SNR 0–30 dB)', ['--mels', '40', '--noise-aug'], 'base'),
    ('D8_gelistirilmis', 'Büyük CNN-BiLSTM-CTC, 40 Mel, tam veri, gürültüyle eğitim, LR azaltma',
     ['--big', '--mels', '40', '--noise-aug', '--sched', '--batch', '16', '--patience', '6'], 'full'),
]


def calistir(*args):
    args = [str(x) for x in args]
    print('\n>>>', ' '.join(args), flush=True)
    baslangic = time.time() - 1
    r = subprocess.run([sys.executable, *args], cwd=KOK)
    if r.returncode != 0:
        # Windows + CUDA'da süreç kapanırken çökebiliyor; sonuç dosyası BU komut sırasında yazıldıysa çıktı geçerlidir.
        cikti = Path(args[args.index('--out') + 1]) if '--out' in args else None
        if cikti is not None and not cikti.is_absolute():
            cikti = KOK / cikti
        taze = lambda p: p.exists() and p.stat().st_mtime >= baslangic
        ok = cikti is not None and ((cikti.is_file() and taze(cikti)) or any(taze(cikti / f) for f in ('run.json', 'metrics.json')))
        if not ok:
            raise SystemExit(f'Komut başarısız oldu (kod {r.returncode}). Ekranın tamamını gönder.')
        print(f'(uyarı: süreç kapanırken {r.returncode} koduyla çıktı ama sonuç dosyaları yazılmış; devam ediliyor)', flush=True)


# Kişisel değerlendirme manifestleri
def kisisel_manifestler(desen):
    cikti = []
    for p in sorted(glob.glob(str(KOK / desen))):
        with open(p, encoding='utf-8-sig') as f:
            ust_bilgi = set(f.readline().strip().split(','))
        if {'path', 'text', 'speaker', 'split'} <= ust_bilgi and Path(p).name != 'kisisel_manifest_sablonu.csv':
            cikti.append(Path(p))
    return cikti


def ana():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--data', required=True, help='train/val/test içeren manifest')
    ap.add_argument('--full', default='data/commonvoice_full/manifest.csv', help='D8 için tam veri manifesti')
    ap.add_argument('--no-lexicon', action='store_true', help='sözlük düzeltmesini kullanma')
    ap.add_argument('--personal', default='data/kisisel/*.csv', help='kişisel kayıt manifestleri (glob)')
    ap.add_argument('--out', default='results/deneyler')
    ap.add_argument('--epochs', default='40')
    ap.add_argument('--only', nargs='*', help='yalnız bu deneyler, ör. D1_temel D5_cnnsiz')
    ap.add_argument('--only-summary', action='store_true')
    a = ap.parse_args()
    cikti = KOK / a.out
    kisisel = kisisel_manifestler(a.personal) or [KOK / 'data/ilk_kayitlar/manifest.csv']
    deney_listesi = [e for e in DENEYLER if not a.only or e[0] in a.only]
    if not a.only_summary:
        cikti.mkdir(parents=True, exist_ok=True)
        for ad, tanim, ek, hangisi in deney_listesi:
            veriler = a.data if hangisi == 'base' else a.full
            if not (KOK / veriler).exists():
                print(f'\n{ad} atlandı: {veriler} yok (önce python prepare_full_data.py)'); continue
            szl = []
            if not a.no_lexicon:
                sozluk_yolu = cikti / f'sozluk_{Path(veriler).parent.name}.txt'
                if not sozluk_yolu.exists():
                    calistir('project.py', 'lexicon', veriler, '--out', sozluk_yolu)
                szl = ['--lexicon', sozluk_yolu]
            d = cikti / ad
            if not (d / 'run.json').exists():
                calistir('project.py', 'train', veriler, '--allow-unknown-speakers', '--specaug', '--epochs', a.epochs, '--out', d, *ek)
            calistir('project.py', 'evaluate', veriler, d / 'best.pt', '--allow-unknown-speakers', '--split', 'test', '--out', d / 'test', *szl)
            for m in kisisel:
                calistir('project.py', 'evaluate', m, d / 'best.pt', '--split', 'personal', '--out', d / f'kisisel_{m.stem}', *szl)
    ozetle(cikti, kisisel)


def ozetle(cikti, kisisel):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    satirlar = []
    for ad, tanim, _, _ in DENEYLER:
        d = cikti / ad
        if not (d / 'run.json').exists():
            continue
        calisma_bilgisi = json.loads((d / 'run.json').read_text(encoding='utf-8'))
        satir = {'deney': ad, 'aciklama': tanim, 'parametre': calisma_bilgisi['parameters'], 'donem': calisma_bilgisi['epochs_run'],
                 'en_iyi_donem': calisma_bilgisi['best_epoch'], 'egitim_dk': round(calisma_bilgisi['train_seconds'] / 60, 1),
                 'val_CER': calisma_bilgisi['best_val_cer']}
        f = d / 'test/metrics.json'
        if f.exists():
            for s in json.loads(f.read_text(encoding='utf-8'))['summary']:
                satir[f"test_{s['condition']}_WER"] = s['wer']; satir[f"test_{s['condition']}_CER"] = s['cer']
                if s['condition'] == 'temiz':
                    satir['test_RTF'] = s['rtf']
                    if 'wer_lex' in s: satir['test_temiz_WER_sozluk'] = s['wer_lex']; satir['test_temiz_CER_sozluk'] = s['cer_lex']
        for m in kisisel:
            f = d / f'kisisel_{m.stem}/metrics.json'
            if f.exists():
                for s in json.loads(f.read_text(encoding='utf-8'))['summary']:
                    if s['condition'] == 'temiz':
                        satir[f'{m.stem}_WER'] = s['wer']; satir[f'{m.stem}_CER'] = s['cer']
                        if 'wer_lex' in s: satir[f'{m.stem}_WER_sozluk'] = s['wer_lex']
        satirlar.append(satir)
    if not satirlar:
        print('Özetlenecek deney yok'); return
    anahtarlar = list(dict.fromkeys(k for r in satirlar for k in r))
    with (cikti / 'ozet.csv').open('w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=anahtarlar); w.writeheader(); w.writerows(satirlar)
    yuzde = lambda v: f'{100 * v:.1f}' if isinstance(v, float) else str(v)
    metin_satirlari = ['| ' + ' | '.join(anahtarlar) + ' |', '|' + '---|' * len(anahtarlar)]
    metin_satirlari += ['| ' + ' | '.join(yuzde(r.get(k, '')) if 'WER' in k or 'CER' in k else str(r.get(k, '')) for k in anahtarlar) + ' |' for r in satirlar]
    (cikti / 'ozet.md').write_text('Hata oranları yüzde (%) olarak verilmiştir.\n\n' + '\n'.join(metin_satirlari) + '\n', encoding='utf-8')
    print('\n'.join(metin_satirlari))

    # Grafik 1: SNR'ye göre test CER/WER (D2)
    kosullar = ['temiz', '20.0dB', '10.0dB', '0.0dB']
    etiketler = ['temiz', '20 dB', '10 dB', '0 dB']
    fig, ax = plt.subplots(1, 2, figsize=(11, 4), layout='constrained')
    for r in satirlar:
        for i, olcum in enumerate(['WER', 'CER']):
            ys = [100 * r.get(f'test_{c}_{olcum}', float('nan')) for c in kosullar]
            ax[i].plot(etiketler, ys, marker='o', label=r['deney'])
    for i, olcum in enumerate(['WER', 'CER']):
        ax[i].set(title=f'Test {olcum} – gürültü düzeyi (D2)', ylabel=f'{olcum} (%)', xlabel='Koşul'); ax[i].grid(alpha=.3); ax[i].legend()
    fig.savefig(cikti / 'gurultu_etkisi.png', dpi=150); plt.close(fig)

    # Grafik 2: deneyler arası temiz test ve kişisel sonuçlar
    gruplar = [('test_temiz_CER', 'Test (temiz)')] + [(f'{m.stem}_CER', m.stem) for m in kisisel]
    gruplar = [g for g in gruplar if any(g[0] in r for r in satirlar)]
    fig, ax = plt.subplots(figsize=(11, 4.5), layout='constrained')
    genislik = 0.8 / max(1, len(gruplar))
    for j, (anahtar, etk) in enumerate(gruplar):
        ax.bar([i + j * genislik for i in range(len(satirlar))], [100 * r.get(anahtar, float('nan')) for r in satirlar], genislik, label=etk)
    ax.set_xticks([i + genislik * (len(gruplar) - 1) / 2 for i in range(len(satirlar))], [r['deney'] for r in satirlar])
    ax.set(ylabel='CER (%)', title='Deneylere göre karakter hata oranı'); ax.legend(); ax.grid(axis='y', alpha=.3)
    fig.savefig(cikti / 'deney_karsilastirma.png', dpi=150); plt.close(fig)
    print(f'\nÖzet: {cikti / "ozet.md"}  Grafikler: gurultu_etkisi.png, deney_karsilastirma.png')


if __name__ == '__main__':
    ana()
