"""D8 için Common Voice 17 Türkçe EĞİTİM bölümünün tamamını toplu (parquet) dosyalardan indirir.

Sayfa sayfa indirme (prepare_public_data.py) yerine Hugging Face'in hazır parquet dosyalarını kullanır;
bu yüzden hızlıdır ve "429 Too Many Requests" hatası almaz.

Doğrulama ve test kümeleri D1–D5 ile AYNI tutulur (data/commonvoice_5k içindeki 397 + 398 kayıt);
böylece D8, D1 ile aynı test kümesinde karşılaştırılabilir. Doğrulama/test cümleleriyle aynı metne sahip
eğitim kayıtları elenir (metin sızıntısı önlenir).

Kurulum (bir kez):  pip install huggingface_hub pyarrow
Çalıştırma:         python prepare_full_data.py
Yarıda kalırsa aynı komutu tekrar çalıştır; inen dosyalar atlanır.
"""
import argparse, concurrent.futures, csv, glob, hashlib, json, re, subprocess
from pathlib import Path

KOK = Path(__file__).resolve().parent
DEPO = 'ysdede/commonvoice_17_tr_fixed'


# prepare_public_data.py ile aynı metin kuralları
def temizle(ham):
    yazi = ham.translate(str.maketrans({'I': 'ı', 'İ': 'i', 'â': 'a', 'î': 'i', 'û': 'u', 'Â': 'a', 'Î': 'i', 'Û': 'u'})).lower()
    if re.search(r'[0-9qwx]', yazi):
        return None
    yazi = ' '.join(re.sub('[^a-zçğıöşü ]', '', yazi).split())
    return yazi or None


def wav_yap(ses_baytlari, yol):
    komut = ['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', 'pipe:0', '-ac', '1', '-ar', '16000', '-c:a', 'pcm_s16le', str(yol)]
    subprocess.run(komut, input=ses_baytlari, check=True, capture_output=True)


