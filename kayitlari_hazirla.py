"""Telefon kayıtlarını (M4A, MP4/AAC, ...) 16 kHz WAV'a çevirir ve kişisel manifest oluşturur.

Cümleler KAYIT_PLANI.md'deki numaralı listeden okunur. Dosya-cümle eşleşmesi iki yolla kurulur:

  1. Sıra ile (varsayılan): Dosya adları kayıt sırasını veriyorsa, ör. "Ses 261025_194237.m4a".
  2. --eslesme CSV: Kayıtlar dinlenerek elle eşleştirildiyse. CSV'de "cumle_no" ve "dosya" sütunları
     bulunur; her ham dosyanın hangi cümle numarası olduğu yazılır (bkz. data/kisisel/K1_eslesme.csv).
  3. --adlardan: Dosyalar cümle adıyla adlandırıldıysa ("Bugün hava oldukça güzel.mp4"). Ad, boşluk ve
     noktalama yok sayılarak cümlelerle karşılaştırılır ("Haftasonu" = "Hafta sonu"); eşleşme tablosu
     data/kisisel/eslesme/<kosul>_eslesme.csv dosyasına yazılır ve onunla dönüştürülür.
  4. --eslestir MODEL: Dosya adları sırayı vermiyorsa (ör. WhatsApp ile aktarılan kayıtlar).
     Her kayıt eğitilmiş modelle metne çevrilir (işlemcide; GPU kullanılmaz). Her kayıt, CER'i en
     düşük cümleye atanır; bir cümle yalnız bir kayda verilir (açgözlü küresel atama). "fark"
     sütunu, en iyi ile ikinci en iyi aday arasındaki CER farkıdır. Küçükse eşleşme belirsizdir
     ve dinlenerek kontrol edilmelidir.

Birebir aynı içerikli dosyalar (ör. iki kez indirilmiş) otomatik ayıklanır.

Örnekler:
  python kayitlari_hazirla.py ham/K1 --kosul K1_sessiz --konusmaci mustafa --eslestir results/deneyler/D3_40mel/best.pt
  python kayitlari_hazirla.py ham/K2 --kosul K2_gurultulu --konusmaci mustafa --tekrar 1

Çıktı: data/kisisel/<kosul>/*.wav ve data/kisisel/<kosul>.csv. Ham dosyalar değiştirilmez.
"""
import argparse
import csv
import hashlib
import re
import subprocess
import wave
from pathlib import Path

KOK = Path(__file__).resolve().parent
SES_UZANTILARI = {'.m4a', '.mp3', '.mp4', '.wav', '.aac', '.ogg', '.opus', '.flac', '.3gp', '.amr', '.webm'}


def cumleler(yol=KOK / 'KAYIT_PLANI.md'):
    yazi = Path(yol).read_text(encoding='utf-8')
    return [m.group(1).strip().rstrip('.').strip() for m in re.finditer(r'^\s*\d+\.\s+(.+)$', yazi, re.M)]


# Ses dosyalarını ada göre sıralar; içeriği birebir aynı olan kopyaları atar
def benzersiz_dosyalar(klasor):
    gorulen, dosyalar = {}, []
    for p in sorted(p for p in Path(klasor).iterdir() if p.suffix.lower() in SES_UZANTILARI):
        h = hashlib.sha256(p.read_bytes()).hexdigest()
        if h in gorulen:
            print(f'Kopya atlandı: {p.name} (= {gorulen[h].name})'); continue
        gorulen[h] = p; dosyalar.append(p)
    return dosyalar


def donustur(kaynak, hedef_yol):
    hedef_yol.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', str(kaynak), '-ac', '1', '-ar', '16000',
                    '-c:a', 'pcm_s16le', str(hedef_yol)], check=True)
    with wave.open(str(hedef_yol)) as w:
        return w.getnframes() / w.getframerate()


# Her kaydı modelle metne çevirir; CER'e göre açgözlü küresel atama yapar
def modelle_eslestir(wavs, cumle_listesi, model_yolu):
    import numpy as np
    from logmel_ctc.degerlendirme import tahmin_et
    from logmel_ctc.logmel import logmel
    from logmel_ctc.metrikler import olcumler
    from logmel_ctc.model import model_yukle
    from logmel_ctc.ses import ses_oku
    model, ck = model_yukle(model_yolu)
    ortalama, std = np.array(ck['mean'], dtype=np.float32), np.array(ck['std'], dtype=np.float32)
    tahminler = tahmin_et(model, [logmel(ses_oku(w), ck['mels'], ck['hop']) for w in wavs], ortalama, std, 'cpu')
    cer = [[olcumler([s], [h])['cer'] for s in cumle_listesi] for h in tahminler]
    return {i: (j, tahminler[i], c, aralik) for i, (j, c, aralik) in ata(cer).items()}


