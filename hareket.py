from dataclasses import dataclass

import cv2
import numpy as np

import pipeline as pl


@dataclass
class HareketAyar:
    gecmis: int = 1000
    var_esik: float = 25.0
    isinma: int = 100
    renk_esik: float = 0.05
    renk_min_oran: float = 0.000013
    min_oran: float = 0.00013
    max_boy: float = 0.42
    max_en: float = 0.16
    hafiza: int = 0


@dataclass
class Aday:
    kutu: tuple
    hareketli: bool = True


def _cekirdek(en, boy, olcek):
    return np.ones((max(1, round(boy * olcek)), max(1, round(en * olcek))), np.uint8)


class HareketBulucu:
    def __init__(self, oran, ayar=None):
        self.oran = oran
        self.ayar = ayar or HareketAyar()
        self.arka = cv2.createBackgroundSubtractorMOG2(
            history=self.ayar.gecmis, varThreshold=self.ayar.var_esik, detectShadows=True)
        self.no = 0

    def hareket_maskesi(self, yumusak):
        olcek = yumusak.shape[0] / 720
        on = np.where(self.arka.apply(yumusak) == 255, 255, 0).astype(np.uint8)
        on = cv2.morphologyEx(on, cv2.MORPH_OPEN, _cekirdek(3, 3, olcek))
        return cv2.morphologyEx(on, cv2.MORPH_CLOSE, _cekirdek(5, 9, olcek))

    def adaylar(self, yumusak, maske):
        a, (H, W) = self.ayar, maske.shape
        hsv = cv2.cvtColor(yumusak, cv2.COLOR_BGR2HSV)
        yelek = self.oran.ravel()[pl._hucre(hsv, self.oran.shape)] >= a.renk_esik
        n, etiket, ist, _ = cv2.connectedComponentsWithStats(maske, connectivity=8)
        renkli = np.bincount(etiket[yelek], minlength=n)
        sonuc = []
        for i in range(1, n):
            x, y, w, h, alan = (int(v) for v in ist[i])
            if alan < a.min_oran * H * W or h > a.max_boy * H or w > a.max_en * W:
                continue
            if renkli[i] >= a.renk_min_oran * H * W:
                sonuc.append(Aday((x, y, w, h)))
        return sonuc

    def isle(self, bgr):
        yumusak = cv2.GaussianBlur(pl.bgr_yap(bgr), (5, 5), 0)
        maske = self.hareket_maskesi(yumusak)
        self.no += 1
        if self.no <= self.ayar.isinma:
            return []
        return self.adaylar(yumusak, maske)