def ana():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--out', default='data/commonvoice_full')
    ap.add_argument('--base', default='data/commonvoice_5k', help='doğrulama/test kümesinin alınacağı klasör')
    ap.add_argument('--limit', type=int, default=0, help='en fazla bu kadar eğitim kaydı (0 = hepsi)')
    ap.add_argument('--workers', type=int, default=6)
    a = ap.parse_args()
    try:
        from huggingface_hub import snapshot_download
        import pyarrow.parquet as pq
    except ImportError:
        raise SystemExit('Önce şunu çalıştır:  pip install huggingface_hub pyarrow')

    cikti = KOK / a.out; cikti.mkdir(parents=True, exist_ok=True)
    taban = KOK / a.base
    with (taban / 'manifest.csv').open(encoding='utf-8-sig', newline='') as f:
        taban_satirlari = [r for r in csv.DictReader(f) if r['split'] in ('val', 'test')]
    if not taban_satirlari:
        raise SystemExit(f'{taban}/manifest.csv içinde val/test bulunamadı. Önce prepare_public_data.py çalışmalı.')
    ayrilan_metin = {r['text'] for r in taban_satirlari}

    print('Parquet dosyaları indiriliyor (yaklaşık 250 MB)...', flush=True)
    onbellek = KOK / 'data/_hf_parquet'
    snapshot_download(repo_id=DEPO, repo_type='dataset', allow_patterns=['data/train-*'], local_dir=str(onbellek))
    dosyalar = sorted(glob.glob(str(onbellek / 'data' / 'train-*.parquet')))
    if not dosyalar:
        raise SystemExit('Parquet dosyası bulunamadı; internet bağlantısını kontrol edip tekrar dene.')

    isler, atlanan, gorulen_ses, gorulen_ayrilan_metin = [], {'metin': 0, 'sure': 0, 'sizinti': 0, 'tekrar': 0}, set(), 0
    idx = 0
    for fp in dosyalar:
        pf = pq.ParquetFile(fp)
        for rg in range(pf.num_row_groups):
            tablo = pf.read_row_group(rg, columns=['audio', 'transcription', 'duration'])
            for satir in tablo.to_pylist():
                idx += 1
                yazi = temizle(satir['transcription'] or '')
                if not yazi:
                    atlanan['metin'] += 1; continue
                if not (1 <= (satir.get('duration') or 0) <= 9):
                    atlanan['sure'] += 1; continue
                if yazi in ayrilan_metin:
                    atlanan['sizinti'] += 1; continue
                ses_verisi = satir['audio'] or {}
                veriler = ses_verisi.get('bytes')
                if not veriler:
                    raise SystemExit('Parquet içinde ses baytları yok; bu veri kümesi biçimi beklenenden farklı. Bana haber ver.')
                parmak_izi = hashlib.sha256(veriler).hexdigest()
                if parmak_izi in gorulen_ses:
                    atlanan['tekrar'] += 1; continue
                gorulen_ses.add(parmak_izi)
                isler.append({'path': f'train_{idx:06d}.wav', 'text': yazi, 'speaker': 'unknown', 'split': 'train',
                              'duration': satir['duration'], 'original_text': satir['transcription'], 'bytes': veriler})
                if a.limit and len(isler) >= a.limit:
                    break
            if a.limit and len(isler) >= a.limit:
                break
        if a.limit and len(isler) >= a.limit:
            break
    print(f'{idx} satır okundu; {len(isler)} eğitim kaydı seçildi; elenen: {atlanan}', flush=True)

    def isle(is_):
        p = cikti / is_['path']
        if not p.exists():
            wav_yap(is_['bytes'], p)
        return is_

    bitti, hatalar = [], []
    with concurrent.futures.ThreadPoolExecutor(max_workers=a.workers) as havuz:
        gelecekler = {havuz.submit(isle, j): j for j in isler}
        for n, f in enumerate(concurrent.futures.as_completed(gelecekler), 1):
            try:
                bitti.append(f.result())
            except Exception as e:
                hatalar.append({'path': gelecekler[f]['path'], 'error': str(e)[:160]})
            if n % 1000 == 0:
                print(f'{n}/{len(isler)} dönüştürüldü', flush=True)
    bitti.sort(key=lambda j: j['path'])

    goreli = Path('..') / Path(a.base).name
    satirlar = [{k: j[k] for k in ('path', 'text', 'speaker', 'split')} for j in bitti]
    satirlar += [{'path': (goreli / r['path']).as_posix(), 'text': r['text'], 'speaker': r['speaker'], 'split': r['split']} for r in taban_satirlari]
    with (cikti / 'manifest.csv').open('w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['path', 'text', 'speaker', 'split']); w.writeheader(); w.writerows(satirlar)
    ozet_tablosu = {'train': {'count': len(bitti), 'minutes': round(sum(j['duration'] for j in bitti) / 60, 1)},
                    'val': sum(r['split'] == 'val' for r in taban_satirlari), 'test': sum(r['split'] == 'test' for r in taban_satirlari)}
    ust_veri = {'source': 'https://huggingface.co/datasets/' + DEPO, 'license_as_declared': 'CC0-1.0', 'speaker_ids_available': False,
                'val_test_from': str(a.base), 'filters': 'metin kuralları, 1-9 s süre, val/test ile aynı metin elendi, aynı ses elendi',
                'skipped': atlanan, 'summary': ozet_tablosu, 'errors': hatalar,
                'records': [{k: j[k] for k in ('path', 'text', 'duration', 'original_text')} for j in bitti]}
    (cikti / 'provenance.json').write_text(json.dumps(ust_veri, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps(ozet_tablosu, ensure_ascii=False))
    print(f'Dönüştürme hatası: {len(hatalar)}. Manifest: {cikti / "manifest.csv"}')


if __name__ == '__main__':
    ana()
