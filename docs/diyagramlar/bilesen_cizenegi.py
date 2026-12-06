# Yazılım bileşen çizeneği (katman düzeyinde, Graphviz)
import ast
import subprocess
from pathlib import Path

KOK = Path(__file__).resolve().parents[2]
CIKTI = Path(__file__).resolve().parent

KATMANLAR = {  # anahtar: (başlık, dolgu, kenar, [(modül, açıklama)])
    'uyg': ('Uygulama', '#f3e8ff', '#8a5cc2', [('demo', 'canlı demo (mikrofon / dosya), analiz')]),
    'ogr': ('Öğrenme', '#e6f4ea', '#3f8a52', [('egitim', 'eğitim döngüsü, gürültüyle eğitim'), ('degerlendirme', 'tahmin; temiz + 20/10/0 dB test'),
                                            ('model', 'CNN-BiLSTM-CTC'), ('veri', 'manifest, sızıntı denetimi, batch')]),
    'sin': ('Sinyal işleme', '#e3f0ff', '#3f6fb0', [('logmel', 'çerçeve → Hann → FFT → Mel → log'), ('ses', 'WAV oku/yaz, FFmpeg, mikrofon'),
                                                  ('gurultu', 'SNR gürültü, SpecAugment')]),
    'met': ('Metin ve ölçüm', '#fff4e0', '#b07a1e', [('metin', 'Türkçe alfabe, normalleştirme'), ('ctc', 'CTC açgözlü çözme'),
                                                   ('metrikler', 'WER / CER'), ('sozluk', 'sözlükle düzeltme')]),
}


def katman_kenarlari():
    of = {m: k for k, v in KATMANLAR.items() for m, _ in v[3]}
    kenarlar = set()
    for m, katman in of.items():
        agac = ast.parse((KOK / 'logmel_ctc' / f'{m}.py').read_text(encoding='utf-8'))
        for n in ast.walk(agac):
            if isinstance(n, ast.ImportFrom) and n.level == 1 and n.module in of and of[n.module] != katman:
                kenarlar.add((katman, of[n.module]))
    return sorted(kenarlar)


def tablo(baslik, fc, ec, moduller):
    satirlar = ''.join(f'<tr><td align="left"><b><font face="DejaVu Sans Mono">{m}.py</font></b></td>'
                       f'<td align="left"><font point-size="9" color="#333333">{d}</font></td></tr>' for m, d in moduller)
    return (f'<<table border="1" cellborder="0" cellspacing="2" cellpadding="3" style="rounded" bgcolor="{fc}" color="{ec}">'
            f'<tr><td colspan="2" align="left"><b><font color="{ec}" point-size="12">{baslik}</font></b></td></tr>{satirlar}</table>>')


def ana():
    E = katman_kenarlari()
    L = ['digraph G {', '  rankdir=TB; nodesep=0.35; ranksep=0.5; splines=spline; newrank=true;',
         '  node [fontname="DejaVu Sans", fontsize=10, shape=box, style="rounded,filled", fillcolor=white, color="#555555", margin="0.15,0.06"];',
         '  edge [color="#555555", arrowsize=0.7, fontname="DejaVu Sans", fontsize=9, fontcolor="#333333", penwidth=1.2];',
         # veri kaynakları ve dosyalar
         '  node [shape=cylinder, fillcolor="#fff8e8", color="#c9a040"];',
         '  cv [label="Common Voice 17 TR\\n(CC0, ~26 bin kayıt)"]; kis [label="Kişisel kayıtlar\\nK1–K4"];',
         '  man [label="manifest.csv\\n+ provenance.json"]; pt [label="best.pt\\n(ağırlık + mean/std)"]; res [label="results/\\n(metrik, grafik)"];',
         '  node [shape=box, style="rounded,filled", fillcolor=white, color="#555555"];',
         '  hazir [label=<<b>Veri hazırlama</b><br/><font point-size="8">prepare_public_data.py · prepare_full_data.py<br/>kayitlari_hazirla.py</font>>];',
         '  cli [label=<<b>project.py</b><br/><font point-size="8">train · evaluate · transcribe · analyze · lexicon</font>>];',
         '  exp [label=<<b>run_experiments.py</b><br/><font point-size="8">D1–D9 deneyleri</font>>];',
         '  smoke [label=<<b>smoke_test.py</b><br/><font point-size="8">uçtan uca duman testi</font>>];',
         '  analiz [label=<<b>analiz/</b><br/><font point-size="8">log-Mel ve kanal analizleri</font>>];',
         '  subgraph cluster_pkg { label=<<b>logmel_ctc paketi</b>>; fontcolor="#3f8a52"; style="rounded,filled"; fillcolor="#fbfdfb"; color="#4a8c5a"; penwidth=1.5;',
         '    node [shape=plain, style=""];']
    L += [f'    {k} [label={tablo(*v)}];' for k, v in KATMANLAR.items()]
    L += ['  }',
          '  node [shape=box, style="filled", fillcolor="#f6f6f6", color="#888888"];',
          '  subgraph cluster_ext { label=<<b>Dış teknolojiler</b>>; fontcolor="#777777"; style="rounded"; color="#aaaaaa";',
          '    numpy [label="NumPy"]; ffmpeg [label="FFmpeg"]; sd [label="sounddevice"]; torch [label="PyTorch + CUDA"];',
          '    mpl [label="Matplotlib\n(tüm grafikler)"]; diger [label="librosa · HF Hub · Whisper\n(analiz ve veri betikleri)"]; }',
          '  {rank=same; cv; kis; exp; smoke;}', '  {rank=same; hazir; cli; analiz;}', '  {rank=same; sin; met;}',
          '  {rank=same; numpy; ffmpeg; sd; torch; mpl; diger;}',
          '  cv -> hazir; kis -> hazir; exp -> cli; smoke -> cli;',
          '  hazir -> man [style=dashed, color="#b08a2e"]; man -> ogr [style=dashed, color="#b08a2e", label=" okur"];',
          '  cli -> uyg [label=" transcribe,\\n analyze"]; cli -> ogr [label=" train,\\n evaluate"];',
          '  analiz -> sin [label=" log-Mel\\n adımları"];',
          '  ogr -> pt [style=dashed, color="#b08a2e", label=" yazar/okur"]; ogr -> res [style=dashed, color="#b08a2e", label=" yazar"];']
    L += [f'  {a} -> {b} [color="#2f6b3d", penwidth=1.8];' for a, b in E]
    L += ['  sin -> numpy; sin -> ffmpeg; sin -> sd; ogr -> torch;',
          '  pt -> torch [style=invis]; res -> diger [style=invis];', '}']
    nokta = '\n'.join(L)
    (CIKTI / 'bilesen_cizenegi.dot').write_text(nokta, encoding='utf-8')
    subprocess.run(['dot', '-Tpng', '-Gdpi=170', '-o', str(CIKTI / 'bilesen_cizenegi.png')], input=nokta, text=True, check=True)
    subprocess.run(['dot', '-Tsvg', '-o', str(CIKTI / 'bilesen_cizenegi.svg')], input=nokta, text=True, check=True)
    print('katmanlar arası (koddan):', E)


if __name__ == '__main__':
    ana()
