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


def _kare_sayimi(klasor, ad, e):
    bgr = pl.yumusat(pl.on_isle(cv2.imread(str(Path(klasor) / "secilen" / ad)))[0])
    maskeler = {s: np.zeros(bgr.shape[:2], np.uint8) for s in ("yelek", "makine", "insan")}
    for b in e["kutular"]:
        x, y, w, h = b["kutu"]
        hedef = "makine" if b["sinif"] == "makine" else "insan"
        maskeler[hedef][y:y + h, x:x + w] = 255
        if b["sinif"] == "yelek":
            maskeler["yelek"][y:y + h, x:x + w] = 255
    maskeler["makine"][maskeler["insan"] > 0] = 0
    return {s: pl.sayim(bgr, maskeler[s]) for s in ("yelek", "makine")}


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
    uyusan = toplam = 0
    for ad, e in sorted(etiketler.items()):
        if e.get("bolum") != bolum:
            continue
        a = ayar_sec(ad) if ayar_sec else ayar
        s = pl.isle(cv2.imread(str(Path(klasor) / "secilen" / ad)), a)
        renk = e.get("makine_renk")
        for sinif, tahmin in (("yelek", s.yelekler), ("makine", s.makineler)):
            gercek = [tuple(b["kutu"]) for b in e["kutular"] if b["sinif"] == sinif]
            sonuc = eslestir([b.kutu for b in tahmin], gercek)
            for anahtar in (sinif, (renk, sinif)):
                sayac[anahtar] = [x + y for x, y in zip(sayac.get(anahtar, [0, 0, 0]), sonuc)]
        sistem = {"tehlike": "yakin", "dikkat": "yakin", "guvenli": "uzak"}.get(s.genel_seviye)
        uyusan += sistem == e.get("durum")
        toplam += 1

    rapor = {"kare": toplam,
             "uyari": {"uyusan": uyusan, "toplam": toplam,
                       "oran": uyusan / toplam if toplam else 0.0},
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
