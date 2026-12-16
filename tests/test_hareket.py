import cv2
import numpy as np
import pytest

import hareket as hr
import pipeline as pl

YELEK = (30, 220, 220)
MAVI = (110, 220, 160)


def bgr(hsv):
    return tuple(int(v) for v in cv2.cvtColor(np.uint8([[hsv]]), cv2.COLOR_HSV2BGR)[0, 0])


def zemin(olcek=1):
    rng = np.random.default_rng(0)
    kucuk = rng.integers(90, 130, (36, 64), np.uint8)
    gri = cv2.resize(kucuk, (640 * olcek, 360 * olcek), interpolation=cv2.INTER_CUBIC)
    return cv2.cvtColor(gri, cv2.COLOR_GRAY2BGR)


def kisi(kare, x, y, renk=YELEK, olcek=1):
    x, y = x * olcek, y * olcek
    cv2.rectangle(kare, (x, y), (x + 20 * olcek - 1, y + 50 * olcek - 1), (40, 40, 40), -1)
    cv2.rectangle(kare, (x, y + 10 * olcek), (x + 20 * olcek - 1, y + 30 * olcek - 1), bgr(renk), -1)
    return kare


@pytest.fixture
def oran():
    o = np.zeros((30, 32, 32), np.float32)
    o[4:6] = 0.5
    return o


def bulucu(oran, **k):
    return hr.HareketBulucu(oran, hr.HareketAyar(**{"isinma": 20, "gecmis": 200, "hafiza": 0, "birikim": 0, **k}))


def oynat(b, kareler):
    return [b.isle(k) for k in kareler]


def yuruyen(n, x0=100, renk=YELEK, olcek=1):
    return [kisi(zemin(olcek), x0 + 4 * i, 150, renk, olcek) for i in range(n)]


def test_hareketli_yelekli_bulunur_isinmada_bos(oran):
    s = oynat(bulucu(oran), [zemin()] * 15 + yuruyen(20))
    assert all(a == [] for a in s[:20])
    (a,) = s[-1]
    x, y, w, h = a.kutu
    assert a.hareketli and abs(x + w / 2 - 186) < 10 and abs(y + h / 2 - 175) < 10


def test_hareketsiz_yelek_rengi_bulunmaz(oran):
    s = oynat(bulucu(oran), [kisi(zemin(), 300, 150)] * 40)
    assert s[-1] == []


def test_hareketli_yeleksiz_bulunmaz(oran):
    s = oynat(bulucu(oran), [zemin()] * 25 + yuruyen(10, renk=MAVI))
    assert s[-1] == []


def test_cozunurlukten_bagimsiz(oran):
    a, b = (oynat(bulucu(oran), [zemin(o)] * 25 + yuruyen(10, olcek=o))[-1] for o in (1, 2))
    assert len(a) == len(b) == 1
    assert np.allclose(np.array(b[0].kutu) / 2, a[0].kutu, atol=4)


def duran(n, x=176):
    return [kisi(zemin(), x, 150) for _ in range(n)]


def test_hafiza_duran_isciyi_tutar(oran):
    kareler = [zemin()] * 25 + yuruyen(20) + duran(60)
    ayar = dict(gecmis=20)
    assert oynat(bulucu(oran, **ayar), kareler)[-1] == []
    (a,) = oynat(bulucu(oran, hafiza=100, **ayar), kareler)[-1]
    assert not a.hareketli and abs(a.kutu[0] + a.kutu[2] / 2 - 186) < 12


def test_hafiza_sureyle_sinirli(oran):
    kareler = [zemin()] * 25 + yuruyen(20) + duran(80)
    assert oynat(bulucu(oran, gecmis=20, hafiza=10), kareler)[-1] == []


def test_hafiza_ayrilan_iscinin_yerini_tutmaz(oran):
    kareler = [zemin()] * 25 + yuruyen(20) + [zemin()] * 5
    assert oynat(bulucu(oran, hafiza=100), kareler)[-1] == []


def test_hafiza_yuruyen_isciyi_iki_kez_saymaz(oran):
    s = oynat(bulucu(oran, hafiza=100), [zemin()] * 25 + yuruyen(40))
    assert [len(a) for a in s[-10:]] == [1] * 10


