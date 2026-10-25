# Yerel doğrulama

- Python 3.13, PyTorch 2.14.0+cu126, NumPy 2.5.2, Matplotlib 3.11.1, pytest 8.4.2 kullanıldı.
- Sentetik sinüs sinyalleriyle bir eğitim dönemi tamamlandı; sonlu CTC kaybı ve geri yayılım doğrulandı.
- Model dosyası yeniden yüklenerek temiz ve 20/10/0 dB koşullarında değerlendirme hattı çalıştırıldı.
- 40/80 Mel görselleri üretildi ve görsel olarak kontrol edildi.
- Bu kontroller gerçek konuşma tanıma başarımını ölçmez. Gerçek konuşma verisiyle model henüz eğitilmedi.
- Colab notebook'u oluşturuldu; Colab üzerinde henüz çalıştırılmadı.

## Sürüm 2 (25 Ekim 2026)
- Bu sürüm PyTorch'un kurulamadığı bir ortamda yazıldı. Torch gerektirmeyen kısımlar (log-Mel, SpecAugment, manifest, kayıt hazırlama betiği, deney özeti) burada çalıştırılarak denetlendi.
- Model/eğitim kodu kullanıcının bilgisayarında `smoke_test.py` ile denetlenecektir; bu test geçmeden uzun eğitime başlanmamalıdır.
