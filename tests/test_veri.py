import json
import tarfile
import urllib.request

import cv2
import numpy as np

import veri


def coco_klasoru(kok, split, kategoriler, goruntuler):
    d = kok / "dataset" / split
    d.mkdir(parents=True)
    imgs, anns = [], []
    for i, (ad, kutular) in enumerate(goruntuler):
        cv2.imwrite(str(d / ad), np.full((10, 10, 3), 200, np.uint8))
        imgs.append({"id": i, "file_name": ad, "width": 10, "height": 10})
        for kat, kutu in kutular:
            anns.append({"id": len(anns), "image_id": i, "category_id": kat, "bbox": kutu})
    cats = [{"id": i, "name": ad} for i, ad in enumerate(kategoriler)]
    (d / "_annotations.coco.json").write_text(json.dumps(
        {"images": imgs, "annotations": anns, "categories": cats}))
    return kok


def test_kayitlari_oku(tmp_path):
    kok = coco_klasoru(tmp_path, "test", ["excavators", "EXCAVATORS", "dump truck"], [
        ("a.jpg", [(1, [1.0, 2.0, 3.4, 4.6])]),
        ("b.jpg", [(0, [0, 0, 5, 5]), (2, [1, 1, 2, 2])]),
    ])

    kayitlar = sorted(veri.kayitlari_oku(kok, "excavators", "test"), key=lambda k: k.image_id)

    assert len(kayitlar) == 2
    k = kayitlar[0]
    assert k.image_id == 0 and k.kaynak == "excavators" and k.split == "test"
    assert k.dosya == "a.jpg"
    assert k.goruntu.shape == (10, 10, 3)
    assert k.kutular == [("makine", (1, 2, 3, 5))]
    assert [s for s, _ in kayitlar[1].kutular] == ["makine", "kamyon"]


def test_kayitlari_oku_bilinmeyen_sinifi_atlar(tmp_path):
    kok = coco_klasoru(tmp_path, "valid", ["construction-safety", "helmet", "no-helmet",
                                            "no-vest", "person", "vest"],
                       [("c.jpg", [(0, [0, 0, 2, 2]), (4, [1, 1, 2, 2]), (5, [1, 1, 1, 1])])])

    k = next(veri.kayitlari_oku(kok, "safety", "valid"))

    assert [s for s, _ in k.kutular] == ["insan", "yelek"]


def test_kayitlari_oku_goruntusuz_hizli(tmp_path):
    kok = coco_klasoru(tmp_path, "test", ["vest"], [("d.jpg", [(0, [0, 0, 2, 2])])])
    k = next(veri.kayitlari_oku(kok, "safety", "test", goruntu=False))
    assert k.goruntu is None and k.kutular == [("yelek", (0, 0, 2, 2))]


def test_arsiv_indir_varsa_atlar(tmp_path, monkeypatch):
    kaynak = tmp_path / "kaynak"
    coco_klasoru(kaynak, "test", ["vest"], [("e.jpg", [])])
    arsiv = tmp_path / "excavators-czvg9.tar.gz"
    with tarfile.open(arsiv, "w:gz") as t:
        t.add(kaynak / "dataset", arcname="dataset")

    def yasak(*a, **k):
        raise AssertionError("ag cagrisi yapilmamali")

    monkeypatch.setattr(urllib.request, "urlretrieve", yasak)

    klasor = veri.arsiv_indir("Francesco/excavators-czvg9", tmp_path)

    assert klasor == tmp_path / "excavators-czvg9"
    assert (klasor / "dataset" / "test" / "_annotations.coco.json").exists()
    assert veri.arsiv_indir("Francesco/excavators-czvg9", tmp_path) == klasor
