import cv2
import numpy as np

import pipeline as pl
from test_isle import ESKI_SEKIL

SARI = pl.RenkProfili("sari", (20, 100, 100), (30, 255, 255))
TURUNCU = pl.RenkProfili("turuncu", (5, 100, 100), (15, 255, 255))


def sahne(kareler, boy=(200, 200)):
    hsv = np.zeros((*boy, 3), np.uint8)
    hsv[..., 2] = 120
    for (x, y, w, h), ton in kareler:
        hsv[y:y + h, x:x + w] = (ton, 220, 220)
    return cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)


def dikdortgen_maske(boy, kutular):
    m = np.zeros(boy, np.uint8)
    for x, y, w, h in kutular:
        m[y:y + h, x:x + w] = 255
    return m


def test_hsv_maske_kare():
    bgr = sahne([((20, 30, 50, 50), 25)])
    m = pl.hsv_maske(bgr, [SARI])
    assert m.dtype == np.uint8 and set(np.unique(m)) <= {0, 255}
    assert np.count_nonzero(m) == 2500


def test_hsv_maske_iki_profil_birlesim():
    bgr = sahne([((10, 10, 50, 50), 25), ((100, 100, 50, 50), 10)])
    assert np.count_nonzero(pl.hsv_maske(bgr, [SARI])) == 2500
    assert np.count_nonzero(pl.hsv_maske(bgr, [SARI, TURUNCU])) == 5000


def test_profil_cikar_aralik():
    bgr = sahne([((20, 20, 40, 40), 25)])
    p = pl.profil_cikar([(bgr, (10, 10, 60, 60))], "sari")
    assert p.ad == "sari"
    assert p.alt[0] <= 25 <= p.ust[0]
    assert p.ust[0] - p.alt[0] <= 4
    assert p.alt[1] >= 100 and p.alt[2] >= 100
    assert p.ust[1:] == (255, 255)


def test_profilleri_kaydet_yukle(tmp_path):
    profiller = {"yelek": [SARI], "makine": [SARI, TURUNCU]}
    yol = tmp_path / "p.json"
    pl.profilleri_kaydet(profiller, yol)
    assert pl.profilleri_yukle(yol) == profiller


def test_temizle_kucuk_lekeyi_siler():
    m = dikdortgen_maske((100, 100), [(10, 10, 2, 2), (50, 50, 40, 40)])
    t = pl.temizle(m, 5)
    assert np.count_nonzero(t[8:15, 8:15]) == 0
    assert np.count_nonzero(t[50:90, 50:90]) > 1500


def test_temizle_deligi_kapatir():
    m = dikdortgen_maske((100, 100), [(30, 30, 40, 40)])
    m[49:51, 49:51] = 0
    assert np.count_nonzero(pl.temizle(m, 5)[49:51, 49:51]) == 4


def test_bilesenler_min_alan():
    m = dikdortgen_maske((100, 100), [(5, 5, 3, 3), (40, 40, 20, 10)])
    b = pl.bilesenler(m, min_alan=20)
    assert len(b) == 1
    assert b[0].kutu == (40, 40, 20, 10) and b[0].alan == 200
    assert np.count_nonzero(b[0].maske) == 200


def test_ayir_makine_ve_yelek():
    boy = (640, 640)
    makine = (100, 300, 200, 150)
    yelek = (450, 350, 20, 30)
    makine_m = dikdortgen_maske(boy, [makine])
    yelek_m = dikdortgen_maske(boy, [makine, yelek])
    yelekler, makineler = pl.ayir(yelek_m, makine_m, ESKI_SEKIL)
    assert [b.kutu for b in makineler] == [makine]
    assert [b.kutu for b in yelekler] == [yelek]


def test_ayir_yatay_lekeyi_yelek_saymaz():
    boy = (640, 640)
    makine_m = dikdortgen_maske(boy, [(100, 300, 200, 150)])
    yelek_m = dikdortgen_maske(boy, [(450, 350, 60, 15)])
    yelekler, _ = pl.ayir(yelek_m, makine_m, ESKI_SEKIL)
    assert yelekler == []


def test_ayir_kabindeki_operator():
    boy = (640, 640)
    makine_m = dikdortgen_maske(boy, [(100, 300, 200, 150)])
    yelek_m = dikdortgen_maske(boy, [(150, 320, 20, 30)])
    yelekler, makineler = pl.ayir(yelek_m, makine_m, ESKI_SEKIL)
    assert len(makineler) == 1
    assert yelekler == []


def test_profil_cikar_ton_suzgeci():
    bgr = sahne([((20, 20, 30, 40), 10), ((50, 20, 30, 40), 35)])
    turuncu = pl.profil_cikar([(bgr, (10, 10, 80, 60))], "turuncu", h_aralik=(0, 20))
    yesil = pl.profil_cikar([(bgr, (10, 10, 80, 60))], "sy", h_aralik=(20, 50))
    assert turuncu.alt[0] <= 10 <= turuncu.ust[0] < 20
    assert 20 <= yesil.alt[0] <= 35 <= yesil.ust[0]


