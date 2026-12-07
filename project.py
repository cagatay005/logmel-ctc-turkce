"""Türkçe ses analizi ve CNN-BiLSTM-CTC ile konuşmadan metne dönüştürme: komut satırı arayüzü.

Komutlar:
    analyze     dalga biçimi ve 40/80 Mel görüntüsü
    train       CNN-BiLSTM-CTC eğitimi
    evaluate    temiz + 20/10/0 dB gürültüde WER/CER
    transcribe  canlı demo: ses dosyası veya mikrofon -> metin
    lexicon     eğitim metinlerinden düzeltme sözlüğü

Hesaplamalar logmel_ctc paketindedir. Bu dosya eski betiklerle uyum için paketin adlarını
da dışa aktarır (ör. `import project as p; p.logmel(...)`). PyTorch gerektiren adlar
yalnız kullanıldıklarında yüklenir; böylece analiz ve sözlük komutları torch olmadan çalışır.
"""
import argparse
import os
import sys

from logmel_ctc.ctc import ctc_sigar_mi, coz, en_az_cerceve
from logmel_ctc.degerlendirme import tahmin_et
from logmel_ctc.gurultu import gurultu_ekle, snr_db, spec_augment
from logmel_ctc.logmel import logmel, mel_filtre_bankasi
from logmel_ctc.metin import ALFABE, VOCAB, kodla, normallestir
from logmel_ctc.metrikler import duzenleme_uzakligi, olcumler
from logmel_ctc.ses import SR, sesi_yukle, ses_oku, ses_kaydet, ses_yaz
from logmel_ctc.sozluk import Sozluk
from logmel_ctc.veri import batch_olustur, yalniz_oznitelik, manifest

_GECIKMELI = {'model_olustur': 'model', 'parametre_say': 'model', 'model_yukle': 'model', 'Model': 'model',
              'egit': 'egitim', 'dogrulama_kaybi': 'egitim', 'egitim_egrisi_ciz': 'egitim', 'degerlendir': 'degerlendirme'}


def __getattr__(ad):
    if ad in _GECIKMELI:
        import importlib
        return getattr(importlib.import_module(f'logmel_ctc.{_GECIKMELI[ad]}'), ad)
    raise AttributeError(ad)


def _komut(modul, ad):
    def calistir(args):
        import importlib
        return getattr(importlib.import_module(f'logmel_ctc.{modul}'), ad)(args)
    return calistir


def ana():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest='command', required=True)

    p = sub.add_parser('analyze', help='dalga biçimi ve 40/80 Mel görüntüsü')
    p.add_argument('audio'); p.add_argument('--out', default='results/analysis')
    p.set_defaults(func=_komut('demo', 'analiz_et'))

    p = sub.add_parser('train', help='CNN-BiLSTM-CTC eğitimi')
    p.add_argument('manifest'); p.add_argument('--out', default='results/model')
    p.add_argument('--epochs', type=int, default=40); p.add_argument('--min-epochs', type=int, default=15)
    p.add_argument('--patience', type=int, default=5)
    p.add_argument('--batch', type=int, default=8); p.add_argument('--lr', type=float, default=1e-3)
    p.add_argument('--seed', type=int, default=42)
    p.add_argument('--mels', type=int, choices=[40, 80], default=80)
    p.add_argument('--hop', type=int, choices=[160, 320], default=160)
    p.add_argument('--no-cnn', action='store_true', help='D5: CNN katmanları olmadan BiLSTM-CTC')
    p.add_argument('--specaug', action='store_true', help='eğitim örneklerine zaman/frekans maskeleme')
    p.add_argument('--big', action='store_true', help='D8: büyük model (3x256 BiLSTM, dropout, zaman seyreltme)')
    p.add_argument('--sched', action='store_true', help='doğrulama CER iyileşmezse öğrenme oranını yarıya indir')
    p.add_argument('--noise-aug', action='store_true', help='D8/D9: eğitimde dalga biçimine rastgele SNR\'de beyaz gürültü')
    p.add_argument('--noise-prob', type=float, default=0.5, help='gürültü eklenecek eğitim örneği oranı')
    p.add_argument('--noise-snr', type=float, nargs=2, default=[0.0, 30.0], metavar=('EN_AZ', 'EN_COK'),
                   help='eğitim gürültüsünün SNR aralığı (dB)')
    p.set_defaults(func=_komut('egitim', 'egit'))

    p = sub.add_parser('evaluate', help='temiz + 20/10/0 dB gürültüde WER/CER')
    p.add_argument('manifest'); p.add_argument('model')
    p.add_argument('--split', choices=['val', 'test', 'personal'], default='test')
    p.add_argument('--out', default='results/evaluation')
    p.add_argument('--snr', type=float, nargs='*', default=[20, 10, 0])
    p.add_argument('--seeds', type=int, nargs='+', default=[42, 43, 44])
    p.set_defaults(func=_komut('degerlendirme', 'degerlendir'))

    p = sub.add_parser('transcribe', help='canlı demo: ses dosyası veya mikrofon -> metin')
    p.add_argument('model'); p.add_argument('audio', nargs='?')
    p.add_argument('--record', type=float, help='mikrofondan N saniye kaydet')
    p.add_argument('--reference', help='doğru metin (WER/CER için)')
    p.add_argument('--cumleler', help='sınırlı cümle modu: numaralı cümle listesi (ör. KAYIT_PLANI.md); çıktıyı en yakın cümleye eşler')
    p.add_argument('--out', default='results/demo')
    p.set_defaults(func=_komut('demo', 'cevir'))

    p = sub.add_parser('lexicon', help='eğitim metinlerinden sözlük üret')
    p.add_argument('manifest'); p.add_argument('--out', default='results/sozluk.txt')
    p.set_defaults(func=_komut('demo', 'sozluk_olustur'))

    for ad in ['evaluate', 'transcribe']:
        sub.choices[ad].add_argument('--lexicon', help='sözlük dosyası: çıktıyı en yakın sözlük kelimesine düzelt')
    for ad in ['train', 'evaluate']:
        sub.choices[ad].add_argument('--allow-unknown-speakers', action='store_true',
                                     help='Konuşmacı bağımsızlığı doğrulanamayan veriyi açıkça kabul et')
    args = parser.parse_args()
    if args.command == 'transcribe' and not (args.audio or args.record):
        parser.error('ses dosyası veya --record gerekli')
    args.func(args)
    # Bazı Windows + CUDA kurulumlarında, iş bittikten sonra kütüphaneler kapanırken süreç
    # 0xC0000409 koduyla çökebiliyor. Tüm dosyalar bu noktada yazılıp kapatıldığı için
    # kapanış adımı atlanarak doğrudan ve başarılı kodla çıkılır.
    sys.stdout.flush(); sys.stderr.flush(); os._exit(0)


if __name__ == '__main__':
    ana()
