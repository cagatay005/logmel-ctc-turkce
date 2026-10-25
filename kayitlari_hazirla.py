"""Telefon kayıtlarını (M4A vb.) 16 kHz WAV'a çevirir ve kişisel manifest oluşturur.

Kayıtları KAYIT_PLANI.md'deki cümle sırasıyla yap. Telefon dosya adları zaman damgası içerdiği için
(ör. "Ses 261025_194237.m4a") ada göre sıralama kayıt sırasını verir.

Örnekler:
  K1 (sessiz oda, her cümle 2 kez):
    python kayitlari_hazirla.py ham_kayitlar/K1 --kosul K1_sessiz --konusmaci mustafa --tekrar 2
  K2 (gürültülü ortam, 1 kez):
    python kayitlari_hazirla.py ham_kayitlar/K2 --kosul K2_gurultulu --konusmaci mustafa --tekrar 1
  K3 (ikinci konuşmacı, 1 kez):
    python kayitlari_hazirla.py ham_kayitlar/K3 --kosul K3_ikinci_konusmaci --konusmaci konusmaci2 --tekrar 1

Çıktı: data/kisisel/<kosul>/*.wav ve data/kisisel/<kosul>.csv
Bir cümleyi yanlış okuduysan CSV'deki metni söylediğin şekilde düzelt. Ham dosyalar değiştirilmez.
"""
import argparse, csv, re, subprocess, wave
from pathlib import Path

KOK = Path(__file__).resolve().parent
SES_UZANTILARI = {'.m4a', '.mp3', '.wav', '.aac', '.ogg', '.opus', '.flac', '.3gp', '.amr', '.webm'}


def cumleler():
    yazi = (KOK / 'KAYIT_PLANI.md').read_text(encoding='utf-8')
    return [m.group(1).strip() for m in re.finditer(r'^\s*\d+\.\s+(.+)$', yazi, re.M)]


def ana():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('klasor', help='ham kayıtların olduğu klasör')
    ap.add_argument('--kosul', required=True, help='K1_sessiz / K2_gurultulu / K3_ikinci_konusmaci')
    ap.add_argument('--konusmaci', required=True)
    ap.add_argument('--tekrar', type=int, default=1, help='her cümlenin art arda kaç kez okunduğu')
    a = ap.parse_args()
    dosyalar = sorted(p for p in Path(a.klasor).iterdir() if p.suffix.lower() in SES_UZANTILARI)
    cumle_listesi = cumleler()
    beklenen = len(cumle_listesi) * a.tekrar
    if len(dosyalar) != beklenen:
        print(f'UYARI: {len(dosyalar)} dosya bulundu, {beklenen} bekleniyordu. Eşleşmeyi CSV üzerinde mutlaka kontrol et.')
    cikti = KOK / 'data/kisisel' / a.kosul
    cikti.mkdir(parents=True, exist_ok=True)
    satirlar = []
    for i, f in enumerate(dosyalar):
        k = i // a.tekrar
        if k >= len(cumle_listesi):
            print(f'Fazla dosya atlandı: {f.name}'); continue
        ad = f'{a.kosul}_{k + 1:02d}_{i % a.tekrar + 1}.wav'
        subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', str(f), '-ac', '1', '-ar', '16000', '-c:a', 'pcm_s16le', str(cikti / ad)], check=True)
        with wave.open(str(cikti / ad)) as w:
            sn = w.getnframes() / w.getframerate()
        satirlar.append({'path': f'{a.kosul}/{ad}', 'text': cumle_listesi[k].rstrip('.').strip(), 'speaker': a.konusmaci, 'split': 'personal',
                         'kosul': a.kosul, 'oturum': a.kosul, 'sure_s': round(sn, 2), 'orijinal': f.name})
        print(f'{f.name} -> {ad} ({sn:.1f} s): {satirlar[-1]["text"]}')
    csv_yolu = KOK / 'data/kisisel' / f'{a.kosul}.csv'
    with csv_yolu.open('w', encoding='utf-8-sig', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(satirlar[0])); w.writeheader(); w.writerows(satirlar)
    print(f'\n{len(satirlar)} kayıt hazır: {csv_yolu}\nSüresi 1 s altı veya 10 s üstü olanları dinleyip kontrol et.')


if __name__ == '__main__':
    ana()
