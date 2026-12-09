import json

import cv2
import numpy as np

import veri
from test_veri import coco_klasoru


def kayit(i):
    return veri.Kayit("excavators-czvg9", "test", i, f"{i}.jpg",
                      np.full((50, 80, 3), 100, np.uint8), [])


def test_kontak_sayfasi_boyut(tmp_path):
    yol = tmp_path / "k.png"
    veri.kontak_sayfasi([kayit(i) for i in range(16)], yol, sutun=8, boyut=100)
    img = cv2.imread(str(yol))
    assert img.shape == (200, 800, 3)


def secim_hazirla(tmp_path):
    ham = tmp_path / "ham"
    coco_klasoru(ham / "excavators-czvg9", "test", ["excavators", "EXCAVATORS"],
                 [("a.jpg", [(1, [1, 1, 4, 4])]), ("b.jpg", [(1, [2, 2, 3, 3])])])
    secim = tmp_path / "secim.json"
    secim.write_text(json.dumps([
        {"kaynak": "excavators-czvg9", "split": "test", "image_id": 0,
         "isik": "aydinlik", "makine_renk": "sari", "durum": "yakin"},
    ]))
    return ham, secim


def test_secilenleri_kaydet_yazar(tmp_path):
    ham, secim = secim_hazirla(tmp_path)
    hedef = tmp_path / "veri"
    veri.secilenleri_kaydet(secim, ham, hedef)

    assert (hedef / "secilen" / "excavators-czvg9_0.png").exists()
    et = json.loads((hedef / "etiketler.json").read_text())
    k = et["excavators-czvg9_0.png"]
    assert k["isik"] == "aydinlik" and k["makine_renk"] == "sari" and k["durum"] == "yakin"
    assert k["kutular"] == [{"sinif": "makine", "renk": "sari", "kutu": [1, 1, 4, 4]}]


def test_secilenleri_kaydet_birlestirir(tmp_path):
    ham, secim = secim_hazirla(tmp_path)
    hedef = tmp_path / "veri"
    veri.secilenleri_kaydet(secim, ham, hedef)
    veri.kutu_ekle(hedef / "etiketler.json", "excavators-czvg9_0.png", "yelek", [(5, 5, 2, 3)])

    veri.secilenleri_kaydet(secim, ham, hedef)

    et = json.loads((hedef / "etiketler.json").read_text())
    siniflar = [k["sinif"] for k in et["excavators-czvg9_0.png"]["kutular"]]
    assert siniflar == ["makine", "yelek"]


def test_kutu_ekle(tmp_path):
    yol = tmp_path / "e.json"
    yol.write_text(json.dumps({"x.png": {"kutular": []}}))
    veri.kutu_ekle(yol, "x.png", "makine", [(1, 2, 3, 4)], renk="turuncu")
    assert json.loads(yol.read_text())["x.png"]["kutular"] == [
        {"sinif": "makine", "renk": "turuncu", "kutu": [1, 2, 3, 4]}]


def test_bolumle_dengeli():
    et = {f"{r}{i}.png": {"makine_renk": r, "kutular": []}
          for r in ("sari", "turuncu") for i in range(4)}
    sonuc = veri.bolumle(et)
    for bolum in ("ayar", "olcum"):
        for r in ("sari", "turuncu"):
            n = sum(1 for k in sonuc.values() if k["bolum"] == bolum and k["makine_renk"] == r)
            assert n == 2
    assert veri.bolumle(et) == sonuc


def test_yukleyici_makine_sayilir(tmp_path):
    kok = coco_klasoru(tmp_path, "test", ["excavators", "wheel loader", "dump truck"],
                       [("f.jpg", [(1, [0, 0, 4, 4]), (2, [1, 1, 2, 2])])])
    k = next(veri.kayitlari_oku(kok, "excavators-czvg9", "test", goruntu=False))
    assert [s for s, _ in k.kutular] == ["makine", "kamyon"]


def test_eksik_siniflar():
    assert veri.eksik_siniflar({"kutular": [{"sinif": "makine"}]}) == ["yelek"]
    assert veri.eksik_siniflar({"kutular": [{"sinif": "yelek"}, {"sinif": "insan"}]}) == ["makine"]
    assert veri.eksik_siniflar({"kutular": [{"sinif": "yelek"}, {"sinif": "makine"}]}) == []
    assert veri.eksik_siniflar({"kutular": []}) == ["yelek", "makine"]
