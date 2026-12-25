import sys
from pathlib import Path
from types import SimpleNamespace
import xml.etree.ElementTree as ET

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "gazebo"))
import ekran
import sahne_yap


def s(seviye, *metreler):
    return SimpleNamespace(genel_seviye=seviye, uyarilar=[(seviye, m, None, None) for m in metreler],
                           ara={"sonuc": np.zeros((720, 960, 3), np.uint8)})


def test_konum_yol_boyunca_yurur():
    yol = [(0, 0), (4, 0), (4, 3)]
    assert ekran.konum(0, yol, 1.0)[:2] == (0, 0)
    assert ekran.konum(5, yol, 1.0)[:2] == pytest.approx((4, 1))
    assert ekran.konum(99, yol, 1.0)[:2] == (4, 3)


def test_konum_yonu_gidise_bakar():
    assert ekran.konum(5, [(0, 0), (4, 0), (4, 3)], 1.0)[2] == pytest.approx(np.pi / 2)


def test_ozet_en_kotu_seviye_ve_en_yakin():
    g = ekran.ozet({"on": s("dikkat", 5.0, 4.0), "sol": s("tehlike", 2.0), "sag": s("belirsiz")})
    assert g == ("tehlike", 2.0, "sol")


def test_ozet_isci_yoksa():
    assert ekran.ozet({"on": s("belirsiz")}) == ("belirsiz", None, None)


def test_ekran_boyutu():
    k = {a: s("dikkat", 4.0) for a in sahne_yap.YONLER}
    assert ekran.birlestir(k).shape == (2 * 480 + ekran.SERIT, 1280, 3)


def test_sahnede_dort_kamera_var():
    kok = ET.fromstring(sahne_yap.sahne())
    assert [k.get("type") for k in kok.iter("sensor")] == ["camera"] * 4
    assert {m.get("name") for m in kok.iter("model")} >= set(sahne_yap.ISCILER) | {sahne_yap.EGIK}


def test_gorsel_dosyalari_var():
    kok = ET.fromstring(sahne_yap.sahne())
    yollar = [e.text for t in ("uri", "albedo_map", "normal_map") for e in kok.iter(t)]
    assert yollar and all((Path(sahne_yap.__file__).parent / y).exists() for y in yollar)


def test_yelek_olcusu_degismedi():
    v = np.array([[float(k) for k in s.split()[1:]] for s in
                  (sahne_yap.gorsel_yap.KLASOR / "isci_yelek.obj").read_text().splitlines() if s.startswith("v ")])
    assert v.min(0) == pytest.approx([-0.13, -0.22, 0.9], abs=0.005)
    assert v.max(0) == pytest.approx([0.13, 0.22, 1.5], abs=0.005)
