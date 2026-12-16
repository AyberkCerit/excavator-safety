import cv2
import numpy as np
import pytest

import veri


def sahte_sunucu(kareler, gt, cagrilar):
    def al(url):
        cagrilar.append(url)
        if url.endswith("gt/gt.txt"):
            return gt.encode()
        no = int(url.rsplit("/", 1)[1].split(".")[0])
        return cv2.imencode(".jpg", kareler[no])[1].tobytes()
    return al


def ornek():
    kareler = {i: np.full((100, 200, 3), 40 * i, np.uint8) for i in (1, 2, 3)}
    gt = "1,7,20,10,40,60,1,1,1\n3,7,30,10,40,60,1,1,1\n3,9,100,20,20,30,1,1,1\n"
    return kareler, gt


def test_dizi_indir_kucultur_ve_kutulari_olcekler(tmp_path):
    kareler, gt = ornek()
    klasor = veri.dizi_indir("0026", tmp_path, genislik=100, al=sahte_sunucu(kareler, gt, []))
    kayitlar = list(veri.dizi_oku(klasor))
    assert [k.image_id for k in kayitlar] == [1, 2, 3]
    assert kayitlar[0].goruntu.shape == (50, 100, 3)
    assert kayitlar[0].kutular == [("insan", (10, 5, 20, 30))]
    assert kayitlar[1].kutular == []
    assert kayitlar[2].kutular == [("insan", (15, 5, 20, 30)), ("insan", (50, 10, 10, 15))]
    assert kayitlar[0].split == "0026"


def test_dizi_indir_kaldigi_yerden_surer(tmp_path):
    kareler, gt = ornek()
    saglam = sahte_sunucu(kareler, gt, [])

    def kopan(url):
        if url.endswith("000003.jpg"):
            raise OSError("baglanti koptu")
        return saglam(url)

    with pytest.raises(OSError):
        veri.dizi_indir("0026", tmp_path, genislik=100, al=kopan)
    cagrilar = []
    veri.dizi_indir("0026", tmp_path, genislik=100, al=sahte_sunucu(kareler, gt, cagrilar))
    assert [u.rsplit("/", 1)[1] for u in cagrilar if u.endswith(".jpg")] == ["000003.jpg"]


def test_dizi_oku_adim(tmp_path):
    kareler, gt = ornek()
    klasor = veri.dizi_indir("0026", tmp_path, genislik=100, al=sahte_sunucu(kareler, gt, []))
    assert [k.image_id for k in veri.dizi_oku(klasor, adim=2)] == [1, 3]
