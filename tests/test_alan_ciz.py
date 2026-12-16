import json

import cv2
import numpy as np

import alan_ciz as ac


def tikla(c, *noktalar):
    for x, y in noktalar:
        c.fare(cv2.EVENT_LBUTTONDOWN, x, y, 0, None)


def test_tikla_ve_enter_alani_bitirir():
    c = ac.Cizici(np.zeros((100, 100, 3), np.uint8))
    tikla(c, (10, 10), (50, 10), (50, 50))
    assert c.tus(ac.ENTER) is None
    assert c.alanlar == [[[10, 10], [50, 10], [50, 50]]]
    assert c.noktalar == []


def test_bos_enter_sonraki_fotografa_gecer():
    assert ac.Cizici(np.zeros((100, 100, 3), np.uint8)).tus(ac.ENTER) == "sonraki"


def test_uc_noktadan_az_alan_olmaz():
    c = ac.Cizici(np.zeros((100, 100, 3), np.uint8))
    tikla(c, (10, 10), (50, 10))
    assert c.tus(ac.ENTER) is None
    assert c.alanlar == [] and len(c.noktalar) == 2


def test_sag_tik_son_noktayi_siler():
    c = ac.Cizici(np.zeros((100, 100, 3), np.uint8))
    tikla(c, (10, 10), (50, 10))
    c.fare(cv2.EVENT_RBUTTONDOWN, 0, 0, 0, None)
    assert c.noktalar == [[10, 10]]


def test_r_fotografi_bastan_baslatir():
    c = ac.Cizici(np.zeros((100, 100, 3), np.uint8), [[[1, 1], [5, 1], [5, 5]]])
    tikla(c, (10, 10))
    c.tus(ord("r"))
    assert c.alanlar == [] and c.noktalar == []


def test_esc_cikar():
    assert ac.Cizici(np.zeros((100, 100, 3), np.uint8)).tus(27) == "cik"


def test_resim_disina_tiklama_kenara_cekilir():
    c = ac.Cizici(np.zeros((100, 80, 3), np.uint8))
    tikla(c, (-5, 120))
    assert c.noktalar == [[0, 99]]


def test_kaydet_digerlerini_korur(tmp_path):
    yol = tmp_path / "a.json"
    yol.write_text(json.dumps({"b.png": [[[1, 1], [2, 1], [2, 2]]]}))
    ac.kaydet(yol, "a.png", [[[0, 0], [9, 0], [9, 9]]])
    assert set(json.loads(yol.read_text())) == {"a.png", "b.png"}


def test_kaydet_bos_alan_kaydi_siler(tmp_path):
    yol = tmp_path / "a.json"
    ac.kaydet(yol, "a.png", [[[0, 0], [9, 0], [9, 9]]])
    ac.kaydet(yol, "a.png", [])
    assert json.loads(yol.read_text()) == {}
