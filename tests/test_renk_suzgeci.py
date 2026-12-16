import cv2
import numpy as np

import pipeline as pl

PROFIL = {"yelek": [pl.RenkProfili("y", (5, 60, 60), (50, 255, 255))],
          "makine": [pl.RenkProfili("m", (0, 0, 0), (0, 0, 0))]}


def sahne(kutu, hsv, zemin=150, gurultu=0, koyu=slice(0, 300)):
    im = np.full((600, 600, 3), zemin, np.uint8)
    im[koyu] = max(0, zemin - 90)
    x, y, w, h = kutu
    r = np.full((h, w, 3), hsv, np.int16)
    r[..., 2] += np.random.default_rng(0).integers(-gurultu, gurultu + 1, (h, w))
    im[y:y + h, x:x + w] = cv2.cvtColor(np.clip(r, 0, 255).astype(np.uint8), cv2.COLOR_HSV2BGR)
    return im


def say(im, **k):
    return len(pl.isle(im, pl.Ayar(PROFIL, mod="kamera", **k)).yelekler)


CIMEN, YELEK, KOL = (40, 122, 203), (37, 180, 240), (17, 210, 227)


def test_kenardaki_cimen_elenir():
    im = sahne((330, 300, 270, 180), CIMEN)
    assert say(im) == 0
    assert say(im, renk_suzgeci=False) == 1


def test_kenardaki_yakin_isciler_kalir():
    assert say(sahne((330, 300, 270, 180), YELEK)) == 1


def test_kenara_degmeyen_genis_alan_kalir():
    assert say(sahne((200, 300, 270, 180), CIMEN)) == 1


def test_los_sahnede_cimen_kurali_kapali():
    im = sahne((330, 300, 270, 180), (40, 180, 110), zemin=90)
    s = pl.isle(im, pl.Ayar(PROFIL, mod="kamera"))
    assert "gama" in s.uygulanan and len(s.yelekler) == 1


def test_duz_renkli_kol_elenir():
    im = sahne((250, 100, 60, 260), KOL, 227, 5, slice(400, 600))
    assert say(im) == 0
    assert say(im, renk_suzgeci=False) == 1


def test_dokulu_ince_turuncu_yelek_kalir():
    assert say(sahne((250, 100, 60, 260), KOL, 227, 28, slice(400, 600))) == 1


def test_normal_turuncu_yelek_kalir():
    assert say(sahne((250, 100, 120, 200), KOL)) == 1


def test_cimenle_birlesen_isci_silinmez():
    im = sahne((330, 300, 270, 180), CIMEN)
    im[320:420, 400:450] = cv2.cvtColor(np.uint8([[(12, 200, 245)]]), cv2.COLOR_HSV2BGR)[0, 0]
    assert say(im) == 1


def test_kareye_yakin_cimen_elenir():
    assert say(sahne((410, 300, 190, 190), CIMEN)) == 0
