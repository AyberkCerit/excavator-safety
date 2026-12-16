import json

import cv2
import numpy as np
import pytest

import olcum
import pipeline as pl
from test_isle import ayar, sahne


def test_iou():
    assert olcum.iou((0, 0, 10, 10), (0, 0, 10, 10)) == 1.0
    assert olcum.iou((0, 0, 10, 10), (20, 20, 5, 5)) == 0.0
    assert olcum.iou((0, 0, 10, 10), (5, 0, 10, 10)) == pytest.approx(50 / 150)


def test_eslestir_sayilar():
    tahmin = [(0, 0, 10, 10), (100, 100, 10, 10)]
    gercek = [(1, 1, 10, 10), (50, 50, 10, 10), (200, 200, 5, 5)]
    assert olcum.eslestir(tahmin, gercek) == (1, 1, 2)


def test_eslestir_bir_gercege_bir_tahmin():
    tahmin = [(0, 0, 10, 10), (1, 1, 10, 10)]
    gercek = [(0, 0, 10, 10)]
    assert olcum.eslestir(tahmin, gercek) == (1, 1, 0)


def test_degerlendir_sentetik(tmp_path):
    (tmp_path / "secilen").mkdir()
    cv2.imwrite(str(tmp_path / "secilen" / "a.png"), sahne(yelek_x=310))
    cv2.imwrite(str(tmp_path / "secilen" / "b.png"), sahne(yelek_x=600))
    etiketler = {
        "a.png": {"bolum": "olcum", "durum": "yakin", "makine_renk": "sari", "kutular": [
            {"sinif": "makine", "renk": "sari", "kutu": [100, 300, 200, 150]},
            {"sinif": "yelek", "renk": None, "kutu": [310, 350, 20, 30]}]},
        "b.png": {"bolum": "olcum", "durum": "yakin", "makine_renk": "sari", "kutular": [
            {"sinif": "makine", "renk": "sari", "kutu": [100, 300, 200, 150]},
            {"sinif": "yelek", "renk": None, "kutu": [600, 350, 20, 30]},
            {"sinif": "yelek", "renk": None, "kutu": [10, 10, 20, 30]}]},
        "c.png": {"bolum": "ayar", "durum": "uzak", "makine_renk": "sari", "kutular": []},
    }
    s = olcum.degerlendir(etiketler, tmp_path, ayar())

    assert s["kare"] == 2
    assert s["makine"]["tp"] == 2 and s["makine"]["isabet"] == 1.0
    assert s["yelek"]["tp"] == 2 and s["yelek"]["fn"] == 1
    assert s["yelek"]["isabet"] == pytest.approx(2 / 3)
    assert s["renk"]["sari"]["makine"]["isabet"] == 1.0
    assert s["uyari"]["uyusan"] == 1 and s["uyari"]["toplam"] == 2


def test_ablasyon_dort_satir(tmp_path):
    (tmp_path / "secilen").mkdir()
    cv2.imwrite(str(tmp_path / "secilen" / "a.png"), sahne(yelek_x=310))
    etiketler = {"a.png": {"bolum": "olcum", "durum": "yakin", "makine_renk": "sari", "kutular": [
        {"sinif": "makine", "renk": "sari", "kutu": [100, 300, 200, 150]}]}}
    satirlar = olcum.ablasyon(etiketler, tmp_path, ayar())
    assert [(r["on_isleme"], r["watershed"]) for r in satirlar] == [
        (True, True), (True, False), (False, True), (False, False)]
    assert all("yelek" in r["sonuc"] for r in satirlar)


def test_renk_modeli_ve_birakarak(tmp_path):
    (tmp_path / "secilen").mkdir()
    etiketler = {}
    for i, x in enumerate((310, 330, 350)):
        cv2.imwrite(str(tmp_path / "secilen" / f"{i}.png"), sahne(yelek_x=x))
        etiketler[f"{i}.png"] = {"bolum": "ayar", "durum": "yakin", "makine_renk": "sari", "kutular": [
            {"sinif": "makine", "renk": "sari", "kutu": [100, 300, 200, 150]},
            {"sinif": "yelek", "renk": None, "kutu": [x, 350, 20, 30]}]}
    model = olcum.renk_modeli(etiketler, tmp_path, ["0.png", "1.png"])
    assert set(model) == {"yelek", "makine"} and model["makine"].max() > 0.5
    r = olcum.birakarak_degerlendir(etiketler, tmp_path, ayar(), siniflar=("makine",))
    assert r["kare"] == 3 and r["makine"]["tp"] == 3 and r["yelek"]["tp"] == 3


def test_renk_modeli_makineden_insan_kutularini_cikarir(tmp_path):
    (tmp_path / "secilen").mkdir()
    cv2.imwrite(str(tmp_path / "secilen" / "a.png"), sahne(yelek_x=150))
    etiketler = {"a.png": {"bolum": "ayar", "durum": "yakin", "makine_renk": "sari", "kutular": [
        {"sinif": "makine", "renk": "sari", "kutu": [100, 300, 200, 150]},
        {"sinif": "yelek", "renk": None, "kutu": [150, 350, 20, 30]}]}}
    model = olcum.renk_modeli(etiketler, tmp_path, ["a.png"])
    bgr = pl.yumusat(pl.on_isle(cv2.imread(str(tmp_path / "secilen" / "a.png")))[0])
    izdusum = pl.geri_izdusum(bgr, model["makine"], esik=0.01)
    assert (izdusum[355:375, 155:165] == 0).all()
    assert (izdusum[310:340, 200:290] == 255).all()


