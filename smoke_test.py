# Uzun eğitimden önce 1-2 dakikalık uçtan uca kontrol
import csv, subprocess, sys, time
from pathlib import Path
KOK=Path(__file__).resolve().parent
kaynak=KOK/'data/commonvoice_subset/manifest.csv'
satirlar=list(csv.DictReader(kaynak.open(encoding='utf-8-sig')))
kucuk=[r for r in satirlar if r['split']=='train'][:40]+[r for r in satirlar if r['split']=='val'][:10]+[r for r in satirlar if r['split']=='test'][:10]
hedef_yol=KOK/'data/commonvoice_subset/smoke_manifest.csv'
with hedef_yol.open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,fieldnames=['path','text','speaker','split']);w.writeheader();w.writerows(kucuk)
py=sys.executable
import shutil
for eski in KOK.glob('results/smoke_*'):
    shutil.rmtree(eski) if eski.is_dir() else eski.unlink()  # eski sonuçlar yanıltmasın
def calistir(*a):
    print('\n>>>',' '.join(a),flush=True)
    baslangic=time.time()-1
    r=subprocess.run([py,*a],cwd=KOK)
    if r.returncode!=0:
        # Windows + CUDA kapanış çökmesi: çıktı dosyası BU komut sırasında yazıldıysa sonuç geçerlidir.
        cikti=a[a.index('--out')+1] if '--out' in a else None
        taze=lambda p: p.exists() and p.stat().st_mtime>=baslangic
        ok=cikti and (taze(KOK/cikti) and (KOK/cikti).is_file() or any(taze(KOK/cikti/f) for f in ('run.json','metrics.json','tahmin.txt')))
        if not ok: raise SystemExit(f'Komut başarısız oldu (kod {r.returncode}). Ekranın tamamını gönder.')
        print(f'(uyarı: süreç kapanırken {r.returncode} koduyla çıktı ama sonuç dosyaları yazılmış; devam ediliyor)',flush=True)
calistir('-m','pytest','tests','-q')
for ek,ad in [([],'cnn'),(['--no-cnn'],'nocnn')]:
    calistir('project.py','train',str(hedef_yol),'--allow-unknown-speakers','--epochs','2','--min-epochs','1','--specaug','--out',f'results/smoke_{ad}',*ek)
calistir('project.py','evaluate',str(hedef_yol),'results/smoke_cnn/best.pt','--allow-unknown-speakers','--split','test','--out','results/smoke_eval')
calistir('project.py','evaluate','data/ilk_kayitlar/manifest.csv','results/smoke_cnn/best.pt','--split','personal','--seeds','42','--out','results/smoke_personal')
calistir('project.py','transcribe','results/smoke_cnn/best.pt','data/ilk_kayitlar/ses_194237.wav','--reference','bugün hava oldukça güzel','--out','results/smoke_demo')
# D8 bileşenleri: büyük model, 40 Mel, gürültüyle eğitim, öğrenme oranı azaltma, sözlük düzeltmesi
calistir('project.py','train',str(hedef_yol),'--allow-unknown-speakers','--epochs','2','--min-epochs','1','--specaug','--big','--sched','--noise-aug','--noise-prob','1','--mels','40','--batch','16','--out','results/smoke_big')
calistir('project.py','lexicon',str(kaynak),'--out','results/smoke_sozluk.txt')
calistir('project.py','evaluate',str(hedef_yol),'results/smoke_big/best.pt','--allow-unknown-speakers','--split','test','--seeds','42','--lexicon','results/smoke_sozluk.txt','--out','results/smoke_big_eval')
calistir('project.py','transcribe','results/smoke_big/best.pt','data/ilk_kayitlar/ses_194237.wav','--lexicon','results/smoke_sozluk.txt','--out','results/smoke_big_demo')
print('\nDUMAN TESTİ BAŞARILI: kod uçtan uca çalışıyor. results/smoke_* klasörleri silinebilir.')
