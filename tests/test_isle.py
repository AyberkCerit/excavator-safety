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
ESKI_SEKIL = pl.SekilEsikleri(yelek_min_oran=0.0002, yelek_max_oran=0.02, yelek_min_dikeylik=0.8,
                              yelek_birlestirme=0.0, makine_birlestirme=0.0, ucgen_max=1.0)
MEKANIK = dict(sekil=ESKI_SEKIL, watershed=True, yelek_kapama=1, makine_kapama=1, yelek_tohum_esik=None)


def sahne(yelek_x=None, makine=True, olcek=1, yelek_boy=(20, 30)):
    hsv = np.zeros((640, 640, 3), np.uint8)
    hsv[..., 2] = 120
    if makine:
        x, y, w, h = MAKINE
        hsv[y:y + h, x:x + w] = (24, 220, 220)
    if yelek_x is not None:
        w, h = yelek_boy
        hsv[350:350 + h, yelek_x:yelek_x + w] = (36, 220, 220)
    bgr = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)
    if olcek != 1:
        bgr = cv2.resize(bgr, None, fx=olcek, fy=olcek, interpolation=cv2.INTER_NEAREST)
    return bgr


def ayar(**k):
    return pl.Ayar(profiller=PROFILLER, **{**MEKANIK, **k})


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
    cv2.imwrite(str(girdi / "sahne.png"), sahne(yelek_x=310, yelek_boy=(50, 60)))
    (girdi / "bozuk.png").write_bytes(b"bu bir resim degil")
    profil = tmp_path / "p.json"
    pl.profilleri_kaydet(PROFILLER, profil)
    cikti = tmp_path / "cikti"

    kod = demo.main([str(girdi), "--mod", "dis", "--cikti", str(cikti), "--profil", str(profil)])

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


def serit_sahne():
    hsv = np.zeros((640, 640, 3), np.uint8)
    hsv[..., 2] = 120
    hsv[300:420, 400:460] = (36, 220, 220)
    hsv[350:362, 400:460] = (0, 0, 200)
    x, y, w, h = MAKINE
    hsv[y:y + h, x:x + w] = (24, 220, 220)
    hsv[y + 70:y + 82, x:x + w] = (0, 0, 60)
    return cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)


def test_isle_seritli_yelek_ve_makine_tek_parca():
    parcali = pl.isle(serit_sahne(), ayar(watershed=False))
    assert len(parcali.yelekler) == 2 and len(parcali.makineler) == 2
    birlesik = pl.isle(serit_sahne(), ayar(watershed=False, yelek_kapama=4, makine_kapama=4))
    assert len(birlesik.yelekler) == 1 and len(birlesik.makineler) == 1


def test_isle_geri_izdusum_makine():
    bgr = sahne(yelek_x=310)
    maske = np.zeros(bgr.shape[:2], np.uint8)
    x, y, w, h = MAKINE
    maske[y:y + h, x:x + w] = 255
    oran = pl.oran_histogrami([(pl.yumusat(pl.on_isle(bgr)[0]), maske)])
    s = pl.isle(bgr, ayar(oranlar={"makine": oran}))
    assert len(s.makineler) == 1 and s.genel_seviye == "tehlike"
    bos = pl.isle(bgr, ayar(oranlar={"makine": np.zeros_like(oran)}))
    assert bos.makineler == [] and bos.genel_seviye == "belirsiz"


def test_model_kaydet_yukle(tmp_path):
    oran = np.random.default_rng(0).random((30, 32, 32)).astype(np.float32)
    pl.modeli_kaydet({"makine": oran}, tmp_path / "m.npz")
    geri = pl.modeli_yukle(tmp_path / "m.npz")
    assert set(geri) == {"makine"} and np.array_equal(geri["makine"], oran)


def test_demo_profilin_yanindaki_modeli_kullanir(tmp_path, capsys):
    cv2.imwrite(str(tmp_path / "s.png"), sahne(yelek_x=310, yelek_boy=(50, 60)))
    profil = tmp_path / "p.json"
    pl.profilleri_kaydet(PROFILLER, profil)
    pl.modeli_kaydet({"makine": np.zeros((30, 32, 32), np.float32)}, tmp_path / "renk_modeli.npz")
    assert demo.main([str(tmp_path / "s.png"), "--mod", "dis", "--cikti", str(tmp_path / "c"), "--profil", str(profil)]) == 0
    assert "belirsiz" in capsys.readouterr().out


def test_isle_yelek_onceligi():
    genis = {"yelek": PROFILLER["yelek"], "makine": [pl.RenkProfili("genis", (20, 100, 100), (40, 255, 255))]}
    bgr = sahne(yelek_x=300, yelek_boy=(50, 60))
    yok = pl.isle(bgr, pl.Ayar(profiller=genis, yelek_onceligi=False))
    assert yok.yelekler == []
    var = pl.isle(bgr, pl.Ayar(profiller=genis, yelek_onceligi=True))
    assert len(var.yelekler) == 1 and len(var.makineler) == 1


