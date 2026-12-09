import cv2
import numpy as np

import pipeline as pl


def daireler(merkezler, r=20, boy=(120, 160)):
    m = np.zeros(boy, np.uint8)
    for c in merkezler:
        cv2.circle(m, c, r, 255, -1)
    return pl.bilesenler(m, 1)[0]


def test_watershed_iki_daire():
    b = daireler([(50, 60), (85, 60)])
    parcalar = pl.yelekleri_bol(b)
    assert len(parcalar) == 2
    assert all(isinstance(p, pl.Bilesen) for p in parcalar)
    assert sum(p.alan for p in parcalar) > 0.9 * b.alan
    xler = sorted(p.kutu[0] for p in parcalar)
    assert xler[0] < 40 and xler[1] > 60


def test_watershed_tek_daire():
    b = daireler([(60, 60)])
    parcalar = pl.yelekleri_bol(b)
    assert len(parcalar) == 1
    assert parcalar[0].kutu == b.kutu
