"""Türkçe ses analizi ve CNN-BiLSTM-CTC başlangıç uygulaması.
Log-Mel NumPy ile hesaplanır; gerçek metin üretmek için eğitilmiş model gerekir.
"""
import argparse
import csv
import os
import sys
import hashlib
import json
import random
import re
import wave
from pathlib import Path
import numpy as np

SR = 16000
# Windows + CUDA'da büyük LSTM nesneleri silinirken süreç çökebiliyor; nesneler çıkışa kadar burada tutulur.
_TUTULANLAR = []
ALFABE = " abcçdefgğhıijklmnoöprsştuüvyz"
VOCAB = ['<blank>'] + list(ALFABE)

def normallestir(yazi):
    yazi = yazi.translate(str.maketrans({'I':'ı', 'İ':'i'})).lower()
    yazi = re.sub(r"[^a-zçğıöşü ]", '', yazi)
    return ' '.join(yazi.split())

def kodla(yazi):
    yazi = normallestir(yazi)
    desteklenmeyen = set(yazi) - set(ALFABE)
    if desteklenmeyen:
        raise ValueError(f'Sözlük dışı karakter: {desteklenmeyen}')
    if not yazi:
        raise ValueError('Boş referans metin')
    return [VOCAB.index(c) for c in yazi]

def coz(ids):
    sonuc, onceki = [], None
    for deger in ids:
        deger = int(deger)
        if deger != onceki and deger != 0:
            sonuc.append(VOCAB[deger])
        onceki = deger
    return ''.join(sonuc).strip()

def duzenleme_uzakligi(a, b):
    satir = list(range(len(b)+1))
    for i, x in enumerate(a, 1):
        sonraki = [i]
        for j, y in enumerate(b, 1):
            sonraki.append(min(sonraki[-1]+1, satir[j]+1, satir[j-1]+(x != y)))
        satir = sonraki
    return satir[-1]

def olcumler(referanslar, tahminler):
    if len(referanslar) != len(tahminler) or not referanslar:
        raise ValueError('Eşit sayıda ve boş olmayan referans/tahmin gerekli')
    referanslar, tahminler = [normallestir(x) for x in referanslar], [normallestir(x) for x in tahminler]
    if any(not r for r in referanslar):
        raise ValueError('Boş referans metin')
    return {'wer': sum(duzenleme_uzakligi(a.split(),b.split()) for a,b in zip(referanslar,tahminler))/sum(len(x.split()) for x in referanslar),
            'cer': sum(duzenleme_uzakligi(a,b) for a,b in zip(referanslar,tahminler))/sum(len(x) for x in referanslar)}

# Çekirdek okuyucu
def ses_oku(yol):
    with wave.open(str(yol),'rb') as f:
        if f.getsampwidth() != 2 or f.getframerate() != SR:
            raise ValueError('16 kHz, 16-bit PCM WAV gerekli. Ses dönüştürme yönergesine bakın.')
        kanallar = f.getnchannels()
        y = np.frombuffer(f.readframes(f.getnframes()),dtype='<i2').astype(np.float32)/32768
    y = y.reshape(-1,kanallar).mean(axis=1)
    if len(y) < 400 or not np.isfinite(y).all() or np.max(np.abs(y)) < 1e-7:
        raise ValueError('Kayıt çok kısa, sessiz veya geçersiz')
    return y

def ses_yaz(yol, y):
    Path(yol).parent.mkdir(parents=True,exist_ok=True)
    with wave.open(str(yol),'wb') as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR)
        f.writeframes((np.clip(y,-1,1)*32767).astype('<i2').tobytes())

# 25 ms periyodik Hann, 512 FFT, HTK Mel, alan normalleştirmesi yok
def logmel(y, n_mels=80, hop=160):
    if n_mels not in (40,80) or hop not in (160,320):
        raise ValueError('Mel: 40/80; adım: 160/320 olmalı')
    y = np.asarray(y,dtype=np.float32)
    if y.ndim != 1 or len(y)<400 or not np.isfinite(y).all():
        raise ValueError('En az 400 örnekli, sonlu, tek kanallı sinyal gerekli')
    cerceveler = np.lib.stride_tricks.sliding_window_view(y,400)[::hop]
    guc = np.abs(np.fft.rfft(cerceveler*np.hanning(401)[:-1],n=512))**2
    hz = 700*(10**(np.linspace(0,2595*np.log10(1+8000/700),n_mels+2)/2595)-1)
    frekans = np.fft.rfftfreq(512,1/SR)
    yukari = (frekans[None,:]-hz[:-2,None])/(hz[1:-1,None]-hz[:-2,None])
    asagi = (hz[2:,None]-frekans[None,:])/(hz[2:,None]-hz[1:-1,None])
    filtreler = np.maximum(0,np.minimum(yukari,asagi))
    return (10*np.log10(np.maximum(guc@filtreler.T,1e-10))).astype(np.float32)

