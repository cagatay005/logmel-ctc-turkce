# Gürültü ve veri artırma
import numpy as np


# Ortalama güç
def sinyal_gucu(y):
    return float(np.mean(np.asarray(y, dtype=np.float64) ** 2))


# Temiz sinyal ile gürültülü sinyal arasındaki SNR (dB)
def snr_db(temiz, gurultulu):
    gurultu_sinyali = np.asarray(gurultulu, dtype=np.float64) - temiz
    return 10 * np.log10(sinyal_gucu(temiz) / sinyal_gucu(gurultu_sinyali))


# y'ye snr dB'de beyaz gürültü ekler
def gurultu_ekle(y, snr, seed=42):
    rng = np.random.default_rng(seed)
    gurultu_sinyali = rng.normal(size=len(y))
    gurultu_sinyali *= np.sqrt(np.mean(y * y) / (10 ** (snr / 10) * np.mean(gurultu_sinyali * gurultu_sinyali)))
    return (y + gurultu_sinyali).astype(np.float32)


# Normalleştirilmiş [zaman, Mel] matriste 2 frekans ve 2 zaman maskesi
def spec_augment(x, rng):
    x = x.copy(); T, M = x.shape
    for _ in range(2):
        f = int(rng.integers(0, M // 8 + 1)); f0 = int(rng.integers(0, M - f + 1)); x[:, f0:f0 + f] = 0
    for _ in range(2):
        t = int(rng.integers(0, min(40, T // 10) + 1)); t0 = int(rng.integers(0, T - t + 1)); x[t0:t0 + t, :] = 0
    return x
