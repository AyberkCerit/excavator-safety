import numpy as np

import pipeline as pl

AYAR = pl.Ayar(profiller={}, mod="kamera")


def kare(*kutular):
    yelekler = [pl.Bilesen(None, k, k[2] * k[3]) for k in kutular]
    uyarilar = []
    for y in yelekler:
        m = pl.kameraya_uzaklik(y.kutu[3], 600, AYAR)
        uyarilar.append((pl.seviye(m, AYAR.dikkat_m, AYAR.tehlike_m), m, None, None))
    return pl.Sonuc({"orijinal": np.zeros((600, 600, 3), np.uint8)}, yelekler, [], uyarilar,
                    "belirsiz", [])


def calistir(kareler, pencere=5):
    y = pl.UzaklikYumusatici(pencere)
    return [y.uygula(k, AYAR) for k in kareler]


def test_tek_karelik_sicrama_silinir():
    s = calistir([kare((100, 100, 40, b)) for b in (72, 72, 72, 130, 72)])
    assert [round(k.uyarilar[0][1], 1) for k in s] == [5.0] * 5
    assert s[3].genel_seviye == "dikkat"


def test_gercek_yaklasma_izlenir():
    s = calistir([kare((100, 100, 40, b)) for b in (72, 72, 72, 130, 130, 130)])
    assert s[-1].genel_seviye == "tehlike"


def test_iki_isci_karismaz():
    a, b = (50, 100, 40, 72), (400, 100, 60, 144)
    s = calistir([kare(a, b), kare(b, a), kare(a, b)])
    assert [round(u[1], 1) for u in s[1].uyarilar] == [2.5, 5.0]


def test_kayip_iz_unutulur():
    s = calistir([kare((100, 100, 40, 72))] * 5 + [kare()] * 5 + [kare((100, 100, 40, 144))])
    assert round(s[-1].uyarilar[0][1], 1) == 2.5


def test_kisa_kayipta_iz_surer():
    s = calistir([kare((100, 100, 40, 72))] * 4 + [kare(), kare((100, 100, 40, 144))])
    assert s[4].genel_seviye == "belirsiz"
    assert round(s[-1].uyarilar[0][1], 1) == 5.0


def test_yaklasmaya_cabuk_uzaklasmaya_yavas():
    uzak, yakin = kare((100, 100, 40, 72)), kare((100, 100, 40, 144))
    s = calistir([uzak] * 15 + [yakin] * 3, 15)
    assert s[-1].genel_seviye == "tehlike"
    s = calistir([yakin] * 15 + [uzak] * 3, 15)
    assert s[-1].genel_seviye == "tehlike"
