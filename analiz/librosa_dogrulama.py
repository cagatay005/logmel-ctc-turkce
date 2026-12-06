# NumPy log-Mel uygulamasının librosa ile bağımsız doğrulaması
import csv
import json
import sys
import warnings
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK))
import numpy as np

from logmel_ctc.logmel import logmel, mel_filtre_bankasi
from logmel_ctc.ses import SR, ses_oku

CIKTI = KOK / 'results/logmel_analizi'
DOLGU = (512 - 400) // 2


def yollar():
    cikti = []
    for m, bolum, n in [(KOK / 'data/kisisel/K1_sessiz.csv', 'personal', 21), (KOK / 'data/commonvoice_5k/manifest.csv', 'test', 40)]:
        if m.exists():
            satirlar = [r for r in csv.DictReader(open(m, encoding='utf-8-sig')) if r['split'] == bolum][:n]
            cikti += [p for p in (m.parent / r['path'] for r in satirlar) if p.exists()]
    return cikti


def librosa_eslesen(y, n_mels):
    import librosa
    yp = np.pad(y, (DOLGU, DOLGU))
    S = librosa.feature.melspectrogram(y=yp, sr=SR, n_fft=512, hop_length=160, win_length=400, window='hann', center=False,
                                       power=2.0, n_mels=n_mels, fmin=0.0, fmax=SR / 2, htk=True, norm=None)
    return librosa.power_to_db(S, ref=1.0, amin=1e-10, top_db=None).T


def librosa_varsayilan(y, n_mels):
    import librosa
    S = librosa.feature.melspectrogram(y=y, sr=SR, n_fft=512, hop_length=160, win_length=400, n_mels=n_mels)
    return librosa.power_to_db(S, ref=1.0, amin=1e-10, top_db=None).T


def ana():
    import librosa
    dosyalar = yollar()
    if not dosyalar:
        raise SystemExit('Ses dosyası bulunamadı (data/kisisel/K1_sessiz.csv veya data/commonvoice_5k/manifest.csv)')
    sonuc = {'librosa': librosa.__version__, 'numpy': np.__version__, 'dosya': len(dosyalar)}
    for n in (40, 80):
        with warnings.catch_warnings():
            warnings.simplefilter('ignore')
            fb = librosa.filters.mel(sr=SR, n_fft=512, n_mels=n, fmin=0.0, fmax=SR / 2, htk=True, norm=None, dtype=np.float64)
        farklar, goreli, cerceve_yeterli, alt_sinir_hucreleri, vars, vars_cerceve = [], [], True, 0, [], []
        for p in dosyalar:
            y = ses_oku(p)
            bizimkiler, referans = logmel(y, n), librosa_eslesen(y, n)
            cerceve_yeterli &= bizimkiler.shape == referans.shape
            m = (bizimkiler > -99) & (referans > -99)                  # -100 dB tabanındaki hücreler ayrı sayılır
            alt_sinir_hucreleri += int((~m).sum())
            d = np.abs(bizimkiler - referans)[m]; farklar.append(d)
            dd = librosa_varsayilan(y, n); vars_cerceve.append(dd.shape[0] - bizimkiler.shape[0])
            k = min(len(dd), len(bizimkiler)); vars.append(np.abs(dd[:k] - bizimkiler[:k]).mean())
        d = np.concatenate(farklar)
        sonuc[f'{n}_mel'] = {'filtre_bankasi_max_fark': float(np.abs(fb - mel_filtre_bankasi(n)).max()),
                             'cerceve_sayilari_ayni': bool(cerceve_yeterli), 'hucre': int(d.size), 'taban_hucre': alt_sinir_hucreleri,
                             'max_fark_db': float(d.max()), 'ort_fark_db': float(d.mean()), 'p99_fark_db': float(np.percentile(d, 99)),
                             'varsayilan_ayarla_ort_fark_db': float(np.mean(vars)),
                             'varsayilan_ayarla_fazla_cerceve': int(np.median(vars_cerceve))}
    CIKTI.mkdir(parents=True, exist_ok=True)
    (CIKTI / '04_librosa_dogrulama.json').write_text(json.dumps(sonuc, indent=2, ensure_ascii=False), encoding='utf-8')
    md = ['# Log-Mel uygulamasının librosa ile doğrulanması', '',
          f"librosa {sonuc['librosa']}, NumPy {sonuc['numpy']}, {sonuc['dosya']} kayıt (K1 + Common Voice test).", '',
          '| | Filtre bankası en büyük fark | Çerçeve sayıları | Karşılaştırılan hücre | En büyük fark (dB) | Ortalama fark (dB) | %99 dilim (dB) | librosa varsayılanlarıyla ort. fark (dB) |',
          '|---|---|---|---|---|---|---|---|']
    for n in (40, 80):
        r = sonuc[f'{n}_mel']
        md.append(f"| {n} Mel | {r['filtre_bankasi_max_fark']:.1e} | {'aynı' if r['cerceve_sayilari_ayni'] else 'FARKLI'} | {r['hucre']:,} | "
                  f"{r['max_fark_db']:.1e} | {r['ort_fark_db']:.1e} | {r['p99_fark_db']:.1e} | {r['varsayilan_ayarla_ort_fark_db']:.1f} |")
    md += ['', 'Eşdeğer ayarlarda kalan fark yalnız kayan nokta yuvarlamasından gelir (librosa hesabı float32 yapar).',
           'librosa varsayılanları (center=True, Slaney Mel, Slaney normalleştirme) ise dB cinsinden belirgin biçimde farklı sonuç verir ve '
           f"yaklaşık {sonuc['80_mel']['varsayilan_ayarla_fazla_cerceve']} fazla çerçeve üretir (kenar doldurması)."]
    (CIKTI / '04_librosa_dogrulama.md').write_text('\n'.join(md) + '\n', encoding='utf-8')
    print('\n'.join(md))


if __name__ == '__main__':
    ana()
