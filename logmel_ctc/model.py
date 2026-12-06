# CNN-BiLSTM-CTC akustik modeli
import torch
from torch import nn

from .metin import VOCAB

# Windows + CUDA'da büyük LSTM nesneleri silinirken süreç çökebiliyor; nesneler çıkışa kadar burada tutulur.
_TUTULANLAR = []


# Katman adları (cnn, rnn, drop, head) kayıtlı modellerle (best.pt) uyum için değiştirilmedi
class Model(nn.Module):
    def __init__(self, n_mels=80, cnn=True, buyuk=False):
        super().__init__()
        self.cnn_kullan = cnn or buyuk
        self.carpan = 2 if buyuk else 1
        if buyuk:
            # Girdi düzeni [1, 1, Mel, zaman]: stride (1,2) yalnız zamanı yarıya indirir.
            self.cnn = nn.Sequential(nn.Conv2d(1, 32, 3, padding=1), nn.ReLU(), nn.MaxPool2d((2, 1)),
                                     nn.Conv2d(32, 32, 3, stride=(1, 2), padding=1), nn.ReLU(), nn.MaxPool2d((2, 1)))
            self.rnn = nn.LSTM(32 * (n_mels // 4), 256, num_layers=3, dropout=0.3, batch_first=True, bidirectional=True)
            self.drop = nn.Dropout(0.3)
            self.head = nn.Linear(512, len(VOCAB))
        else:
            if cnn:
                self.cnn = nn.Sequential(nn.Conv2d(1, 16, 3, padding=1), nn.ReLU(), nn.MaxPool2d((2, 1)),
                                         nn.Conv2d(16, 32, 3, padding=1), nn.ReLU(), nn.MaxPool2d((2, 1)))
            oznitelik_boyutu = 32 * (n_mels // 4) if cnn else n_mels
            self.rnn = nn.LSTM(oznitelik_boyutu, 128, num_layers=2, batch_first=True, bidirectional=True)
            self.drop = nn.Identity()
            self.head = nn.Linear(256, len(VOCAB))

    # Girdi çerçeve sayılarından çıkış çerçeve sayıları (zaman seyreltmesi sonrası)
    def cikis_uzunluklari(self, uzunluklar):
        return (uzunluklar + self.carpan - 1) // self.carpan

    def forward(self, x, uzunluklar):
        if self.cnn_kullan:
            # Örnekleri ayrı CNN'den geçirerek dolgudan gelen sınır etkisini önle.
            diziler = []
            for i, uzunluk in enumerate(uzunluklar.tolist()):
                z = self.cnn(x[i:i + 1, :uzunluk].transpose(1, 2).unsqueeze(1))
                diziler.append(z.squeeze(0).permute(2, 0, 1).flatten(1))
            x = nn.utils.rnn.pad_sequence(diziler, batch_first=True)
        packed = nn.utils.rnn.pack_padded_sequence(x, self.cikis_uzunluklari(uzunluklar).cpu(), batch_first=True, enforce_sorted=False)
        packed, _ = self.rnn(packed)
        y, _ = nn.utils.rnn.pad_packed_sequence(packed, batch_first=True)
        return self.head(self.drop(y)).log_softmax(-1).transpose(0, 1)


def model_olustur(n_mels=80, cnn=True, buyuk=False):
    return Model(n_mels, cnn, buyuk)


def parametre_say(model):
    return sum(p.numel() for p in model.parameters())


# best.pt dosyasından modeli ve ayarlarını (mean, std, mels, hop, ...) yükler
def model_yukle(yol):
    ck = torch.load(yol, map_location='cpu', weights_only=True)
    if ck['vocab'] != VOCAB:
        raise ValueError('Sözlük uyumsuz')
    model = model_olustur(ck['mels'], ck.get('cnn', True), ck.get('big', False))
    model.load_state_dict(ck['state']); model.eval()
    _TUTULANLAR.append(model)
    return model, ck
