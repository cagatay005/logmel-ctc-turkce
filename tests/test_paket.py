# Paket yapısı ve PyTorch gerektirmeyen modüllerin testleri
import os
import subprocess
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK))
import numpy as np

import project as p
from logmel_ctc import ctc, gurultu, metin, metrikler, ses, sozluk


def test_project_paket_adlarini_disa_aktarir():
    assert p.logmel.__module__ == 'logmel_ctc.logmel'
    assert p.normallestir is metin.normallestir and p.olcumler is metrikler.olcumler
    assert p.coz is ctc.coz and p.Sozluk is sozluk.Sozluk and p.ses_oku is ses.ses_oku


def test_vocab_ve_kodlama():
    assert len(metin.VOCAB) == 31 and metin.VOCAB[metin.BOS_SEMBOL] == '<blank>'
    assert metin.kodla('Iğdır') == [metin.VOCAB.index(c) for c in 'ığdır']


def test_ctc_en_az_cerceve():
    a = metin.VOCAB.index('a')
    assert ctc.en_az_cerceve([a, a, a]) == 5          # a_a_a
    assert ctc.coz([0, a, a, 0, 0, a, 0]) == 'aa'


def test_wer_cer_elle():
    m = metrikler.olcumler(['bugün hava güzel'], ['bugün hava gzel'])
    assert m['wer'] == 1 / 3 and m['cer'] == 1 / 16


def test_snr_tam_dogru():
    y = np.sin(2 * np.pi * 440 * np.arange(16000) / 16000).astype(np.float32)
    for snr in (20, 10, 0):
        assert abs(gurultu.snr_db(y, gurultu.gurultu_ekle(y, snr)) - snr) < 1e-3


def test_wav_gidis_donus(tmp_path):
    y = (0.3 * np.sin(2 * np.pi * 440 * np.arange(8000) / 16000)).astype(np.float32)
    ses.ses_yaz(tmp_path / 'a.wav', y)
    assert np.max(np.abs(ses.ses_oku(tmp_path / 'a.wav') - y)) < 1e-4


def test_cli_torch_olmadan_komutlari_listeler():
    # Windows konsolu varsayılan olarak cp1254 basar; alt sürecin UTF-8 basmasını zorla.
    ortam = {**os.environ, 'PYTHONIOENCODING': 'utf-8'}
    cikti = subprocess.run([sys.executable, 'project.py', '--help'], cwd=KOK, capture_output=True, text=True,
                           encoding='utf-8', env=ortam)
    assert cikti.returncode == 0
    for komut in ('analyze', 'train', 'evaluate', 'transcribe', 'lexicon'):
        assert komut in cikti.stdout
