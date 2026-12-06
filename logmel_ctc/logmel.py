# Log-Mel spektrogramı
import numpy as np

from .ses import SR


# HTK Mel ölçeği
def hz_to_mel(f):
    return 2595 * np.log10(1 + np.asarray(f, dtype=np.float64) / 700)


def mel_to_hz(m):
    return 700 * (10 ** (np.asarray(m, dtype=np.float64) / 2595) - 1)


# [N] sinyali [çerçeve, win] matrise böler
def cercevele(y, win=400, hop=160):
    y = np.asarray(y, dtype=np.float32)
    if y.ndim != 1 or len(y) < win or not np.isfinite(y).all():
        raise ValueError(f'En az {win} örnekli, sonlu, tek kanallı sinyal gerekli')
    return np.lib.stride_tricks.sliding_window_view(y, win)[::hop]


# Periyodik Hann penceresi
def periyodik_hann(n):
    return np.hanning(n + 1)[:-1]


# Pencerelenmiş çerçevelerin güç spektrumu |FFT|^2, boyut [çerçeve, n_fft/2 + 1]
def guc_spektrumu(cerceveler, n_fft=512, pencere=None):
    if pencere is None:
        pencere = periyodik_hann(cerceveler.shape[1])
    if cerceveler.shape[1] > n_fft:
        raise ValueError('Pencere boyu FFT boyunu aşamaz')
    return np.abs(np.fft.rfft(cerceveler * pencere, n=n_fft)) ** 2


# [n_mels, n_fft/2 + 1] üçgen filtreler
def mel_filtre_bankasi(n_mels=80, n_fft=512, sr=SR, fmin=0.0, fmax=None):
    fmax = sr / 2 if fmax is None else fmax
    hz = mel_to_hz(np.linspace(hz_to_mel(fmin), hz_to_mel(fmax), n_mels + 2))
    frekans = np.fft.rfftfreq(n_fft, 1 / sr)
    yukari = (frekans[None, :] - hz[:-2, None]) / (hz[1:-1, None] - hz[:-2, None])
    asagi = (hz[2:, None] - frekans[None, :]) / (hz[2:, None] - hz[1:-1, None])
    return np.maximum(0, np.minimum(yukari, asagi))


# Mel filtrelerinin merkez frekansları (Hz)
def mel_merkezleri(n_mels=80, sr=SR, fmin=0.0, fmax=None):
    fmax = sr / 2 if fmax is None else fmax
    return mel_to_hz(np.linspace(hz_to_mel(fmin), hz_to_mel(fmax), n_mels + 2))[1:-1]


# Gücü dB'ye çevirir: 10 log10(max(e, alt_sinir))
def guc_db(e, alt_sinir=1e-10):
    return 10 * np.log10(np.maximum(e, alt_sinir))


# Sinyalden [zaman, Mel] boyutunda float32 log-Mel matrisi
def logmel(y, n_mels=80, hop=160, win=400, n_fft=512, fmin=0.0, fmax=None):
    cerceveler = cercevele(y, win, hop)
    guc = guc_spektrumu(cerceveler, n_fft)
    filtreler = mel_filtre_bankasi(n_mels, n_fft, SR, fmin, fmax)
    return guc_db(guc @ filtreler.T).astype(np.float32)
