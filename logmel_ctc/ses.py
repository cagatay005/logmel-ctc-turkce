# Ses giriş/çıkışı
import wave
from pathlib import Path

import numpy as np

SR = 16000


# 16 kHz PCM16 WAV okur, [-1, 1) aralığında float32 döndürür
def ses_oku(yol):
    with wave.open(str(yol), 'rb') as f:
        if f.getsampwidth() != 2 or f.getframerate() != SR:
            raise ValueError('16 kHz, 16-bit PCM WAV gerekli. Ses dönüştürme yönergesine bakın.')
        kanallar = f.getnchannels()
        y = np.frombuffer(f.readframes(f.getnframes()), dtype='<i2').astype(np.float32) / 32768
    y = y.reshape(-1, kanallar).mean(axis=1)
    if len(y) < 400 or not np.isfinite(y).all() or np.max(np.abs(y)) < 1e-7:
        raise ValueError('Kayıt çok kısa, sessiz veya geçersiz')
    return y


# float sinyali 16 kHz PCM16 WAV olarak yazar (taşan örnekler kırpılır)
def ses_yaz(yol, y):
    Path(yol).parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(yol), 'wb') as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR)
        f.writeframes((np.clip(y, -1, 1) * 32767).astype('<i2').tobytes())


# WAV değilse veya 16 kHz değilse FFmpeg ile 16 kHz tek kanala çevirir (orijinal dosya değişmez)
def sesi_yukle(yol):
    try:
        return ses_oku(yol)
    except (ValueError, wave.Error, EOFError):
        import subprocess
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            gecici = Path(d) / 'a.wav'
            subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', str(yol), '-ac', '1', '-ar', str(SR),
                            '-c:a', 'pcm_s16le', str(gecici)], check=True)
            return ses_oku(gecici)


# Mikrofondan belirtilen süre kayıt alır, WAV olarak kaydeder ve sinyali döndürür
def ses_kaydet(saniye, yol):
    try:
        import sounddevice as sd
    except ImportError:
        raise SystemExit('Mikrofon kaydı için: pip install sounddevice')
    print(f'{saniye} saniye kayıt başlıyor... konuşun', flush=True)
    y = sd.rec(int(saniye * SR), samplerate=SR, channels=1, dtype='float32'); sd.wait()
    ses_yaz(yol, y[:, 0]); print(f'Kaydedildi: {yol}')
    return ses_oku(yol)
