import argparse
import json
import sys
from pathlib import Path

import cv2
import numpy as np

from demo import UZANTILAR, oku
from pipeline import bgr_yap

ENTER = 13
PENCERE = "makine alani"
YARDIM = ("Sol tik: nokta | Sag tik: geri al | Enter: alani bitir / sonraki | "
          "r: bastan | g: onceki foto | Esc: cik")


class Cizici:
    def __init__(self, bgr, alanlar=()):
        self.bgr = bgr
        self.alanlar = [list(a) for a in alanlar]
        self.noktalar = []

    def fare(self, olay, x, y, bayrak, veri):
        if olay == cv2.EVENT_LBUTTONDOWN:
            h, w = self.bgr.shape[:2]
            self.noktalar.append([min(max(int(x), 0), w - 1), min(max(int(y), 0), h - 1)])
        elif olay == cv2.EVENT_RBUTTONDOWN and self.noktalar:
            self.noktalar.pop()

    def tus(self, t):
        if t == 27:
            return "cik"
        if t == ord("g"):
            return "onceki"
        if t == ord("r"):
            self.alanlar, self.noktalar = [], []
        elif t in (ENTER, 10):
            if not self.noktalar:
                return "sonraki"
            if len(self.noktalar) >= 3:
                self.alanlar.append(self.noktalar)
                self.noktalar = []
        return None

    def ciz(self):
        cikti = self.bgr.copy()
        for a in self.alanlar:
            cv2.polylines(cikti, [np.array(a, np.int32)], True, (255, 0, 0), 2)
        if self.noktalar:
            cv2.polylines(cikti, [np.array(self.noktalar, np.int32)], False, (0, 255, 255), 2)
        for x, y in self.noktalar:
            cv2.circle(cikti, (x, y), 4, (0, 0, 255), -1)
        return cikti


def yukle(yol):
    yol = Path(yol)
    return json.loads(yol.read_text(encoding="utf-8")) if yol.exists() else {}


def kaydet(yol, ad, alanlar):
    veri = yukle(yol)
    veri.pop(ad, None)
    if alanlar:
        veri[ad] = alanlar
    Path(yol).write_text(json.dumps(veri, indent=1), encoding="utf-8")


def acik_mi():
    try:
        return cv2.getWindowProperty(PENCERE, cv2.WND_PROP_VISIBLE) >= 1
    except cv2.error:
        return False


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("girdi")
    ap.add_argument("--kayit", default="veri/alanlar.json")
    ap.add_argument("--hepsi", action="store_true")
    a = ap.parse_args(argv)

    girdi = Path(a.girdi)
    dosyalar = sorted(p for p in girdi.iterdir() if p.suffix.lower() in UZANTILAR) \
        if girdi.is_dir() else [girdi]
    var = yukle(a.kayit)
    if girdi.is_dir() and not a.hepsi:
        dosyalar = [p for p in dosyalar if p.name not in var]
    print(YARDIM)
    cv2.namedWindow(PENCERE, cv2.WINDOW_NORMAL | cv2.WINDOW_KEEPRATIO | cv2.WINDOW_GUI_NORMAL)
    cv2.resizeWindow(PENCERE, 900, 900)
    i, adim = 0, 1
    while 0 <= i < len(dosyalar):
        yol = dosyalar[i]
        goruntu = oku(yol)
        if goruntu is None:
            print(f"okunamadi, atlandi: {yol.name}", file=sys.stderr)
            i += adim
            continue
        c = Cizici(bgr_yap(goruntu), yukle(a.kayit).get(yol.name, ()))
        cv2.setMouseCallback(PENCERE, c.fare)
        cv2.setWindowTitle(PENCERE, f"{i + 1}/{len(dosyalar)} {yol.name}")
        durum = None
        while durum is None:
            cv2.imshow(PENCERE, c.ciz())
            durum = c.tus(cv2.waitKey(20) & 0xFF)
            if not acik_mi():
                durum = "cik"
        if durum == "cik":
            break
        if durum == "onceki":
            adim, i = -1, max(i - 1, 0)
            if i == 0:
                adim = 1
            continue
        kaydet(a.kayit, yol.name, c.alanlar)
        print(f"{yol.name}: {len(c.alanlar)} alan")
        adim, i = 1, i + 1
    cv2.destroyAllWindows()
    return 0


if __name__ == "__main__":
    sys.exit(main())