def test_oran_histogrami_ve_geri_izdusum():
    hsv = np.zeros((100, 200, 3), np.uint8)
    hsv[:, :100] = (24, 220, 220)
    hsv[:, 100:] = (18, 120, 200)
    bgr = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)
    maske = np.zeros((100, 200), np.uint8)
    maske[:, :100] = 255
    oran = pl.oran_histogrami([(bgr, maske)])
    assert oran.shape == (30, 32, 32) and oran.max() == 1.0
    sonuc = pl.geri_izdusum(bgr, oran, esik=0.5)
    assert sonuc.dtype == np.uint8
    assert (sonuc[:, :100] == 255).all() and (sonuc[:, 100:] == 0).all()


def test_oran_histogrami_seyrek_hucreyi_atar():
    hsv = np.full((10, 10, 3), (24, 220, 220), np.uint8)
    bgr = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)
    oran = pl.oran_histogrami([(bgr, np.full((10, 10), 255, np.uint8))], min_sayi=101)
    assert oran.max() == 0


def parcali_maske(boslik, boy=(640, 640)):
    return dikdortgen_maske(boy, [(300, 300, 20, 20), (300, 320 + boslik, 20, 20), (300, 340 + 2 * boslik, 20, 20)])


def test_birlestir_yakin_parcalar():
    parcalar = pl.bilesenler(parcali_maske(4), 10)
    assert len(parcalar) == 3
    tek = pl.birlestir(parcalar, 0.5)
    assert len(tek) == 1
    assert tek[0].kutu == (300, 300, 20, 68) and tek[0].alan == 1200
    assert len(pl.birlestir(parcalar, 0)) == 3


def test_birlestir_uzak_parcalar_ayri():
    assert len(pl.birlestir(pl.bilesenler(parcali_maske(100), 10), 0.5)) == 3


def test_ayir_kucuk_parcalari_birlestirip_tutar():
    yelek_m = parcali_maske(4)
    makine_m = np.zeros_like(yelek_m)
    sekil = pl.SekilEsikleri(yelek_min_oran=0.002, yelek_min_dikeylik=0.5, yelek_birlestirme=0.0)
    assert pl.ayir(yelek_m, makine_m, sekil)[0] == []
    birlesik = pl.SekilEsikleri(yelek_min_oran=0.002, yelek_min_dikeylik=0.5, yelek_birlestirme=0.5)
    assert len(pl.ayir(yelek_m, makine_m, birlesik)[0]) == 1


def koni_maskesi(boy=(640, 640)):
    m = np.zeros(boy, np.uint8)
    cv2.fillPoly(m, [np.array([[330, 300], [300, 380], [360, 380]], np.int32)], 255)
    return m


def test_ucgensellik():
    assert pl.ucgensellik(koni_maskesi()) > 0.9
    assert pl.ucgensellik(dikdortgen_maske((640, 640), [(300, 300, 40, 60)])) < 0.6


def test_ayir_koniyi_eler():
    makine_m = np.zeros((640, 640), np.uint8)
    yelek_m = koni_maskesi() | dikdortgen_maske((640, 640), [(100, 300, 40, 60)])
    sekil = pl.SekilEsikleri(yelek_min_oran=0.002, yelek_min_dikeylik=0.5, yelek_birlestirme=0.0, ucgen_max=1.0)
    assert len(pl.ayir(yelek_m, makine_m, sekil)[0]) == 2
    koni = pl.SekilEsikleri(yelek_min_oran=0.002, yelek_min_dikeylik=0.5, yelek_birlestirme=0.0, ucgen_max=0.75)
    yelekler = pl.ayir(yelek_m, makine_m, koni)[0]
    assert [y.kutu for y in yelekler] == [(100, 300, 40, 60)]


def test_histerezis_izdusum():
    hsv = np.zeros((100, 300, 3), np.uint8)
    hsv[20:60, 20:40] = (26, 220, 220)
    hsv[20:60, 40:80] = (32, 220, 220)
    hsv[20:60, 200:260] = (32, 220, 220)
    bgr = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)
    oran = np.zeros((30, 32, 32), np.float32)
    oran[4, 27, 27] = 0.9
    oran[5, 27, 27] = 0.5
    m = pl.histerezis_izdusum(bgr, oran, dusuk=0.4, yuksek=0.6)
    assert (m[20:60, 20:80] == 255).all()
    assert (m[20:60, 200:260] == 0).all()
    assert (pl.geri_izdusum(bgr, oran, 0.4)[20:60, 200:260] == 255).all()
