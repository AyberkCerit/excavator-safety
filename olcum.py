from dataclasses import replace
from pathlib import Path

import cv2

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


def degerlendir(etiketler, klasor, ayar, bolum="olcum"):
    sayac = {}
    uyusan = toplam = 0
    for ad, e in sorted(etiketler.items()):
        if e.get("bolum") != bolum:
            continue
        s = pl.isle(cv2.imread(str(Path(klasor) / "secilen" / ad)), ayar)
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
