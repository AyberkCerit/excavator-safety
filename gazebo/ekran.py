import math

import cv2
import numpy as np

import pipeline as pl

SERIT = 64
YERLESIM = (("on", "sag"), ("sol", "arka"))
YAZI = {"on": "ON", "sag": "SAG", "sol": "SOL", "arka": "ARKA"}


def konum(t, yol, hiz):
    kalan = t * hiz
    yon = 0.0
    for (x0, y0), (x1, y1) in zip(yol, yol[1:]):
        boy = math.hypot(x1 - x0, y1 - y0)
        yon = math.atan2(y1 - y0, x1 - x0)
        if kalan <= boy:
            o = kalan / boy
            return x0 + o * (x1 - x0), y0 + o * (y1 - y0), yon
        kalan -= boy
    return (*yol[-1], yon)


def ozet(sonuclar):
    genel = max((s.genel_seviye for s in sonuclar.values()), key=pl.SIRA.get)
    yakin = min(((u[1], ad) for ad, s in sonuclar.items() for u in s.uyarilar), default=(None, None))
    return genel, *yakin


def birlestir(sonuclar):
    # Kameralar
    satirlar = []
    for satir in YERLESIM:
        resimler = []
        for ad in satir:
            r = cv2.resize(sonuclar[ad].ara["sonuc"], (640, 480), interpolation=cv2.INTER_AREA)
            for yazi_rengi, kalin in (((40, 40, 40), 5), ((255, 255, 255), 2)):
                cv2.putText(r, YAZI[ad], (530, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, yazi_rengi, kalin, cv2.LINE_AA)
            cv2.rectangle(r, (0, 0), (639, 479), (255, 255, 255), 1)
            resimler.append(r)
        satirlar.append(np.hstack(resimler))

    # Genel uyarı
    genel, metre, ad = ozet(sonuclar)
    renk = pl.RENK.get(genel, (110, 110, 110))
    serit = np.full((SERIT, 1280, 3), renk, np.uint8)
    yazi = "ISCI GORUNMUYOR" if metre is None else f"{genel.upper()}   en yakin {metre:.1f} m ({YAZI[ad]})"
    cv2.putText(serit, yazi, (20, 44), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (255, 255, 255), 3, cv2.LINE_AA)
    return np.vstack([serit, *satirlar])


def duraklat(resim):
    r = resim.copy()
    r[:SERIT] = (110, 110, 110)
    cv2.putText(r, "GAZEBO DURAKLATILDI", (20, 44), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (255, 255, 255), 3,
                cv2.LINE_AA)
    return r
