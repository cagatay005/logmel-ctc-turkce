# Log-Mel adımlarının testleri (PyTorch gerektirmez)
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import pytest

from logmel_ctc import logmel as L
from logmel_ctc.ses import SR


# Sürüm 1–3'teki tek parça uygulama
def referans_logmel(y, n_mels=80, hop=160):
    cerceveler = np.lib.stride_tricks.sliding_window_view(np.asarray(y, dtype=np.float32), 400)[::hop]
    guc = np.abs(np.fft.rfft(cerceveler * np.hanning(401)[:-1], n=512)) ** 2
    hz = 700 * (10 ** (np.linspace(0, 2595 * np.log10(1 + 8000 / 700), n_mels + 2) / 2595) - 1)
    frekans = np.fft.rfftfreq(512, 1 / SR)
    yukari = (frekans[None, :] - hz[:-2, None]) / (hz[1:-1, None] - hz[:-2, None])
    asagi = (hz[2:, None] - frekans[None, :]) / (hz[2:, None] - hz[1:-1, None])
    filtreler = np.maximum(0, np.minimum(yukari, asagi))
    return (10 * np.log10(np.maximum(guc @ filtreler.T, 1e-10))).astype(np.float32)


@pytest.mark.parametrize('n_mels,hop', [(80, 160), (40, 160), (80, 320), (40, 320)])
def test_onceki_surumle_ayni(n_mels, hop):
    y = np.random.default_rng(0).normal(size=20000).astype(np.float32) * 0.1
    assert np.array_equal(L.logmel(y, n_mels, hop), referans_logmel(y, n_mels, hop))


def test_eksik_son_cerceve_atilir():
    # N örnek, pencere W, adım H: tam çerçeve sayısı floor((N - W) / H) + 1
    for n in (400, 401, 559, 560, 16000):
        assert L.cercevele(np.ones(n), 400, 160).shape == ((n - 400) // 160 + 1, 400)
    with pytest.raises(ValueError):
        L.cercevele(np.ones(399))


def test_periyodik_hann():
    w = L.periyodik_hann(400)
    assert w[0] == 0 and abs(w[200] - 1) < 1e-12 and len(w) == 400
    assert np.allclose(w, 0.5 - 0.5 * np.cos(2 * np.pi * np.arange(400) / 400))


def test_mel_olcegi_gidis_donus_ve_bilinen_deger():
    f = np.array([0, 100, 1000, 4000, 8000])
    assert np.allclose(L.mel_to_hz(L.hz_to_mel(f)), f)
    assert abs(L.hz_to_mel(1000) - 1000) < 0.1   # HTK ölçeğinde 1000 Hz ≈ 1000 Mel


def test_filtre_bankasi_boyut_tepe_ve_sira():
    for n in (40, 64, 80):
        filtreler = L.mel_filtre_bankasi(n)
        assert filtreler.shape == (n, 257) and filtreler.min() >= 0 and filtreler.max() <= 1
        assert (filtreler.sum(1) > 0).all()                        # boş filtre yok
        assert np.all(np.diff(filtreler.argmax(1)) >= 0)           # merkezler artan sırada
    c = L.mel_merkezleri(80)
    assert np.all(np.diff(c) > 0) and np.all(np.diff(np.diff(c)) > 0)   # yüksek frekansta aralık genişler


# 512 FFT'de kutu aralığı 16000/512 = 31,25 Hz
def test_dusuk_frekans_filtreleri_ve_fft_cozunurlugu():
    tekli = lambda n, nfft: int(((L.mel_filtre_bankasi(n, nfft) > 0).sum(1) <= 1).sum())
    bos = lambda n, nfft: int((L.mel_filtre_bankasi(n, nfft).sum(1) == 0).sum())
    assert tekli(40, 512) == 0 and tekli(80, 512) == 3
    assert bos(128, 512) == 1 and bos(128, 1024) == 0 and tekli(80, 1024) == 0


def test_sinus_enerjisi_dogru_banda_duser():
    t = np.arange(SR) / SR
    for f0 in (300, 1000, 3000):
        x = L.logmel(np.sin(2 * np.pi * f0 * t).astype(np.float32))
        assert abs(L.mel_merkezleri(80)[x.mean(0).argmax()] - f0) < 0.12 * f0


def test_parseval_guc_spektrumu():
    # Tek taraflı spektrumdan iki taraflı enerji: sum|x|^2 = (1/N) * sum|X|^2
    cerceve = np.random.default_rng(1).normal(size=(1, 512))
    p = L.guc_spektrumu(cerceve, 512, pencere=np.ones(512))[0]
    iki_yonlu = p[0] + p[-1] + 2 * p[1:-1].sum()
    assert np.isclose(iki_yonlu / 512, (cerceve ** 2).sum())


def test_db_alt_siniri_ve_ozel_parametreler():
    assert L.guc_db(np.array([0.0, 1.0, 10.0])).tolist() == [-100.0, 0.0, 10.0]
    y = np.random.default_rng(2).normal(size=16000).astype(np.float32)
    assert L.logmel(y, n_mels=64, hop=160, win=640, n_fft=1024).shape == ((16000 - 640) // 160 + 1, 64)
    with pytest.raises(ValueError):
        L.logmel(y, win=800, n_fft=512)