# En düşük CER'li çiftten başlayarak her kayda ve cümleye en fazla bir eşleşme verir
def ata(cer):
    n, m = len(cer), len(cer[0]) if cer else 0
    kullanilan_i, kullanilan_j, sonuc = set(), set(), {}
    for c, i, j in sorted((cer[i][j], i, j) for i in range(n) for j in range(m)):
        if i in kullanilan_i or j in kullanilan_j:
            continue
        digerleri = sorted(cer[i][k] for k in range(m) if k != j)
        sonuc[i] = (j, c, (digerleri[0] - c) if digerleri else 1.0)
        kullanilan_i.add(i); kullanilan_j.add(j)
    return sonuc


def ana():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('klasor', help='ham kayıtların olduğu klasör')
    ap.add_argument('--kosul', required=True, help='K1_sessiz / K2_gurultulu / K3_ikinci_konusmaci / K4_yapay_ses')
    ap.add_argument('--konusmaci', required=True)
    ap.add_argument('--tekrar', type=int, default=1, help='sıra ile eşleşmede her cümlenin kaç kez okunduğu')
    ap.add_argument('--adlardan', action='store_true', help='dosya adları cümlenin kendisi; eşleşme tablosunu adlardan üret')
    ap.add_argument('--eslesme', metavar='CSV', help='elle doldurulmuş cumle_no,dosya eşleşme tablosu')
    ap.add_argument('--eslestir', metavar='MODEL', help='sıra yerine eğitilmiş modelle içerik eşleştirmesi')
    ap.add_argument('--cumleler', default=KOK / 'KAYIT_PLANI.md', help='numaralı cümle listesi içeren dosya')
    a = ap.parse_args()
    cumle_listesi = cumleler(a.cumleler)
    dosyalar = benzersiz_dosyalar(a.klasor)
    cikti = KOK / 'data/kisisel' / a.kosul
    if a.adlardan:
        anahtar = lambda t: re.sub(r'[^a-zçğıöşü]', '', t.translate(str.maketrans({'I': 'ı', 'İ': 'i'})).lower())
        sira = {anahtar(s): i + 1 for i, s in enumerate(cumle_listesi)}
        eslesmeyen = [f.name for f in dosyalar if anahtar(f.stem) not in sira]
        if eslesmeyen:
            raise SystemExit(f'Adı hiçbir cümleye uymayan dosyalar: {eslesmeyen}')
        a.eslesme = KOK / 'data/kisisel/eslesme' / f'{a.kosul}_eslesme.csv'
        a.eslesme.parent.mkdir(parents=True, exist_ok=True)
        with open(a.eslesme, 'w', encoding='utf-8', newline='') as fh:
            w = csv.writer(fh); w.writerow(['cumle_no', 'dosya'])
            w.writerows(sorted((sira[anahtar(f.stem)], f.name) for f in dosyalar))
        print(f'Eşleşme tablosu adlardan üretildi: {a.eslesme}')
    if a.eslesme:
        with open(a.eslesme, encoding='utf-8-sig', newline='') as fh:
            tablo = {r['dosya'].strip(): r['cumle_no'].strip() for r in csv.DictReader(fh)}
        ada_gore = {f.name: f for f in dosyalar}
        bilinmeyen = [d for d in tablo if d not in ada_gore]
        bos = [d for d, n in tablo.items() if not n]
        numaralar = [int(n) for n in tablo.values() if n]
        kopya = sorted({n for n in numaralar if numaralar.count(n) > 1})
        kotu = [n for n in numaralar if not 1 <= n <= len(cumle_listesi)]
        if bilinmeyen or bos or kopya or kotu:
            raise SystemExit(f'Eşleşme tablosunda sorun var.\n  klasörde olmayan dosya: {bilinmeyen}\n  boş satır: {bos}'
                             f'\n  iki kez kullanılan cümle no: {kopya}\n  geçersiz no: {kotu}')
        satirlar = []
        for d, n in sorted(tablo.items(), key=lambda x: int(x[1])):
            j = int(n) - 1; ad = f'{a.kosul}_{j + 1:02d}.wav'
            sn = donustur(ada_gore[d], cikti / ad)
            satirlar.append({'path': f'{a.kosul}/{ad}', 'text': cumle_listesi[j], 'speaker': a.konusmaci, 'split': 'personal',
                             'kosul': a.kosul, 'sure_s': round(sn, 2), 'orijinal': d})
            print(f'{d} -> {ad} ({sn:.1f} s): {cumle_listesi[j]}')
        eksik = [j + 1 for j in range(len(cumle_listesi)) if str(j + 1) not in tablo.values()]
        sol = [f.name for f in dosyalar if f.name not in tablo]
        if eksik: print(f'Kaydı olmayan cümleler: {eksik}')
        if sol: print(f'Tabloda olmayan dosyalar (atlandı): {sol}')
    elif a.eslestir:
        gecici = [cikti / f'_ham_{i:02d}.wav' for i in range(len(dosyalar))]
        saniyeler = [donustur(f, t) for f, t in zip(dosyalar, gecici)]
        if len(dosyalar) != len(cumle_listesi):
            print(f'UYARI: {len(dosyalar)} kayıt, {len(cumle_listesi)} cümle. Fazla kayıtlar eşleşmeden kalır.')
        esles = modelle_eslestir(gecici, cumle_listesi, a.eslestir)
        satirlar = []
        print(f'\n{"kayıt":<44} {"cümle":>5} {"CER":>6} {"fark":>6}  model çıktısı')
        for i in sorted(esles, key=lambda i: esles[i][0]):
            f = dosyalar[i]; j, tahmin, c, aralik = esles[i]
            ad = f'{a.kosul}_{j + 1:02d}.wav'
            gecici[i].replace(cikti / ad)
            bayrak = '  <- DİNLE' if aralik < 0.10 or c > 0.70 else ''
            print(f'{f.name:<44} {j + 1:>5} {100 * c:>5.0f}% {100 * aralik:>5.0f}%  {tahmin}{bayrak}')
            satirlar.append({'path': f'{a.kosul}/{ad}', 'text': cumle_listesi[j], 'speaker': a.konusmaci, 'split': 'personal',
                             'kosul': a.kosul, 'sure_s': round(saniyeler[i], 2), 'orijinal': f.name,
                             'eslesme_cer': round(c, 3), 'eslesme_farki': round(aralik, 3)})
        for t in gecici:
            if t.exists():
                print(f'Eşleşmeyen kayıt silindi: {t.name}'); t.unlink()
        eksik = [j + 1 for j in range(len(cumle_listesi)) if j not in {m[0] for m in esles.values()}]
        if eksik:
            print(f'Kaydı olmayan cümleler: {eksik}')
    else:
        beklenen = len(cumle_listesi) * a.tekrar
        if len(dosyalar) != beklenen:
            print(f'UYARI: {len(dosyalar)} dosya bulundu, {beklenen} bekleniyordu. Eşleşmeyi CSV üzerinde mutlaka kontrol et.')
        satirlar = []
        for i, f in enumerate(dosyalar):
            k = i // a.tekrar
            if k >= len(cumle_listesi):
                print(f'Fazla dosya atlandı: {f.name}'); continue
            ad = f'{a.kosul}_{k + 1:02d}_{i % a.tekrar + 1}.wav' if a.tekrar > 1 else f'{a.kosul}_{k + 1:02d}.wav'
            sn = donustur(f, cikti / ad)
            satirlar.append({'path': f'{a.kosul}/{ad}', 'text': cumle_listesi[k], 'speaker': a.konusmaci, 'split': 'personal',
                             'kosul': a.kosul, 'sure_s': round(sn, 2), 'orijinal': f.name})
            print(f'{f.name} -> {ad} ({sn:.1f} s): {satirlar[-1]["text"]}')
    satirlar.sort(key=lambda r: r['path'])
    csv_yolu = KOK / 'data/kisisel' / f'{a.kosul}.csv'
    with csv_yolu.open('w', encoding='utf-8-sig', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(satirlar[0])); w.writeheader(); w.writerows(satirlar)
    print(f'\n{len(satirlar)} kayıt hazır: {csv_yolu}\nİşaretli satırları dinleyip kontrol et; yanlışsa CSV\'de metni düzelt.')


if __name__ == '__main__':
    ana()
