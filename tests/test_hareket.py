import cv2
import numpy as np
import pytest

import hareket as hr
import pipeline as pl

YELEK = (30, 220, 220)
MAVI = (110, 220, 160)


def bgr(hsv):
    return tuple(int(v) for v in cv2.cvtColor(np.uint8([[hsv]]), cv2.COLOR_HSV2BGR)[0, 0])


def zemin(olcek=1):
    rng = np.random.default_rng(0)
    kucuk = rng.integers(90, 130, (36, 64), np.uint8)
    gri = cv2.resize(kucuk, (640 * olcek, 360 * olcek), interpolation=cv2.INTER_CUBIC)
    return cv2.cvtColor(gri, cv2.COLOR_GRAY2BGR)


def kisi(kare, x, y, renk=YELEK, olcek=1):
    x, y = x * olcek, y * olcek
    cv2.rectangle(kare, (x, y), (x + 20 * olcek - 1, y + 50 * olcek - 1), (40, 40, 40), -1)
    cv2.rectangle(kare, (x, y + 10 * olcek), (x + 20 * olcek - 1, y + 30 * olcek - 1), bgr(renk), -1)
    return kare


@pytest.fixture
def oran():
    o = np.zeros((30, 32, 32), np.float32)
    o[4:6] = 0.5
    return o


def bulucu(oran, **k):
    return hr.HareketBulucu(oran, hr.HareketAyar(**{"isinma": 20, "gecmis": 200, "hafiza": 0, **k}))


def oynat(b, kareler):
    return [b.isle(k) for k in kareler]


def yuruyen(n, x0=100, renk=YELEK, olcek=1):
    return [kisi(zemin(olcek), x0 + 4 * i, 150, renk, olcek) for i in range(n)]


def test_hareketli_yelekli_bulunur_isinmada_bos(oran):
    s = oynat(bulucu(oran), [zemin()] * 15 + yuruyen(20))
    assert all(a == [] for a in s[:20])
    (a,) = s[-1]
    x, y, w, h = a.kutu
    assert a.hareketli and abs(x + w / 2 - 186) < 10 and abs(y + h / 2 - 175) < 10


def test_hareketsiz_yelek_rengi_bulunmaz(oran):
    s = oynat(bulucu(oran), [kisi(zemin(), 300, 150)] * 40)
    assert s[-1] == []


def test_hareketli_yeleksiz_bulunmaz(oran):
    s = oynat(bulucu(oran), [zemin()] * 25 + yuruyen(10, renk=MAVI))
    assert s[-1] == []


def test_cozunurlukten_bagimsiz(oran):
    a, b = (oynat(bulucu(oran), [zemin(o)] * 25 + yuruyen(10, olcek=o))[-1] for o in (1, 2))
    assert len(a) == len(b) == 1
    assert np.allclose(np.array(b[0].kutu) / 2, a[0].kutu, atol=4)