def test_isle_yelek_tohumu():
    bgr = sahne(yelek_x=310, yelek_boy=(50, 60))
    maske = np.zeros(bgr.shape[:2], np.uint8)
    maske[350:410, 310:360] = 255
    oran = pl.oran_histogrami([(pl.yumusat(pl.on_isle(bgr)[0]), maske)]) * 0.5
    a = dict(oranlar={"yelek": oran}, oran_esikleri={"yelek": 0.4, "makine": 0.4})
    assert len(pl.isle(bgr, ayar(**a)).yelekler) == 1
    assert pl.isle(bgr, ayar(yelek_tohum_esik=0.6, **a)).yelekler == []
    assert len(pl.isle(bgr, ayar(yelek_tohum_esik=0.45, **a)).yelekler) == 1


def test_makine_modeli_sari_olmayan_pikseli_almaz():
    hsv = np.zeros((90, 120, 3), np.uint8)
    hsv[:30] = (22, 220, 220)
    hsv[30:60] = (110, 200, 120)
    hsv[60:] = (22, 15, 90)
    bgr = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)
    oranlar = {"makine": np.ones((30, 32, 32), np.float32)}
    m = pl.renk_maskesi(bgr, pl.Ayar({}, oranlar=oranlar), "makine")
    assert m[:30].all() and not m[30:].any()
    m = pl.renk_maskesi(bgr, pl.Ayar({}, oranlar=oranlar, makine_renk=None), "makine")
    assert m.all()


def test_eksik_yazisi_yalniz_bulunamayani_soyler():
    assert pl.eksik_yazisi([], [1]) == "yelek bulunamadi"
    assert pl.eksik_yazisi([1], []) == "makine bulunamadi"
    assert pl.eksik_yazisi([], []) == "makine ve yelek bulunamadi"


ALAN = [[100, 300], [300, 300], [300, 450], [100, 450]]


def test_isle_elle_cizilen_alan_makinenin_yerini_alir():
    s = pl.isle(sahne(yelek_x=310, makine=False), ayar(), [ALAN])
    assert s.genel_seviye == "tehlike"
    assert [m.kutu for m in s.makineler] == [(100, 300, 201, 151)]


def test_isle_elle_cizilen_alanda_sari_toprak_sayilmaz():
    bgr = sahne(yelek_x=600)
    uzak = [[10, 10], [60, 10], [60, 60], [10, 60]]
    s = pl.isle(bgr, ayar(), [uzak])
    assert len(s.makineler) == 1
    assert s.genel_seviye == "guvenli"


def test_isle_makinenin_onundeki_isci_kaybolmaz():
    s = pl.isle(sahne(yelek_x=200), ayar(), [ALAN])
    assert len(s.yelekler) == 1
    assert s.genel_seviye == "tehlike"


def test_isle_iki_alan_iki_makine():
    ikinci = [[400, 100], [500, 100], [500, 200], [400, 200]]
    assert len(pl.isle(sahne(yelek_x=310), ayar(), [ALAN, ikinci]).makineler) == 2


def test_demo_alan_dosyasini_kullanir(tmp_path, capsys):
    cv2.imwrite(str(tmp_path / "s.png"), sahne(yelek_x=310, makine=False))
    profil, alan = tmp_path / "p.json", tmp_path / "a.json"
    pl.profilleri_kaydet(PROFILLER, profil)
    alan.write_text(json.dumps({"s.png": [ALAN]}))
    demo.main([str(tmp_path / "s.png"), "--cikti", str(tmp_path / "c"), "--profil", str(profil),
               "--alan", str(alan)])
    assert "1 makine, elle" in capsys.readouterr().out


def test_kameraya_uzaklik_boyla_ters_orantili():
    a = ayar(mod="kamera", yelek_boyu=0.6, odak=1.0)
    assert pl.kameraya_uzaklik(128, 640, a) == 3.0
    assert pl.kameraya_uzaklik(64, 640, a) == 6.0


def test_kamera_modu_seviyeleri():
    genis = pl.SekilEsikleri(yelek_min_oran=0.0002, yelek_max_oran=0.9, yelek_min_dikeylik=0.8,
                             yelek_birlestirme=0.0, ucgen_max=1.0)
    for boy, beklenen in ((160, "tehlike"), (80, "dikkat"), (40, "guvenli")):
        s = pl.isle(sahne(yelek_x=400, makine=False, yelek_boy=(boy // 2, boy)),
                    ayar(mod="kamera", sekil=genis))
        assert s.genel_seviye == beklenen
        assert abs(s.uyarilar[0][1] - 0.6 * 640 / boy) < 0.5


def test_kamera_modu_makineyi_aramaz():
    s = pl.isle(sahne(yelek_x=310), ayar(mod="kamera"))
    assert s.makineler == [] and len(s.yelekler) == 1


def test_kamera_modu_yelek_yoksa_guvenli_demez():
    assert pl.isle(sahne(), ayar(mod="kamera")).genel_seviye == "belirsiz"


def test_eksik_yazisi_kamera_modunda_makineyi_sormaz():
    assert pl.eksik_yazisi([], [], "kamera") == "yelek bulunamadi"


def test_demo_varsayilani_kamera(tmp_path, capsys):
    cv2.imwrite(str(tmp_path / "s.png"), sahne(yelek_x=310, yelek_boy=(60, 80)))
    profil = tmp_path / "p.json"
    pl.profilleri_kaydet(PROFILLER, profil)
    demo.main([str(tmp_path / "s.png"), "--cikti", str(tmp_path / "c"), "--profil", str(profil)])
    cikti = capsys.readouterr().out
    assert "dikkat" in cikti and "m)" in cikti and "makine" not in cikti
