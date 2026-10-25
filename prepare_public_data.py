# Açık Common Voice Türkçe alt kümesi
import concurrent.futures,csv,hashlib,json,re,subprocess,time
from pathlib import Path
import requests
KOK=Path(__file__).resolve().parent
CIKTI=KOK/'data/commonvoice_subset'
ARGUMANLAR=None
DEPO='ysdede/commonvoice_17_tr_fixed'

# 429 (çok fazla istek) ve geçici sunucu hatalarında bekleyip yeniden dener
def getir(url,params=None,deneme_sayisi=8):
 for deneme in range(deneme_sayisi):
  try:
   r=requests.get(url,params=params,timeout=60)
   if r.status_code==429 or r.status_code>=500:
    bekleme=int(r.headers.get('Retry-After') or 0) or min(90,5*2**deneme)
    print(f'  sunucu meşgul ({r.status_code}); {bekleme} sn bekleniyor...',flush=True)
    time.sleep(bekleme);continue
   r.raise_for_status();return r
  except (requests.ConnectionError,requests.Timeout):
   time.sleep(min(60,3*2**deneme))
 raise RuntimeError(f'{deneme_sayisi} denemede indirilemedi: {url[:90]}')

# Sayfa listesini diske önbellekler; yarıda kalırsa yeniden çalıştırınca kaldığı yerden sürer
def sayfa(bolum,kayma,uzunluk):
 onbellek=CIKTI/'_sayfalar'/f'{bolum}_{kayma}_{uzunluk}.json'
 if onbellek.exists() and not ARGUMANLAR.refresh:
  return json.loads(onbellek.read_text(encoding='utf-8'))
 d=getir('https://datasets-server.huggingface.co/rows',{'dataset':DEPO,'config':'default','split':bolum,'offset':kayma,'length':uzunluk}).json()
 onbellek.parent.mkdir(parents=True,exist_ok=True);onbellek.write_text(json.dumps(d),encoding='utf-8')
 time.sleep(1.5)  # sunucuyu yormamak için
 return d

def indir(oge):
 bolum,idx,satir=oge
 ham=satir['transcription']
 yazi=ham.translate(str.maketrans({'I':'ı','İ':'i','â':'a','î':'i','û':'u','Â':'a','Î':'i','Û':'u'})).lower()
 if re.search(r'[0-9qwx]',yazi):return None
 yazi=' '.join(re.sub('[^a-zçğıöşü ]','',yazi).split())
 if not yazi or not 1<=satir['duration']<=9:return None
 yol=CIKTI/f'{bolum}_{idx:06d}.wav'
 if not yol.exists():
  ses_verisi=getir(satir['audio'][0]['src']).content
  komut=['ffmpeg','-nostdin','-v','error','-y','-i','pipe:0','-ac','1','-ar','16000','-c:a','pcm_s16le',str(yol)]
  subprocess.run(komut,input=ses_verisi,check=True,capture_output=True)
 return {'path':yol.name,'text':yazi,'speaker':'unknown','split':{'validation':'val'}.get(bolum,bolum),'source_split':bolum,'source_row':idx,'original_text':ham,'duration':satir['duration'],'sha256':hashlib.sha256(yol.read_bytes()).hexdigest()}

def ana():
 global OUT,ARGS
 import argparse
 ap=argparse.ArgumentParser(description='Common Voice 17 Türkçe alt kümesini indirir (FFmpeg gerekir).')
 ap.add_argument('--train',type=int,default=5000,help='eğitim adayı sayısı (filtre sonrası azalabilir)')
 ap.add_argument('--val',type=int,default=400)
 ap.add_argument('--test',type=int,default=400)
 ap.add_argument('--out',default='data/commonvoice_5k')
 ap.add_argument('--refresh',action='store_true',help='önbelleğe alınmış sayfa listelerini yeniden indir')
 ARGUMANLAR=ap.parse_args();CIKTI=KOK/ARGUMANLAR.out
 CIKTI.mkdir(parents=True,exist_ok=True)
 ogeler=[]
 # Her bölmeden istenen sayıda aday, bölmenin tamamına yayılmış 100'lük sayfalarla alınır.
 for bolum,toplam,istenen in [('train',26501,ARGUMANLAR.train),('validation',8639,ARGUMANLAR.val),('test',9650,ARGUMANLAR.test)]:
  sayfalar=max(1,-(-istenen//100))
  adim=max(100,(toplam-100)//sayfalar)
  for k in range(sayfalar):
   kayma=min(k*adim,toplam-100)
   d=sayfa(bolum,kayma,min(100,istenen-k*100))
   ogeler.extend((bolum,x['row_idx'],x['row']) for x in d['rows'])
   print(f'  {bolum}: sayfa {k+1}/{sayfalar}',flush=True)
  print(f'{bolum}: {sum(i[0]==bolum for i in ogeler)} aday',flush=True)
 satirlar=[];hatalar=[]
 with concurrent.futures.ThreadPoolExecutor(max_workers=4) as havuz:
  gelecekler={havuz.submit(indir,oge):oge for oge in ogeler}
  for n,f in enumerate(concurrent.futures.as_completed(gelecekler),1):
   try:
    satir=f.result()
    if satir:satirlar.append(satir)
   except Exception as e:hatalar.append({'split':gelecekler[f][0],'row':gelecekler[f][1],'error':str(e)[:160]})
   if n%100==0:print(f'{n}/{len(ogeler)} işlendi; {len(satirlar)} kayıt hazır',flush=True)
 # Aynı dosya ve aynı cümle farklı bölmelerde bulunmasın.
 satirlar.sort(key=lambda r:({'train':0,'val':1,'test':2}[r['split']],r['source_row']))
 tutulan=[];gorulen_ses=set();gorulen_metin={};kopyalar=0
 for r in satirlar:
  if r['sha256'] in gorulen_ses or (r['text'] in gorulen_metin and gorulen_metin[r['text']]!=r['split']):kopyalar+=1;continue
  gorulen_ses.add(r['sha256']);gorulen_metin[r['text']]=r['split'];tutulan.append(r)
 with (CIKTI/'manifest.csv').open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=['path','text','speaker','split'],extrasaction='ignore');w.writeheader();w.writerows(tutulan)
 ozet_tablosu={s:{'count':sum(r['split']==s for r in tutulan),'minutes':sum(r['duration'] for r in tutulan if r['split']==s)/60} for s in ['train','val','test']}
 ust_veri={'source':'https://huggingface.co/datasets/'+DEPO,'license_as_declared':'CC0-1.0','speaker_ids_available':False,'limitation':'Original source splits retained; speaker-disjointness cannot be verified.','requested':{'train':ARGUMANLAR.train,'val':ARGUMANLAR.val,'test':ARGUMANLAR.test},'duplicates_removed':kopyalar,'summary':ozet_tablosu,'errors':hatalar,'records':tutulan}
 (CIKTI/'provenance.json').write_text(json.dumps(ust_veri,ensure_ascii=False,indent=2),encoding='utf-8')
 print(json.dumps(ozet_tablosu,ensure_ascii=True),flush=True)
 print('İndirme hatası:',len(hatalar),'| Elenen tekrar:',kopyalar)
 if hatalar:print('Hatalı kayıtlar için komutu aynen tekrar çalıştır; inenler atlanır. Yine hata olursa sonuna --refresh ekle.')
if __name__=='__main__':ana()