def gurultu_ekle(y, snr, seed=42):
    rng = np.random.default_rng(seed)
    gurultu_sinyali = rng.normal(size=len(y))
    gurultu_sinyali *= np.sqrt(np.mean(y*y)/(10**(snr/10)*np.mean(gurultu_sinyali*gurultu_sinyali)))
    return (y+gurultu_sinyali).astype(np.float32)  # Analiz float; kırpma ile SNR bozulmaz.

def manifest(yol, bilinmeyen_konusmaci_kabul=False):
    yol = Path(yol)
    with yol.open(encoding='utf-8-sig',newline='') as f:
        satirlar = list(csv.DictReader(f))
    if not satirlar:
        raise ValueError('Manifest boş')
    gerekli = {'path','text','speaker','split'}
    if not gerekli.issubset(satirlar[0]):
        raise ValueError(f'Gerekli sütunlar: {gerekli}')
    konusmacilar, ozetler = {}, {}
    for r in satirlar:
        if r['split'] not in ('train','val','test','personal') or not r['speaker'].strip():
            raise ValueError('Geçersiz split veya boş konuşmacı')
        r['file'] = str((yol.parent/r['path']).resolve())
        kodla(r['text'])
        parmak_izi = hashlib.sha256(ses_oku(r['file']).tobytes()).hexdigest()
        kontroller = [(parmak_izi, ozetler)]
        if r['speaker'] == 'unknown':
            if not bilinmeyen_konusmaci_kabul:
                raise ValueError('Konuşmacı kimliği eksik. Kaynak sınırlılığını kabul ederek --allow-unknown-speakers kullanın.')
        else:
            kontroller.append((r['speaker'], konusmacilar))
        for anahtar, gorulen in kontroller:
            if anahtar in gorulen and gorulen[anahtar] != r['split']:
                raise ValueError('Bölmeler arasında ortak konuşmacı veya aynı ses var')
            gorulen[anahtar] = r['split']
    return satirlar


# Eğitim metinlerinden çıkarılan kelime listesiyle son düzeltme
class Sozluk:
    def __init__(self, sayilar, en_buyuk_uzaklik=2):
        self.sayilar=dict(sayilar); self.en_buyuk_uzaklik=en_buyuk_uzaklik; self.silinenler={}
        for w in self.sayilar:
            for d in self._silinenler(w,en_buyuk_uzaklik):
                self.silinenler.setdefault(d,[]).append(w)
    @staticmethod
    def _silinenler(kelime, derinlik):
        cikti={kelime}; uc_noktalar={kelime}
        for _ in range(derinlik):
            uc_noktalar={w[:i]+w[i+1:] for w in uc_noktalar for i in range(len(w)) if len(w)>1}
            cikti|=uc_noktalar
        return cikti
    @classmethod
    def manifestten(cls, yol, bilinmeyen_konusmaci_kabul=True):
        from collections import Counter
        with Path(yol).open(encoding='utf-8-sig',newline='') as f:
            satirlar=[r for r in csv.DictReader(f) if r['split']=='train']
        return cls(Counter(w for r in satirlar for w in normallestir(r['text']).split()))
    def kaydet(self, yol):
        Path(yol).write_text(''.join(f'{w}\t{c}\n' for w,c in sorted(self.sayilar.items(),key=lambda x:-x[1])),encoding='utf-8')
    @classmethod
    def yukle(cls, yol):
        sayilar={}
        for satir_metni in Path(yol).read_text(encoding='utf-8').splitlines():
            w,c=satir_metni.split('\t'); sayilar[w]=int(c)
        return cls(sayilar)
    def kelime(self, w):
        if w in self.sayilar or len(w)<3: return w
        limit_degeri=1 if len(w)<=5 else self.en_buyuk_uzaklik
        en_iyi=None
        for d in self._silinenler(w,limit_degeri):
            for aday in self.silinenler.get(d,()):
                if abs(len(aday)-len(w))>limit_degeri: continue
                uzaklik=duzenleme_uzakligi(w,aday)
                if uzaklik<=limit_degeri:
                    anahtar=(uzaklik,-self.sayilar[aday])
                    if en_iyi is None or anahtar<en_iyi[0]: en_iyi=(anahtar,aday)
        return en_iyi[1] if en_iyi else w
    def __call__(self, yazi):
        return ' '.join(self.kelime(w) for w in yazi.split())

