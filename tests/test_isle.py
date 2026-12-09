import json

import cv2
import numpy as np

import demo
import pipeline as pl

PROFILLER = {
    "yelek": [pl.RenkProfili("sari_yesil", (32, 100, 100), (40, 255, 255))],
    "makine": [pl.RenkProfili("sari", (20, 100, 100), (28, 255, 255))],
}
MAKINE = (100, 300, 200, 150)


def sahne(yelek_x=None, makine=True, olcek=1):
    hsv = np.zeros((640, 640, 3), np.uint8)
    hsv[..., 2] = 120
    if makine:
        x, y, w, h = MAKINE
        hsv[y:y + h, x:x + w] = (24, 220, 220)
    if yelek_x is not None:
        hsv[350:380, yelek_x:yelek_x + 20] = (36, 220, 220)
    bgr = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)
    if olcek != 1:
        bgr = cv2.resize(bgr, None, fx=olcek, fy=olcek, interpolation=cv2.INTER_NEAREST)
    return bgr


def ayar(**k):
    return pl.Ayar(profiller=PROFILLER, **k)


def test_isle_yakin_tehlike():
    s = pl.isle(sahne(yelek_x=310), ayar())
    assert len(s.makineler) == 1 and len(s.yelekler) == 1
    assert s.genel_seviye == "tehlike"
    assert s.uyarilar[0][0] == "tehlike"
    assert set(s.ara) == {"orijinal", "on_islenmis", "yelek_maske", "makine_maske",
                          "temiz_yelek", "temiz_makine", "sonuc"}
    assert s.ara["sonuc"].shape == (640, 640, 3)
    assert not np.array_equal(s.ara["sonuc"], s.ara["orijinal"])


def test_isle_uzak_guvenli():
    assert pl.isle(sahne(yelek_x=600), ayar()).genel_seviye == "guvenli"


def test_isle_orta_dikkat():
    assert pl.isle(sahne(yelek_x=360), ayar()).genel_seviye == "dikkat"


def test_isle_bos_sahne_belirsiz():
    s = pl.isle(sahne(makine=False), ayar())
    assert s.genel_seviye == "belirsiz"
    assert s.uyarilar == []
    assert s.ara["sonuc"].shape == (640, 640, 3)


def test_isle_yelek_var_makine_yok_belirsiz():
    assert pl.isle(sahne(yelek_x=310, makine=False), ayar()).genel_seviye == "belirsiz"


def test_isle_gri_ve_alfa_girdi():
    gri = cv2.cvtColor(sahne(yelek_x=310), cv2.COLOR_BGR2GRAY)
    assert pl.isle(gri, ayar()).genel_seviye == "belirsiz"
    alfa = cv2.cvtColor(sahne(yelek_x=310), cv2.COLOR_BGR2BGRA)
    assert pl.isle(alfa, ayar()).genel_seviye == "tehlike"


def test_isle_cozunurlukten_bagimsiz():
    for x in (310, 360, 600):
        kucuk = pl.isle(sahne(yelek_x=x), ayar()).genel_seviye
        buyuk = pl.isle(sahne(yelek_x=x, olcek=2), ayar()).genel_seviye
        assert kucuk == buyuk


def test_isle_on_isleme_ve_watershed_kapatilabilir():
    s = pl.isle(sahne(yelek_x=310), ayar(on_isleme=False, watershed=False))
    assert s.uygulanan == []
    assert s.genel_seviye == "tehlike"


def test_isle_makine_ustu_modu():
    cokgen = {
        "dikkat": np.array([[0, 300], [640, 300], [640, 640], [0, 640]], np.int32),
        "tehlike": np.array([[0, 370], [640, 370], [640, 640], [0, 640]], np.int32),
    }
    s = pl.isle(sahne(yelek_x=500, makine=False), ayar(mod="makine_ustu", cokgenler=cokgen))
    assert s.makineler == []
    assert s.genel_seviye == "tehlike"


def test_demo_bozuk_dosyayi_atlar(tmp_path, capsys):
    girdi = tmp_path / "girdi"
    girdi.mkdir()
    cv2.imwrite(str(girdi / "sahne.png"), sahne(yelek_x=310))
    (girdi / "bozuk.png").write_bytes(b"bu bir resim degil")
    profil = tmp_path / "p.json"
    pl.profilleri_kaydet(PROFILLER, profil)
    cikti = tmp_path / "cikti"

    kod = demo.main([str(girdi), "--cikti", str(cikti), "--profil", str(profil)])

    assert kod == 0
    assert [p.name for p in cikti.iterdir()] == ["sahne_sonuc.png"]
    hata = capsys.readouterr()
    assert "bozuk.png" in hata.err
    assert "tehlike" in hata.out


def test_demo_cokgen_dosyasi(tmp_path):
    cv2.imwrite(str(tmp_path / "s.png"), sahne(yelek_x=500, makine=False))
    profil = tmp_path / "p.json"
    pl.profilleri_kaydet(PROFILLER, profil)
    cokgen = tmp_path / "c.json"
    cokgen.write_text(json.dumps({"dikkat": [[0, 300], [640, 300], [640, 640], [0, 640]],
                                  "tehlike": [[0, 370], [640, 370], [640, 640], [0, 640]]}))
    kod = demo.main([str(tmp_path / "s.png"), "--cikti", str(tmp_path / "c"), "--profil",
                     str(profil), "--mod", "makine_ustu", "--cokgen", str(cokgen)])
    assert kod == 0
    assert (tmp_path / "c" / "s_sonuc.png").exists()
