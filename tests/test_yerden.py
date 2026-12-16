import math

import numpy as np

import pipeline as pl

AYAR = pl.Ayar(profiller={}, mod="kamera", odak=0.6, kamera_yukseklik=3.0, kamera_egim=0.6)


def piksel(ileri, yan, z, en=960, boy=720):
    c, s = math.cos(0.6), math.sin(0.6)
    dz = z - 3.0
    derin, yukari = ileri * c - dz * s, ileri * s + dz * c
    f = 0.6 * boy
    return en / 2 - f * yan / derin, boy / 2 - f * yukari / derin


def kutu(ileri, yan=0.0, alt=0.9, ust=1.5):
    u, v1 = piksel(ileri, yan, alt)
    _, v0 = piksel(ileri, yan, ust)
    return (u - 20, v0, 40, v1 - v0)


def test_bilinen_uzakliklar():
    for ileri, yan in ((2, 0), (3, 0), (5, 2), (8, -4)):
        assert abs(pl.yerden_uzaklik(kutu(ileri, yan), (720, 960), AYAR) - math.hypot(ileri, yan)) < 0.01


def test_egilen_isci_yakin_cikar():
    u = pl.yerden_uzaklik(kutu(5, alt=0.4, ust=0.8), (720, 960), AYAR)
    assert 3.5 < u < 5


def test_ufkun_ustunde_yok():
    assert pl.yerden_uzaklik((100, 0, 40, 10), (720, 960), AYAR) is None


def test_ayar_yoksa_yelek_boyu():
    a = pl.Ayar(profiller={}, mod="kamera")
    assert pl.kamera_uzakligi((0, 100, 50, 72), (720, 960), a) == pl.kameraya_uzaklik(72, 720, a)


def test_ayar_varsa_yerden():
    k = kutu(4)
    assert abs(pl.kamera_uzakligi(k, (720, 960), AYAR) - 4) < 0.01


def test_ufuk_ustunde_yelek_boyuna_doner():
    k = (100, 0, 40, 10)
    assert pl.kamera_uzakligi(k, (720, 960), AYAR) == pl.kameraya_uzaklik(10, 720, AYAR)