def test_calisan_olcutu_parcayi_sayar():
    gercek = [(100, 100, 40, 60)]
    parca = [(105, 140, 30, 15)]
    assert olcum.eslestir(parca, gercek)[0] == 0
    assert olcum.calisan_bulundu(parca, gercek) == 1
    assert olcum.calisan_bulundu([(300, 300, 10, 10)], gercek) == 0


def kayitlar_sentetik():
    from veri import Kayit
    return [Kayit("k", "train", i, f"{i}.png", sahne(yelek_x=x),
                  [("makine", (100, 300, 200, 150)), ("yelek", (x, 350, 20, 30))])
            for i, x in enumerate((310, 600))]


def test_kayit_degerlendir():
    r = olcum.kayit_degerlendir(kayitlar_sentetik(), ayar())
    assert r["kare"] == 2
    assert r["yelek"]["tp"] == 2 and r["makine"]["tp"] == 2
    assert r["calisan"] == {"bulunan": 2, "toplam": 2, "oran": 1.0}


def test_kayitlardan_model_insanlari_cikarir():
    k = kayitlar_sentetik()[0]
    k.kutular[1] = ("yelek", (150, 350, 20, 30))
    k.goruntu[350:380, 150:170] = cv2.cvtColor(
        np.full((30, 20, 3), (36, 220, 220), np.uint8), cv2.COLOR_HSV2BGR)
    model = olcum.kayitlardan_model([k])
    izdusum = pl.geri_izdusum(pl.yumusat(pl.on_isle(k.goruntu)[0]), model["makine"], esik=0.01)
    assert (izdusum[355:375, 155:165] == 0).all()
    assert model["yelek"].max() > 0.5


def test_insan_olcutu():
    insanlar = [(100, 100, 40, 120), (300, 100, 40, 120), (500, 100, 40, 120)]
    yelekler = [(105, 140, 30, 40), (305, 140, 30, 40)]
    tahmin = [(110, 100, 20, 15), (308, 145, 25, 30), (600, 400, 20, 30)]
    r = olcum.insan_olcutu(tahmin, insanlar, yelekler)
    assert r == {"tespit": 3, "insan_uzerinde": 2, "insan": 3, "insan_bulunan": 2,
                 "yelekli": 2, "yelekli_bulunan": 2}


def test_kayit_degerlendir_insan_alani():
    k = kayitlar_sentetik()
    for kk in k:
        x, y, w, h = [b for c, b in kk.kutular if c == "yelek"][0]
        kk.kutular.append(("insan", (x - 5, y - 20, w + 10, h + 60)))
    r = olcum.kayit_degerlendir(k, ayar())
    assert r["insan"] == {"kesinlik": 1.0, "bulma": 1.0, "yelekli_bulma": 1.0,
                          "tespit": 2, "insan_uzerinde": 2, "insan": 2, "insan_bulunan": 2,
                          "yelekli": 2, "yelekli_bulunan": 2}


def test_birebir_buyuk_lekeyi_ve_parcayi_bir_kez_sayar():
    insanlar = [(100, 100, 20, 50), (130, 100, 20, 50), (160, 100, 20, 50)]
    assert olcum.birebir([(95, 95, 90, 60)], insanlar) == (1, 0, 2)
    assert olcum.birebir([(100, 100, 20, 20), (100, 125, 20, 20)], insanlar[:1]) == (1, 1, 0)
    assert olcum.birebir([(500, 10, 20, 50)], insanlar) == (0, 1, 3)
    assert olcum.birebir([], insanlar) == (0, 0, 3)


def test_kamera_olcutu_en_yakin_isciye_bakar():
    ayar = pl.Ayar(profiller={}, mod="kamera")
    yelekler = [(0, 0, 80, 160), (300, 0, 20, 40)]
    insanlar = [(0, 0, 100, 400), (290, 0, 50, 110)]
    s = olcum.kamera_olcutu([(0, 0, 40, 80), (500, 300, 60, 160)], yelekler, insanlar, 640, ayar)
    assert s == {"gercek": "tehlike", "tahmin": "dikkat", "bos_uyari": 1}


def test_kamera_olcutu_yelek_yoksa_belirsiz():
    ayar = pl.Ayar(profiller={}, mod="kamera")
    s = olcum.kamera_olcutu([], [], [], 640, ayar)
    assert s == {"gercek": "belirsiz", "tahmin": "belirsiz", "bos_uyari": 0}


def test_kamera_olcutu_uzak_bos_tespit_uyari_sayilmaz():
    ayar = pl.Ayar(profiller={}, mod="kamera")
    assert olcum.kamera_olcutu([(0, 0, 20, 30)], [], [], 640, ayar)["bos_uyari"] == 0
