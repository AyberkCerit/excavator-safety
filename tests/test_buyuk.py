import cv2
import numpy as np

import veri
from test_veri import coco_klasoru


def renkli(hsv_renk):
    return cv2.cvtColor(np.full((10, 10, 3), hsv_renk, np.uint8), cv2.COLOR_HSV2BGR)


def test_sari_mi():
    assert veri.sari_mi(renkli((20, 200, 200)), (0, 0, 10, 10))
    assert not veri.sari_mi(renkli((110, 200, 200)), (0, 0, 10, 10))
    assert not veri.sari_mi(renkli((20, 10, 200)), (0, 0, 10, 10))


def test_buyuk_set_yelek_bolumler_ve_haric(tmp_path):
    kok = tmp_path / "construction-safety-gsnvb"
    coco_klasoru(kok, "train", ["vest"], [("a.jpg", [(0, [1, 1, 3, 3])]), ("b.jpg", [])])
    coco_klasoru(kok, "valid", ["vest"], [("c.jpg", [(0, [1, 1, 3, 3])])])
    coco_klasoru(kok, "test", ["vest"], [("d.jpg", [])])
    haric = {("construction-safety-gsnvb", "train", 1)}
    ayar = veri.buyuk_set(tmp_path, "yelek", "ayar", haric)
    olcum = veri.buyuk_set(tmp_path, "yelek", "olcum", haric)
    assert [k.dosya for k in ayar] == ["a.jpg"]
    assert sorted(k.dosya for k in olcum) == ["c.jpg", "d.jpg"]


def test_buyuk_set_makine_sari_ve_kamyonsuz(tmp_path):
    kok = tmp_path / "excavators-czvg9"
    d = coco_klasoru(kok, "train", ["excavators", "dump truck"], [
        ("sari.jpg", [(0, [0, 0, 10, 10])]),
        ("mavi.jpg", [(0, [0, 0, 10, 10])]),
        ("kamyon.jpg", [(0, [0, 0, 10, 10]), (1, [0, 0, 5, 5])]),
        ("bos.jpg", []),
    ]) / "dataset" / "train"
    cv2.imwrite(str(d / "sari.jpg"), renkli((20, 200, 200)))
    cv2.imwrite(str(d / "mavi.jpg"), renkli((110, 200, 200)))
    cv2.imwrite(str(d / "kamyon.jpg"), renkli((20, 200, 200)))
    assert [k.dosya for k in veri.buyuk_set(tmp_path, "makine", "ayar")] == ["sari.jpg"]
