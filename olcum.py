from dataclasses import replace
from pathlib import Path

import cv2
import numpy as np

import pipeline as pl


def iou(a, b):
    ax, ay, aw, ah = a
    bx, by, bw, bh = b
    gw = max(0, min(ax + aw, bx + bw) - max(ax, bx))
    gh = max(0, min(ay + ah, by + bh) - max(ay, by))
    kesisim = gw * gh
    birlesim = aw * ah + bw * bh - kesisim
    return kesisim / birlesim if birlesim else 0.0


def eslestir(tahmin, gercek, esik=0.3):
    ciftler = sorted(((iou(t, g), i, j) for i, t in enumerate(tahmin)
                      for j, g in enumerate(gercek)), reverse=True)
    kullanilan_t, kullanilan_g = set(), set()
    for deger, i, j in ciftler:
        if deger < esik:
            break
        if i not in kullanilan_t and j not in kullanilan_g:
            kullanilan_t.add(i)
            kullanilan_g.add(j)
    tp = len(kullanilan_t)
    return tp, len(tahmin) - tp, len(gercek) - tp


def _ozet(tp, fp, fn):
    return {"tp": tp, "fp": fp, "fn": fn,
            "isabet": tp / (tp + fn) if tp + fn else 0.0,
            "kesinlik": tp / (tp + fp) if tp + fp else 0.0}


def calisan_bulundu(tahmin, gercek):
    return sum(any(_ortusur(t, g) for t in tahmin) for g in gercek)


def _ortasi_icinde(a, b):
    x, y = a[0] + a[2] / 2, a[1] + a[3] / 2
    return b[0] <= x <= b[0] + b[2] and b[1] <= y <= b[1] + b[3]


def _ortusur(a, b):
    return _ortasi_icinde(a, b) or _ortasi_icinde(b, a)


def insan_olcutu(tahmin, insanlar, yelekler):
    yelekli = [i for i in insanlar if any(_ortasi_icinde(y, i) for y in yelekler)]
    return {"tespit": len(tahmin),
            "insan_uzerinde": sum(any(_ortusur(t, i) for i in insanlar) for t in tahmin),
            "insan": len(insanlar),
            "insan_bulunan": sum(any(_ortusur(t, i) for t in tahmin) for i in insanlar),
            "yelekli": len(yelekli),
            "yelekli_bulunan": sum(any(_ortusur(t, i) for t in tahmin) for i in yelekli)}


def _kamera_seviyesi(kutular, boy, ayar):
    if not kutular:
        return "belirsiz"
    metre = pl.kameraya_uzaklik(max(b[3] for b in kutular), boy, ayar)
    return pl.seviye(metre, ayar.dikkat_m, ayar.tehlike_m)


def kamera_olcutu(tahmin, yelekler, insanlar, boy, ayar):
    insanda = [t for t in tahmin if any(_ortusur(t, i) for i in insanlar + yelekler)]
    bosta = [t for t in tahmin if t not in insanda]
    return {"gercek": _kamera_seviyesi(yelekler, boy, ayar),
            "tahmin": _kamera_seviyesi(insanda, boy, ayar),
            "bos_uyari": sum(_kamera_seviyesi([t], boy, ayar) != "guvenli" for t in bosta)}


def kamera_degerlendir(kayitlar, ayar):
    sonuc = []
    for k in kayitlar:
        kutular = {s: [b for c, b in k.kutular if c == s] for s in ("yelek", "insan")}
        tahmin = [y.kutu for y in pl.isle(k.goruntu, ayar).yelekler]
        sonuc.append(kamera_olcutu(tahmin, kutular["yelek"], kutular["insan"],
                                   k.goruntu.shape[0], ayar))
    return sonuc


def birebir(tahmin, gercek):
    adaylar = sorted(((iou(t, g), i, j) for i, t in enumerate(tahmin) for j, g in enumerate(gercek)
                      if _ortusur(t, g)), reverse=True)
    t_dolu, g_dolu = set(), set()
    for _, i, j in adaylar:
        if i not in t_dolu and j not in g_dolu:
            t_dolu.add(i)
            g_dolu.add(j)
    return len(t_dolu), len(tahmin) - len(t_dolu), len(gercek) - len(g_dolu)


def _sayim(bgr, kutular):
    bgr = pl.yumusat(pl.on_isle(bgr)[0])
    maskeler = {s: np.zeros(bgr.shape[:2], np.uint8) for s in ("yelek", "makine", "insan")}
    for sinif, (x, y, w, h) in kutular:
        hedef = "makine" if sinif == "makine" else "insan"
        maskeler[hedef][y:y + h, x:x + w] = 255
        if sinif == "yelek":
            maskeler["yelek"][y:y + h, x:x + w] = 255
    maskeler["makine"][maskeler["insan"] > 0] = 0
    return {s: pl.sayim(bgr, maskeler[s]) for s in ("yelek", "makine")}


def _kare_sayimi(klasor, ad, e):
    return _sayim(cv2.imread(str(Path(klasor) / "secilen" / ad)),
                  [(b["sinif"], tuple(b["kutu"])) for b in e["kutular"]])


