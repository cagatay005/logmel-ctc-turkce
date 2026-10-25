"""D7 – Dış referans: Whisper ile kişisel kayıtların çözümü (isteğe bağlı).
Kurulum:  pip install openai-whisper   (ilk çalıştırmada model indirilir)
Örnek:    python whisper_referans.py data/kisisel/K1_sessiz.csv --model small
Not: Whisper çok büyük veriyle önceden eğitilmiştir; sonuçlar eşit koşullu mimari karşılaştırması değildir.
"""
import argparse, csv, json
from pathlib import Path
import numpy as np
import project as p


def ana():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('manifest'); ap.add_argument('--model', default='small'); ap.add_argument('--out', default='results/whisper')
    a = ap.parse_args()
    import whisper
    model = whisper.load_model(a.model)
    satirlar = [r for r in p.manifest(a.manifest) if r['split'] == 'personal']
    referanslar, tahminler, cikti_satirlari = [], [], []
    for r in satirlar:
        y = p.ses_oku(r['file']).astype(np.float32)
        yazi = model.transcribe(y, language='tr', fp16=False)['text']
        tahmin = p.normallestir(yazi.translate(str.maketrans('âîûÂÎÛ', 'aiuaiu')))
        referanslar.append(r['text']); tahminler.append(tahmin)
        cikti_satirlari.append({'path': r['path'], 'reference': p.normallestir(r['text']), 'hypothesis': tahmin, **p.olcumler([r['text']], [tahmin])})
        print(cikti_satirlari[-1])
    cikti = Path(a.out) / Path(a.manifest).stem; cikti.mkdir(parents=True, exist_ok=True)
    with (cikti / 'predictions.csv').open('w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(cikti_satirlari[0])); w.writeheader(); w.writerows(cikti_satirlari)
    m = p.olcumler(referanslar, tahminler); (cikti / 'metrics.json').write_text(json.dumps({'model': a.model, **m}, indent=2), encoding='utf-8')
    print(f"Whisper-{a.model}: WER %{100 * m['wer']:.1f}  CER %{100 * m['cer']:.1f}")


if __name__ == '__main__':
    ana()
