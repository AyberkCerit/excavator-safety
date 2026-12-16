from dataclasses import dataclass

import cv2
import numpy as np

import pipeline as pl


@dataclass
class HareketAyar:
    gecmis: int = 3000
    var_esik: float = 12.0
    isinma: int = 100
    renk_esik: float = 0.05
    renk_min_oran: float = 0.000013
    min_oran: float = 0.00007
    max_boy: float = 0.42
    max_en: float = 0.16
    hafiza: int = 0
    benzerlik: float = 0.7
    birikim: int = 50
    birikim_esik: float = 0.2
    guclu_renk: float = 0.15
    guclu_min_oran: float = 0.000005


@dataclass
class Aday:
    kutu: tuple
    hareketli: bool = True


@dataclass
class Iz:
    kutu: tuple
    yama: np.ndarray
    son: int
    gorulme: int = 1


def _dilim(kutu):
    x, y, w, h = kutu
    return np.s_[y:y + h, x:x + w]


def _ortusur(a, b):
    def icinde(a, b):
        x, y = a[0] + a[2] / 2, a[1] + a[3] / 2
        return b[0] <= x <= b[0] + b[2] and b[1] <= y <= b[1] + b[3]
    return icinde(a, b) or icinde(b, a)


def _benzer(a, b):
    return float(cv2.matchTemplate(a, b, cv2.TM_CCOEFF_NORMED)[0, 0])


def _cekirdek(en, boy, olcek):
    return np.ones((max(1, round(boy * olcek)), max(1, round(en * olcek))), np.uint8)


class HareketBulucu:
    def __init__(self, oran, ayar=None):
        self.oran = oran
        self.ayar = ayar or HareketAyar()
        self.arka = cv2.createBackgroundSubtractorMOG2(
            history=self.ayar.gecmis, varThreshold=self.ayar.var_esik, detectShadows=True)
        self.no = 0
        self.izler = []
        self.enerji = None

    def hareket_maskesi(self, yumusak):
        olcek = yumusak.shape[0] / 720
        on = np.where(self.arka.apply(yumusak) == 255, 255, 0).astype(np.uint8)
        if self.ayar.birikim:
            self.biriktir(on)
        on = cv2.morphologyEx(on, cv2.MORPH_OPEN, _cekirdek(3, 3, olcek))
        return cv2.morphologyEx(on, cv2.MORPH_CLOSE, _cekirdek(5, 9, olcek))

    def biriktir(self, on):
        if self.enerji is None:
            self.enerji = np.zeros(on.shape, np.float32)
        cv2.accumulateWeighted(on / np.float32(255), self.enerji, 1 / self.ayar.birikim)

    def kipirdayanlar(self, yumusak, adaylar):
        a = self.ayar
        maske = np.where(self.enerji >= a.birikim_esik, 255, 0).astype(np.uint8)
        maske = cv2.morphologyEx(maske, cv2.MORPH_CLOSE, _cekirdek(5, 9, maske.shape[0] / 720))
        bulunan = self.adaylar(yumusak, maske, a.guclu_renk, a.guclu_min_oran)
        return [Aday(b.kutu, False) for b in bulunan
                if not any(_ortusur(b.kutu, c.kutu) for c in adaylar)]

    def adaylar(self, yumusak, maske, renk_esik=None, renk_min_oran=None):
        a, (H, W) = self.ayar, maske.shape
        hsv = cv2.cvtColor(yumusak, cv2.COLOR_BGR2HSV)
        yelek = self.oran.ravel()[pl._hucre(hsv, self.oran.shape)] >= (renk_esik or a.renk_esik)
        n, etiket, ist, _ = cv2.connectedComponentsWithStats(maske, connectivity=8)
        renkli = np.bincount(etiket[yelek], minlength=n)
        sonuc = []
        for i in range(1, n):
            x, y, w, h, alan = (int(v) for v in ist[i])
            if alan < a.min_oran * H * W or h > a.max_boy * H or w > a.max_en * W:
                continue
            if renkli[i] >= (renk_min_oran or a.renk_min_oran) * H * W:
                sonuc.append(Aday((x, y, w, h)))
        return sonuc

    def isle(self, bgr):
        yumusak = cv2.GaussianBlur(pl.bgr_yap(bgr), (5, 5), 0)
        maske = self.hareket_maskesi(yumusak)
        self.no += 1
        if self.no <= self.ayar.isinma:
            return []
        adaylar = self.adaylar(yumusak, maske)
        if self.ayar.birikim:
            adaylar = adaylar + self.kipirdayanlar(yumusak, adaylar)
        return adaylar + self.hatirla(yumusak, adaylar) if self.ayar.hafiza else adaylar

    def hatirla(self, yumusak, adaylar):
        a, bos, kalan, duran = self.ayar, list(adaylar), [], []
        for iz in self.izler:
            es = next((c for c in bos if _ortusur(c.kutu, iz.kutu)), None)
            if es:
                bos.remove(es)
                kalan.append(Iz(es.kutu, yumusak[_dilim(es.kutu)].copy(), self.no, iz.gorulme + 1))
            elif (iz.gorulme >= 3 and self.no - iz.son <= a.hafiza
                  and not any(_ortusur(c.kutu, iz.kutu) for c in adaylar)
                  and _benzer(yumusak[_dilim(iz.kutu)], iz.yama) >= a.benzerlik):
                kalan.append(iz)
                duran.append(Aday(iz.kutu, False))
        self.izler = kalan + [Iz(c.kutu, yumusak[_dilim(c.kutu)].copy(), self.no) for c in bos]
        return duran


def uzaklik_haritasi(cokgen, boyut):
    if cokgen is None:
        return None
    disi = np.full(boyut, 255, np.uint8)
    cv2.fillPoly(disi, [np.array(cokgen, np.int32)], 0)
    return cv2.distanceTransform(disi, cv2.DIST_L2, 5)


def uyari(kutu, harita, dikkat=1.0, tehlike=0.5):
    if harita is None:
        return "belirsiz", float("inf")
    x, y, w, h = kutu
    norm = float(harita[max(y, 0):y + h, max(x, 0):x + w].min()) / h
    return pl.seviye(norm, dikkat, tehlike), norm