def kayitlardan_model(kayitlar):
    sayimlar = {i: _sayim(k.goruntu, k.kutular) for i, k in enumerate(kayitlar)}
    return _modelden(sayimlar, list(sayimlar))


def kayit_degerlendir(kayitlar, ayar, siniflar=("yelek", "makine")):
    sayac = {s: [0, 0, 0] for s in siniflar}
    bulunan = toplam = 0
    insan = dict.fromkeys(("tespit", "insan_uzerinde", "insan", "insan_bulunan", "yelekli", "yelekli_bulunan"), 0)
    for k in kayitlar:
        s = pl.isle(k.goruntu, ayar)
        tahminler = {"yelek": [b.kutu for b in s.yelekler], "makine": [b.kutu for b in s.makineler]}
        for sinif in siniflar:
            gercek = [b for c, b in k.kutular if c == sinif]
            sayac[sinif] = [x + y for x, y in zip(sayac[sinif], eslestir(tahminler[sinif], gercek))]
            if sinif == "yelek":
                bulunan += calisan_bulundu(tahminler["yelek"], gercek)
                toplam += len(gercek)
                o = insan_olcutu(tahminler["yelek"], [b for c, b in k.kutular if c == "insan"], gercek)
                insan = {a: insan[a] + o[a] for a in insan}
    rapor = {"kare": len(kayitlar)}
    rapor.update({s: _ozet(*sayac[s]) for s in siniflar})
    if "yelek" in siniflar:
        rapor["calisan"] = {"bulunan": bulunan, "toplam": toplam,
                            "oran": bulunan / toplam if toplam else 0.0}
        bol = lambda a, b: insan[a] / insan[b] if insan[b] else 0.0
        rapor["insan"] = {"kesinlik": bol("insan_uzerinde", "tespit"), "bulma": bol("insan_bulunan", "insan"),
                          "yelekli_bulma": bol("yelekli_bulunan", "yelekli"), **insan}
    return rapor


def _modelden(sayimlar, adlar):
    return {s: pl.oran_yap(sum(sayimlar[a][s][0] for a in adlar),
                           sum(sayimlar[a][s][1] for a in adlar)) for s in ("yelek", "makine")}


def renk_modeli(etiketler, klasor, adlar):
    return _modelden({a: _kare_sayimi(klasor, a, etiketler[a]) for a in adlar}, adlar)


def birakarak_degerlendir(etiketler, klasor, ayar, siniflar=("makine",), bolum="ayar"):
    adlar = sorted(a for a, e in etiketler.items() if e.get("bolum") == bolum)
    sayimlar = {a: _kare_sayimi(klasor, a, etiketler[a]) for a in adlar}

    def ayar_sec(ad):
        model = _modelden(sayimlar, [a for a in adlar if a != ad])
        return replace(ayar, oranlar={s: model[s] for s in siniflar})
    return degerlendir(etiketler, klasor, ayar, bolum, ayar_sec)


def degerlendir(etiketler, klasor, ayar, bolum="olcum", ayar_sec=None):
    sayac = {}
    uyusan = toplam = bulunan = yelek_sayisi = 0
    for ad, e in sorted(etiketler.items()):
        if e.get("bolum") != bolum:
            continue
        a = ayar_sec(ad) if ayar_sec else ayar
        s = pl.isle(cv2.imread(str(Path(klasor) / "secilen" / ad)), a)
        renk = e.get("makine_renk")
        for sinif, tahmin in (("yelek", s.yelekler), ("makine", s.makineler)):
            gercek = [tuple(b["kutu"]) for b in e["kutular"] if b["sinif"] == sinif]
            sonuc = eslestir([b.kutu for b in tahmin], gercek)
            if sinif == "yelek":
                bulunan += calisan_bulundu([b.kutu for b in tahmin], gercek)
                yelek_sayisi += len(gercek)
            for anahtar in (sinif, (renk, sinif)):
                sayac[anahtar] = [x + y for x, y in zip(sayac.get(anahtar, [0, 0, 0]), sonuc)]
        sistem = {"tehlike": "yakin", "dikkat": "yakin", "guvenli": "uzak"}.get(s.genel_seviye)
        uyusan += sistem == e.get("durum")
        toplam += 1

    rapor = {"kare": toplam,
             "uyari": {"uyusan": uyusan, "toplam": toplam,
                       "oran": uyusan / toplam if toplam else 0.0},
             "calisan": {"bulunan": bulunan, "toplam": yelek_sayisi,
                         "oran": bulunan / yelek_sayisi if yelek_sayisi else 0.0},
             "renk": {}}
    for anahtar, (tp, fp, fn) in sayac.items():
        if isinstance(anahtar, tuple):
            rapor["renk"].setdefault(anahtar[0], {})[anahtar[1]] = _ozet(tp, fp, fn)
        else:
            rapor[anahtar] = _ozet(tp, fp, fn)
    return rapor


def ablasyon(etiketler, klasor, ayar, bolum="olcum"):
    satirlar = []
    for on in (True, False):
        for ws in (True, False):
            a = replace(ayar, on_isleme=on, watershed=ws)
            satirlar.append({"on_isleme": on, "watershed": ws,
                             "sonuc": degerlendir(etiketler, klasor, a, bolum)})
    return satirlar