# cnn=True
def model_olustur(n_mels=80, cnn=True, buyuk=False):
    import torch
    from torch import nn
    class Model(nn.Module):
        def __init__(self):
            super().__init__()
            self.cnn_kullan = cnn or buyuk
            self.carpan = 2 if buyuk else 1
            if buyuk:
                # Girdi düzeni [1, 1, Mel, zaman]: stride (1,2) yalnız zamanı yarıya indirir.
                self.cnn = nn.Sequential(nn.Conv2d(1,32,3,padding=1),nn.ReLU(),nn.MaxPool2d((2,1)),
                                         nn.Conv2d(32,32,3,stride=(1,2),padding=1),nn.ReLU(),nn.MaxPool2d((2,1)))
                self.rnn = nn.LSTM(32*(n_mels//4),256,num_layers=3,dropout=0.3,batch_first=True,bidirectional=True)
                self.drop = nn.Dropout(0.3)
                self.head = nn.Linear(512,len(VOCAB))
            else:
                if cnn:
                    self.cnn = nn.Sequential(nn.Conv2d(1,16,3,padding=1),nn.ReLU(),nn.MaxPool2d((2,1)),
                                             nn.Conv2d(16,32,3,padding=1),nn.ReLU(),nn.MaxPool2d((2,1)))
                oznitelik_boyutu = 32*(n_mels//4) if cnn else n_mels
                self.rnn = nn.LSTM(oznitelik_boyutu,128,num_layers=2,batch_first=True,bidirectional=True)
                self.drop = nn.Identity()
                self.head = nn.Linear(256,len(VOCAB))
        def cikis_uzunluklari(self,uzunluklar):
            return (uzunluklar+self.carpan-1)//self.carpan
        def forward(self,x,uzunluklar):
            if self.cnn_kullan:
                # Örnekleri ayrı CNN'den geçirerek dolgudan gelen sınır etkisini önle.
                diziler=[]
                for i,uzunluk in enumerate(uzunluklar.tolist()):
                    z=self.cnn(x[i:i+1,:uzunluk].transpose(1,2).unsqueeze(1))
                    diziler.append(z.squeeze(0).permute(2,0,1).flatten(1))
                x=nn.utils.rnn.pad_sequence(diziler,batch_first=True)
            packed=nn.utils.rnn.pack_padded_sequence(x,self.cikis_uzunluklari(uzunluklar).cpu(),batch_first=True,enforce_sorted=False)
            packed,_=self.rnn(packed)
            y,_=nn.utils.rnn.pad_packed_sequence(packed,batch_first=True)
            return self.head(self.drop(y)).log_softmax(-1).transpose(0,1)
    return Model()

def parametre_say(model):
    return sum(p.numel() for p in model.parameters())

# SpecAugment (Park vd., 2019)
def spec_augment(x, rng):
    x = x.copy(); T, M = x.shape
    for _ in range(2):
        f = int(rng.integers(0, M//8 + 1)); f0 = int(rng.integers(0, M - f + 1)); x[:, f0:f0+f] = 0
    for _ in range(2):
        t = int(rng.integers(0, min(40, T//10) + 1)); t0 = int(rng.integers(0, T - t + 1)); x[t0:t0+t, :] = 0
    return x

# CTC için çıkış çerçevesi sayısı, hedef uzunluk + ardışık tekrarlar kadar olmalı
def ctc_sigar_mi(cerceve_sayisi, yazi, carpan=1):
    y=kodla(yazi)
    return -(-cerceve_sayisi//carpan) >= len(y)+sum(a==b for a,b in zip(y,y[1:]))

def batch_olustur(ogeler, ortalama, std, cihaz, rng=None, carpan=1):
    import torch
    from torch.nn.utils.rnn import pad_sequence
    oznitelikler=[(x.astype(np.float32)-ortalama)/std for x,_ in ogeler]
    if rng is not None:
        oznitelikler=[spec_augment(x,rng) for x in oznitelikler]
    xs=[torch.tensor(x,dtype=torch.float32) for x in oznitelikler]
    ys=[kodla(t) for _,t in ogeler]
    for x,y in zip(xs,ys):
        minimum=len(y)+sum(a==b for a,b in zip(y,y[1:]))
        if -(-len(x)//carpan)<minimum:
            raise ValueError('CTC için ses çerçevesi sayısı yetersiz')
    return (pad_sequence(xs,batch_first=True).to(cihaz),torch.tensor([len(x) for x in xs]),
            torch.tensor(sum(ys,[]),dtype=torch.long).to(cihaz),torch.tensor([len(y) for y in ys]))

def yalniz_oznitelik(oznitelikler, ortalama, std, cihaz):
    import torch
    from torch.nn.utils.rnn import pad_sequence
    xs=[torch.tensor((x.astype(np.float32)-ortalama)/std,dtype=torch.float32) for x in oznitelikler]
    return pad_sequence(xs,batch_first=True).to(cihaz),torch.tensor([len(x) for x in xs])

# items
def tahmin_et(model, ogeler, ortalama, std, cihaz, batch_size=16):
    import torch
    model.eval(); sonuc=[]
    oznitelikler=[it[0] if isinstance(it,tuple) else it for it in ogeler]
    with torch.no_grad():
        for s in range(0,len(oznitelikler),batch_size):
            x,uzunluklar=yalniz_oznitelik(oznitelikler[s:s+batch_size],ortalama,std,cihaz)
            en_iyi=model(x,uzunluklar).argmax(-1).cpu()          # [T, B]
            for b,uzunluk in enumerate(model.cikis_uzunluklari(uzunluklar).tolist()):
                sonuc.append(coz(en_iyi[:uzunluk,b].tolist()))
    return sonuc

def dogrulama_kaybi(model, ogeler, ortalama, std, cihaz, olcut, batch_size=16):
    import torch
    model.eval(); toplam=0.0; n=0
    with torch.no_grad():
        for s in range(0,len(ogeler),batch_size):
            x,boylar,y,y_uzunluklar=batch_olustur(ogeler[s:s+batch_size],ortalama,std,cihaz,carpan=model.carpan)
            toplam+=float(olcut(model(x,boylar),y,model.cikis_uzunluklari(boylar),y_uzunluklar))*len(boylar); n+=len(boylar)
    return toplam/n

def egitim_egrisi_ciz(gecmis, yol, baslik=''):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    e=[h['epoch'] for h in gecmis]
    fig,ax=plt.subplots(1,2,figsize=(11,4),layout='constrained')
    ax[0].plot(e,[h['loss'] for h in gecmis],marker='o',label='eğitim')
    ax[0].plot(e,[h['val_loss'] for h in gecmis],marker='o',label='doğrulama')
    ax[0].set(xlabel='Dönem',ylabel='CTC kaybı',title='Kayıp eğrisi');ax[0].legend();ax[0].grid(alpha=.3)
    ax[1].plot(e,[100*h['wer'] for h in gecmis],marker='o',label='WER')
    ax[1].plot(e,[100*h['cer'] for h in gecmis],marker='o',label='CER')
    ax[1].set(xlabel='Dönem',ylabel='Hata oranı (%)',title='Doğrulama hata oranları');ax[1].legend();ax[1].grid(alpha=.3)
    if baslik: fig.suptitle(baslik)
    fig.savefig(yol,dpi=150);plt.close(fig)

def egit(args):
    import time
    import torch
    random.seed(args.seed); np.random.seed(args.seed); torch.manual_seed(args.seed)
    torch.set_num_threads(min(4,torch.get_num_threads()))
    satirlar=manifest(args.manifest, args.allow_unknown_speakers)
    alt_kumeler={s:[r for r in satirlar if r['split']==s] for s in ['train','val']}
    if not all(alt_kumeler.values()): raise ValueError('train ve val kayıtları gerekli')
    t0=time.time()
    # Büyük veride (D8) öznitelikler float16 saklanır, bellek yarıya iner; hesaplar float32 yapılır.
    sakla=np.float16 if args.big else np.float32
    veriler={}
    for s,rr in alt_kumeler.items():
        veriler[s]=[]
        for i,r in enumerate(rr,1):
            veriler[s].append((logmel(ses_oku(r['file']),args.mels,args.hop).astype(sakla),r['text']))
            if i%5000==0: print(f'{s}: {i}/{len(rr)} öznitelik hazır',flush=True)
    oznitelik_suresi=time.time()-t0
    # Ortalama/standart sapma artımlı hesaplanır (tüm çerçeveleri tek dizide birleştirmeden).
    toplam=np.zeros(args.mels); toplam2=np.zeros(args.mels); sayi=0
    for x,_ in veriler['train']:
        x64=x.astype(np.float64); toplam+=x64.sum(0); toplam2+=(x64*x64).sum(0); sayi+=len(x)
    ortalama=(toplam/sayi).astype(np.float32); std=np.maximum(np.sqrt(np.maximum(toplam2/sayi-ortalama.astype(np.float64)**2,0)),1e-5).astype(np.float32)
    cihaz='cuda' if torch.cuda.is_available() else 'cpu'
    model=model_olustur(args.mels, not args.no_cnn, args.big).to(cihaz); opt=torch.optim.Adam(model.parameters(),lr=args.lr)
    scheduler=torch.optim.lr_scheduler.ReduceLROnPlateau(opt,mode='min',factor=0.5,patience=2) if args.sched else None
    atilan=0
    for s in veriler:
        tutulan=[(x,t) for x,t in veriler[s] if ctc_sigar_mi(len(x),t,model.carpan)]
        atilan+=len(veriler[s])-len(tutulan); veriler[s]=tutulan
    if atilan: print(f'Uyarı: CTC uzunluk koşulunu sağlamayan {atilan} kayıt çıkarıldı',flush=True)
    olcut=torch.nn.CTCLoss(blank=0,zero_infinity=False)
    _TUTULANLAR.extend([model,opt,scheduler,olcut])
    rng=np.random.default_rng(args.seed) if args.specaug else None
    cikti=Path(args.out);cikti.mkdir(parents=True,exist_ok=True)
    gecmis=[]; en_iyi=(float('inf'),float('inf')); iyilesmeyen=0; t_egitim=time.time()
    print(f'Cihaz: {cihaz} | parametre: {parametre_say(model):,} | eğitim: {len(veriler["train"])} | doğrulama: {len(veriler["val"])}',flush=True)
    for epoch in range(1,args.epochs+1):
        t_donem=time.time(); model.train(); random.shuffle(veriler['train']); kayiplar=[]
        for baslangic in range(0,len(veriler['train']),args.batch):
            x,boylar,y,y_uzunluklar=batch_olustur(veriler['train'][baslangic:baslangic+args.batch],ortalama,std,cihaz,rng,model.carpan)
            opt.zero_grad(); kayip=olcut(model(x,boylar),y,model.cikis_uzunluklari(boylar),y_uzunluklar)
            if not torch.isfinite(kayip): raise ValueError('CTC kaybı sonlu değil')
            kayip.backward(); torch.nn.utils.clip_grad_norm_(model.parameters(),5);opt.step();kayiplar.append(float(kayip.detach()))
        tahmin=tahmin_et(model,veriler['val'],ortalama,std,cihaz)
        puan=olcumler([t for _,t in veriler['val']],tahmin)
        dkayip=dogrulama_kaybi(model,veriler['val'],ortalama,std,cihaz,olcut)
        if scheduler: scheduler.step(puan['cer'])
        satir={'epoch':epoch,'loss':float(np.mean(kayiplar)),'val_loss':dkayip,**puan,'lr':opt.param_groups[0]['lr'],'seconds':round(time.time()-t_donem,1),
               'example_ref':normallestir(veriler['val'][0][1]),'example_hyp':tahmin[0]}
        gecmis.append(satir);print({k:(round(v,4) if isinstance(v,float) else v) for k,v in satir.items()},flush=True)
        # CTC ilk dönemlerde çoğu zaman yalnız boş sembol üretir (CER=1). Bu platoda doğrulama kaybı eşitliği bozar.
        anahtar=(round(puan['cer'],6),dkayip)
        if anahtar<en_iyi:
            en_iyi=anahtar;iyilesmeyen=0
            torch.save({'state':model.state_dict(),'mean':ortalama.tolist(),'std':std.tolist(),'mels':args.mels,'hop':args.hop,
                        'cnn':not args.no_cnn,'big':args.big,'vocab':VOCAB,'seed':args.seed,'epoch':epoch},cikti/'best.pt')
        else: iyilesmeyen+=1
        (cikti/'history.json').write_text(json.dumps(gecmis,indent=2,ensure_ascii=False),encoding='utf-8')
        if epoch>=args.min_epochs and iyilesmeyen>=args.patience: print('Erken durdurma',flush=True);break
    mimari_adi='Büyük CNN-BiLSTM' if args.big else ('CNN-BiLSTM' if not args.no_cnn else 'BiLSTM')
    egitim_egrisi_ciz(gecmis,cikti/'egitim_egrisi.png',f'{cikti.name}: {args.mels} Mel, {args.hop/16:.0f} ms adım, {mimari_adi}-CTC')
    en_iyi_satir=min(gecmis,key=lambda h:(round(h['cer'],6),h['val_loss']))
    calistir={'torch':str(torch.__version__),'numpy':np.__version__,'device':cihaz,
              'gpu':torch.cuda.get_device_name(0) if cihaz=='cuda' else None,
              'train':len(veriler['train']),'val':len(veriler['val']),
              'train_minutes':round(sum(len(x) for x,_ in veriler['train'])*args.hop/SR/60,2),
              'parameters':parametre_say(model),'mels':args.mels,'hop':args.hop,'cnn':not args.no_cnn,'big':args.big,'sched':args.sched,'dropped':atilan,'specaug':args.specaug,
              'lr':args.lr,'batch':args.batch,'seed':args.seed,'epochs_run':len(gecmis),'best_epoch':en_iyi_satir['epoch'],
              'best_val_wer':en_iyi_satir['wer'],'best_val_cer':en_iyi_satir['cer'],
              'feature_seconds':round(oznitelik_suresi,1),'train_seconds':round(time.time()-t_egitim,1),
              'allow_unknown_speakers':args.allow_unknown_speakers,
              'manifest_sha256':hashlib.sha256(Path(args.manifest).read_bytes()).hexdigest()}
    (cikti/'run.json').write_text(json.dumps(calistir,indent=2),encoding='utf-8');print(calistir)

def model_yukle(yol):
    import torch
    ck=torch.load(yol,map_location='cpu',weights_only=True)
    if ck['vocab']!=VOCAB: raise ValueError('Sözlük uyumsuz')
    model=model_olustur(ck['mels'],ck.get('cnn',True),ck.get('big',False));model.load_state_dict(ck['state']);model.eval()
    _TUTULANLAR.append(model)
    return model,ck

def degerlendir(args):
    import time
    import torch
    torch.set_num_threads(min(4,torch.get_num_threads()))
    model,ck=model_yukle(args.model)
    szl=Sozluk.yukle(args.lexicon) if args.lexicon else None
    cihaz='cuda' if torch.cuda.is_available() else 'cpu'; model.to(cihaz)
    ortalama,std=np.array(ck['mean'],dtype=np.float32),np.array(ck['std'],dtype=np.float32)
    satirlar=[r for r in manifest(args.manifest, args.allow_unknown_speakers) if r['split']==args.split]
    if not satirlar:raise ValueError('Seçilen test bölmesi boş')
    ses_verisi=[ses_oku(r['file']) for r in satirlar]; referanslar=[r['text'] for r in satirlar]
    sonuclar=[];tohum_basina=[]
    kosul_listesi=[(None,None)]+[(snr,seed) for snr in args.snr for seed in args.seeds]
    for snr,seed in kosul_listesi:
        t0=time.time()
        ogeler=[]
        for i,y in enumerate(ses_verisi):
            if snr is not None:y=gurultu_ekle(y,snr,seed*100000+i)
            ogeler.append(logmel(y,ck['mels'],ck['hop']))
        tahminler=tahmin_et(model,ogeler,ortalama,std,cihaz)
        gecen=time.time()-t0
        kosul_adi='temiz' if snr is None else f'{snr}dB'
        girdi={'condition':kosul_adi,'seed':seed,**olcumler(referanslar,tahminler),'rtf':gecen/(sum(len(y) for y in ses_verisi)/SR)}
        duzeltilmis=[szl(h) for h in tahminler] if szl else None
        if szl:
            m2=olcumler(referanslar,duzeltilmis); girdi['wer_lex']=m2['wer']; girdi['cer_lex']=m2['cer']
        tohum_basina.append(girdi)
        for k,(r,tahmin) in enumerate(zip(satirlar,tahminler)):
            satir={'path':r['path'],'reference':normallestir(r['text']),'hypothesis':tahmin,'condition':kosul_adi,'seed':seed,**olcumler([r['text']],[tahmin])}
            if szl:
                m3=olcumler([r['text']],[duzeltilmis[k]]); satir.update({'hypothesis_lex':duzeltilmis[k],'wer_lex':m3['wer'],'cer_lex':m3['cer']})
            sonuclar.append(satir)
    ozet_tablosu=[]
    for kosul_adi in dict.fromkeys(p['condition'] for p in tohum_basina):
        ps=[p for p in tohum_basina if p['condition']==kosul_adi]
        ozet_tablosu.append({'condition':kosul_adi,'n_seeds':len(ps) if ps[0]['seed'] is not None else 0,
                             'wer':float(np.mean([p['wer'] for p in ps])),'wer_std':float(np.std([p['wer'] for p in ps])),
                             'cer':float(np.mean([p['cer'] for p in ps])),'cer_std':float(np.std([p['cer'] for p in ps])),
                             'rtf':float(np.mean([p['rtf'] for p in ps])),
                             **({'wer_lex':float(np.mean([p['wer_lex'] for p in ps])),'cer_lex':float(np.mean([p['cer_lex'] for p in ps]))} if szl else {})})
    cikti=Path(args.out);cikti.mkdir(parents=True,exist_ok=True)
    with (cikti/'predictions.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(sonuclar[0]));w.writeheader();w.writerows(sonuclar)
    (cikti/'metrics.json').write_text(json.dumps({'manifest':str(args.manifest),'split':args.split,'n':len(satirlar),
        'audio_minutes':sum(len(y) for y in ses_verisi)/SR/60,'summary':ozet_tablosu,'per_seed':tohum_basina},indent=2),encoding='utf-8')
    for s in ozet_tablosu:
        ek=f"   | sözlükle: WER %{100*s['wer_lex']:.1f}  CER %{100*s['cer_lex']:.1f}" if szl else ''
        print(f"{s['condition']:>6}: WER %{100*s['wer']:.1f} (±{100*s['wer_std']:.1f})  CER %{100*s['cer']:.1f} (±{100*s['cer_std']:.1f}){ek}")

# WAV değilse veya 16 kHz değilse FFmpeg ile 16 kHz tek kanala çevirir (orijinal dosya değişmez)
def sesi_yukle(yol):
    try:
        return ses_oku(yol)
    except (ValueError, wave.Error, EOFError):
        import subprocess, tempfile
        with tempfile.TemporaryDirectory() as d:
            gecici=Path(d)/'a.wav'
            subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-i',str(yol),'-ac','1','-ar',str(SR),'-c:a','pcm_s16le',str(gecici)],check=True)
            return ses_oku(gecici)

def ses_kaydet(saniye, yol):
    try:
        import sounddevice as sd
    except ImportError:
        raise SystemExit('Mikrofon kaydı için: pip install sounddevice')
    print(f'{saniye} saniye kayıt başlıyor... konuşun',flush=True)
    y=sd.rec(int(saniye*SR),samplerate=SR,channels=1,dtype='float32');sd.wait()
    ses_yaz(yol,y[:,0]);print(f'Kaydedildi: {yol}')
    return ses_oku(yol)

# Canlı demo
def cevir(args):
    import torch
    model,ck=model_yukle(args.model)
    cikti=Path(args.out);cikti.mkdir(parents=True,exist_ok=True)
    y=ses_kaydet(args.record,cikti/'kayit.wav') if args.record else sesi_yukle(args.audio)
    x=logmel(y,ck['mels'],ck['hop'])
    yazi=tahmin_et(model,[x],np.array(ck['mean'],dtype=np.float32),np.array(ck['std'],dtype=np.float32),'cpu')[0]
    ham=yazi
    if args.lexicon: yazi=Sozluk.yukle(args.lexicon)(ham)
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig,ax=plt.subplots(2,1,figsize=(11,6),layout='constrained')
    ax[0].plot(np.arange(len(y))/SR,y,lw=.6);ax[0].set(title='Dalga biçimi',xlabel='Zaman (s)',ylabel='Genlik')
    adim_sn=ck['hop']/SR
    im=ax[1].imshow(x.T,origin='lower',aspect='auto',extent=[0,len(x)*adim_sn,0,ck['mels']])
    ax[1].set(title=f'Log-Mel ({ck["mels"]} bant)   Tahmin: "{yazi}"',xlabel='Zaman (s)',ylabel='Mel bandı');fig.colorbar(im,ax=ax[1],label='dB')
    fig.savefig(cikti/'demo.png',dpi=150);plt.close(fig)
    (cikti/'tahmin.txt').write_text(yazi+'\n',encoding='utf-8')
    if args.lexicon: print(f'\nModel çıktısı : {ham}')
    print(f'\nTAHMİN: {yazi}')
    if args.reference:
        m=olcumler([args.reference],[yazi]);print(f"Referans: {normallestir(args.reference)}\nWER %{100*m['wer']:.1f}  CER %{100*m['cer']:.1f}")

def analiz_et(args):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    y=sesi_yukle(args.audio);cikti=Path(args.out);cikti.mkdir(parents=True,exist_ok=True)
    fig,ax=plt.subplots(3,1,figsize=(11,8),layout='constrained')
    ax[0].plot(np.arange(len(y))/SR,y);ax[0].set(title='Dalga biçimi',xlabel='Zaman (s)',ylabel='Genlik')
    for a,m in zip(ax[1:],[40,80]):
        x=logmel(y,m);np.save(cikti/f'logmel_{m}.npy',x)
        im=a.imshow(x.T,origin='lower',aspect='auto',extent=[0,(len(x)-1)*.01,0,m]);a.set(title=f'{m} Mel bandı',xlabel='Çerçeve başlangıcı (s)',ylabel='Mel bant indeksi');fig.colorbar(im,ax=a,label='dB (ref güç 1)')
    fig.savefig(cikti/'ses_analizi.png',dpi=160);plt.close(fig)
    (cikti/'audio_info.json').write_text(json.dumps({'seconds':len(y)/SR,'sample_rate':SR,'peak':float(np.max(abs(y))),'rms':float(np.sqrt(np.mean(y*y)))},indent=2),encoding='utf-8')

def sozluk_olustur(args):
    szl=Sozluk.manifestten(args.manifest); szl.kaydet(args.out)
    print(f'{len(szl.sayilar)} kelimelik sözlük (yalnız eğitim metinleri): {args.out}')

def ana():
    parser=argparse.ArgumentParser(description=__doc__);sub=parser.add_subparsers(dest='command',required=True)
    p=sub.add_parser('analyze',help='dalga biçimi ve 40/80 Mel görüntüsü');p.add_argument('audio');p.add_argument('--out',default='results/analysis');p.set_defaults(func=analiz_et)
    p=sub.add_parser('train',help='CNN-BiLSTM-CTC eğitimi');p.add_argument('manifest');p.add_argument('--out',default='results/model')
    p.add_argument('--epochs',type=int,default=40);p.add_argument('--min-epochs',type=int,default=15);p.add_argument('--patience',type=int,default=5)
    p.add_argument('--batch',type=int,default=8);p.add_argument('--lr',type=float,default=1e-3);p.add_argument('--seed',type=int,default=42)
    p.add_argument('--mels',type=int,choices=[40,80],default=80);p.add_argument('--hop',type=int,choices=[160,320],default=160)
    p.add_argument('--no-cnn',action='store_true',help='D5: CNN katmanları olmadan BiLSTM-CTC')
    p.add_argument('--specaug',action='store_true',help='eğitim örneklerine zaman/frekans maskeleme')
    p.add_argument('--big',action='store_true',help='D8: büyük model (3x256 BiLSTM, dropout, zaman seyreltme)')
    p.add_argument('--sched',action='store_true',help='doğrulama CER iyileşmezse öğrenme oranını yarıya indir');p.set_defaults(func=egit)
    p=sub.add_parser('evaluate',help='temiz + 20/10/0 dB gürültüde WER/CER');p.add_argument('manifest');p.add_argument('model')
    p.add_argument('--split',choices=['val','test','personal'],default='test');p.add_argument('--out',default='results/evaluation')
    p.add_argument('--snr',type=float,nargs='*',default=[20,10,0]);p.add_argument('--seeds',type=int,nargs='+',default=[42,43,44]);p.set_defaults(func=degerlendir)
    p=sub.add_parser('transcribe',help='canlı demo: ses dosyası veya mikrofon -> metin');p.add_argument('model');p.add_argument('audio',nargs='?')
    p.add_argument('--record',type=float,help='mikrofondan N saniye kaydet');p.add_argument('--reference',help='doğru metin (WER/CER için)')
    p.add_argument('--out',default='results/demo');p.set_defaults(func=cevir)
    p=sub.add_parser('lexicon',help='eğitim metinlerinden sözlük üret');p.add_argument('manifest');p.add_argument('--out',default='results/sozluk.txt');p.set_defaults(func=sozluk_olustur)
    for ad in ['evaluate','transcribe']:
        sub.choices[ad].add_argument('--lexicon',help='sözlük dosyası: çıktıyı en yakın sözlük kelimesine düzelt')
    for ad in ['train','evaluate']:
        sub.choices[ad].add_argument('--allow-unknown-speakers',action='store_true',help='Konuşmacı bağımsızlığı doğrulanamayan veriyi açıkça kabul et')
    args=parser.parse_args()
    if args.command=='transcribe' and not (args.audio or args.record): parser.error('ses dosyası veya --record gerekli')
    args.func(args)
    # Bazı Windows + CUDA kurulumlarında, iş bittikten sonra kütüphaneler kapanırken süreç
    # 0xC0000409 koduyla çökebiliyor. Tüm dosyalar bu noktada yazılıp kapatıldığı için
    # kapanış adımı atlanarak doğrudan ve başarılı kodla çıkılır.
    sys.stdout.flush(); sys.stderr.flush(); os._exit(0)
if __name__=='__main__':ana()
