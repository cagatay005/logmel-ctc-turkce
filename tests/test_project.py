import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
import torch
import project as p

def test_turkce_ve_ctc():
 assert p.normallestir('İYİ IŞIK!')=='iyi ışık'
 a=p.VOCAB.index('a')
 assert p.coz([a,a,0,a])=='aa'
 assert p.olcumler(['bir iki'],['bir üç'])['wer']==.5
 assert p.olcumler(['a'],['a a a'])['wer']==2

def test_spektrum_ve_gurultu():
 y=np.sin(2*np.pi*1000*np.arange(16000)/16000).astype(np.float32)
 x=p.logmel(y)
 assert x.shape==(98,80) and np.isfinite(x).all()
 merkezler=700*(10**(np.linspace(0,2595*np.log10(1+8000/700),82)/2595)-1)[1:-1]
 assert abs(merkezler[x.mean(0).argmax()]-1000)<100
 z=p.gurultu_ekle(y,10)-y
 assert abs(10*np.log10(np.mean(y*y)/np.mean(z*z))-10)<1e-4

def test_model_dolgu_ve_geri_yayilim():
 torch.manual_seed(42);torch.set_num_threads(2)
 m=p.model_olustur();m.eval()
 x=torch.randn(2,35,80);uzunluklar=torch.tensor([21,35])
 birlikte=m(x,uzunluklar)
 tek_basina=m(x[:1,:21],uzunluklar[:1])
 assert torch.allclose(birlikte[:21,:1],tek_basina,atol=1e-5)
 kayip=torch.nn.CTCLoss()(birlikte,torch.tensor([2,2,3]),uzunluklar,torch.tensor([2,1]))
 assert torch.isfinite(kayip)
 kayip.backward()
 assert m.head.weight.grad.abs().sum()>0

def test_manifest_sizintisi(tmp_path):
 y=np.sin(2*np.pi*440*np.arange(16000)/16000)*.1
 p.ses_yaz(tmp_path/'a.wav',y)
 f=tmp_path/'m.csv'
 f.write_text('path,text,speaker,split\na.wav,merhaba,s1,train\na.wav,merhaba,s2,val\n',encoding='utf-8')
 import pytest
 with pytest.raises(ValueError,match='ortak'):p.manifest(f)


def test_bilinmeyen_konusmaci_acik_secenek_ister(tmp_path):
 y=np.sin(2*np.pi*440*np.arange(16000)/16000)*.1
 p.ses_yaz(tmp_path/'u.wav',y)
 f=tmp_path/'unknown.csv'
 f.write_text('path,text,speaker,split\nu.wav,merhaba,unknown,train\n',encoding='utf-8')
 import pytest
 with pytest.raises(ValueError,match='kimliği eksik'):p.manifest(f)
 assert len(p.manifest(f,bilinmeyen_konusmaci_kabul=True))==1


def test_yalniz_bilstm_model_ve_toplu_tahmin():
 torch.manual_seed(0)
 for cnn in (True,False):
  m=p.model_olustur(40,cnn);m.eval()
  oznitelikler=[np.random.randn(n,40).astype(np.float32) for n in (30,55,41)]
  ortalama,std=np.zeros(40,np.float32),np.ones(40,np.float32)
  birlikte=p.tahmin_et(m,oznitelikler,ortalama,std,'cpu',batch_size=3)
  tek_basina=[p.tahmin_et(m,[f],ortalama,std,'cpu')[0] for f in oznitelikler]
  assert birlikte==tek_basina
 assert p.parametre_say(p.model_olustur(80,True))==1196511
 assert p.parametre_say(p.model_olustur(80,False))<p.parametre_say(p.model_olustur(80,True))


def test_spec_augment_boyutu_korur():
 rng=np.random.default_rng(0)
 x=np.ones((200,80),np.float32)
 y=p.spec_augment(x,rng)
 assert y.shape==x.shape and (y==0).any() and (x==1).all()


def test_sozluk_duzeltmesi():
 szl=p.Sozluk({'güzel':5,'hava':9,'bugün':7,'yaklaşıyor':3,'gözel':1})
 assert szl('bugün hva güzl yaklaşıyr')=='bugün hava güzel yaklaşıyor'
 assert szl.kelime('xq')=='xq'            # kısa kelimeye dokunulmaz
 assert szl.kelime('qqqqqqq')=='qqqqqqq'  # yakın aday yoksa aynen kalır


def test_buyuk_model_zaman_seyreltme_ve_ctc():
 torch.manual_seed(0)
 m=p.model_olustur(80,buyuk=True);m.train()
 x=torch.randn(2,35,80);uzunluklar=torch.tensor([21,35])
 cikti=m(x,uzunluklar)
 assert cikti.shape[0]==18 and m.cikis_uzunluklari(uzunluklar).tolist()==[11,18]
 kayip=torch.nn.CTCLoss()(cikti,torch.tensor([2,3,4,5]),m.cikis_uzunluklari(uzunluklar),torch.tensor([2,2]))
 assert torch.isfinite(kayip); kayip.backward()
 assert p.ctc_sigar_mi(5,'aaa',2) is False and p.ctc_sigar_mi(10,'ab',2) is True