def test_tek_karelik_parlama_hafizaya_girmez(oran):
    kareler = [zemin()] * 25 + duran(1) + [zemin()] * 3
    b = bulucu(oran, hafiza=100)
    oynat(b, kareler)
    assert b.izler == []


def test_uyari_seviyeleri():
    harita = hr.uzaklik_haritasi([[400, 100], [500, 100], [500, 300], [400, 300]], (360, 640))
    def uyari(x):
        return hr.uyari((x, 150, 20, 50), harita, dikkat=1.0, tehlike=0.5)
    assert uyari(420) == ("tehlike", 0.0)
    assert uyari(370)[0] == "tehlike" and uyari(370)[1] == pytest.approx(0.2, abs=0.05)
    assert uyari(345)[0] == "dikkat"
    assert uyari(100)[0] == "guvenli"


def test_uyari_kare_disina_tasan_kutu():
    harita = hr.uzaklik_haritasi([[0, 0], [50, 0], [50, 50], [0, 50]], (360, 640))
    assert hr.uyari((-5, -5, 20, 50), harita)[0] == "tehlike"


def test_makine_yoksa_belirsiz():
    assert hr.uyari((10, 10, 20, 50), hr.uzaklik_haritasi(None, (360, 640))) == ("belirsiz", float("inf"))


def test_demo_video_klasorden_uretir(oran, tmp_path, capsys):
    import json

    import demo_video
    (tmp_path / "kareler").mkdir()
    for i, k in enumerate([zemin()] * 25 + yuruyen(10)):
        cv2.imwrite(str(tmp_path / "kareler" / f"{i:06d}.jpg"), k)
    (tmp_path / "kareler" / "000003.jpg").write_bytes(b"bozuk")
    pl.modeli_kaydet({"yelek": oran}, tmp_path / "model.npz")
    (tmp_path / "alan.json").write_text(json.dumps(
        {"boyut": [1280, 720], "s": [[300, 200], [400, 200], [400, 600], [300, 600]]}))
    cikti = tmp_path / "c" / "sonuc.mp4"
    kod = demo_video.main([str(tmp_path / "kareler"), "--cikti", str(cikti), "--model", str(tmp_path / "model.npz"),
                           "--alan", str(tmp_path / "alan.json"), "--sahne", "s", "--isinma", "20"])
    assert kod == 0
    v = cv2.VideoCapture(str(cikti))
    assert int(v.get(cv2.CAP_PROP_FRAME_COUNT)) == 34
    cikis = capsys.readouterr()
    assert "tehlike" in cikis.out and "000003.jpg" in cikis.err


def kipirdayan(n, x=176, genlik=1):
    rng = np.random.default_rng(1)
    kareler = []
    for _ in range(n):
        k = kisi(zemin(), x, 150)
        if genlik:
            cx = x + 2 + int(rng.integers(0, 16))
            cv2.line(k, (cx, 160), (cx, 179), (230, 230, 230), 1)
        kareler.append(k)
    return kareler


def test_birikim_yerinde_kipirdayan_isciyi_bulur(oran):
    kareler = kipirdayan(80)
    assert oynat(bulucu(oran, birikim=0, min_oran=0.0005), kareler)[-1] == []
    (a,) = oynat(bulucu(oran, birikim=20, birikim_esik=0.1, min_oran=0.0005), kareler)[-1]
    assert not a.hareketli and abs(a.kutu[0] + a.kutu[2] / 2 - 186) < 10


def test_birikim_soluk_renkli_kipirtiyi_almaz(oran):
    b = bulucu(oran * 0.2, birikim=20, birikim_esik=0.1, min_oran=0.0005)
    assert oynat(b, kipirdayan(80))[-1] == []


def test_birikim_hic_kipirdamayani_bulmaz(oran):
    assert oynat(bulucu(oran, birikim=20), kipirdayan(80, genlik=0))[-1] == []


def test_birikim_yuruyeni_iki_kez_saymaz(oran):
    s = oynat(bulucu(oran, birikim=20), [zemin()] * 25 + yuruyen(40))
    assert all(sum(a.hareketli for a in k) == 1 for k in s[-10:])
    assert all(not hr._ortusur(a.kutu, c.kutu) for k in s[-10:] for a in k for c in k if a is not c)
