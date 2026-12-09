import numpy as np
import pytest

import pipeline as pl


def kare_bilesen(boy, kutu):
    m = np.zeros(boy, np.uint8)
    x, y, w, h = kutu
    m[y:y + h, x:x + w] = 255
    return pl.Bilesen(m, kutu, w * h)


def test_en_yakin_bilinen_mesafe():
    boy = (200, 300)
    makine = kare_bilesen(boy, (20, 50, 80, 80))
    yelek = kare_bilesen(boy, (150, 70, 20, 30))
    mesafe, p_yelek, p_makine = pl.en_yakin(yelek, makine.maske)
    assert mesafe == pytest.approx(51, abs=1)
    assert p_yelek[0] == 150 and 70 <= p_yelek[1] < 100
    assert p_makine[0] == 99 and 50 <= p_makine[1] < 130


def test_en_yakin_bos_makine_sonsuz():
    boy = (100, 100)
    yelek = kare_bilesen(boy, (10, 10, 10, 20))
    mesafe, _, _ = pl.en_yakin(yelek, np.zeros(boy, np.uint8))
    assert mesafe == float("inf")


def test_seviye_esikleri():
    assert pl.seviye(1.0) == "tehlike"
    assert pl.seviye(1.5) == "tehlike"
    assert pl.seviye(2.0) == "dikkat"
    assert pl.seviye(5.0) == "guvenli"
    assert pl.seviye(2.0, dikkat=1.8, tehlike=1.0) == "guvenli"


def test_cokgen_seviyesi():
    boy = (200, 200)
    tehlike = np.array([[0, 150], [200, 150], [200, 200], [0, 200]], np.int32)
    dikkat = np.array([[0, 100], [200, 100], [200, 200], [0, 200]], np.int32)
    yakin = kare_bilesen(boy, (90, 140, 20, 30))
    orta = kare_bilesen(boy, (90, 90, 20, 30))
    uzak = kare_bilesen(boy, (90, 20, 20, 30))
    assert pl.cokgen_seviyesi(yakin, dikkat, tehlike) == "tehlike"
    assert pl.cokgen_seviyesi(orta, dikkat, tehlike) == "dikkat"
    assert pl.cokgen_seviyesi(uzak, dikkat, tehlike) == "guvenli"
