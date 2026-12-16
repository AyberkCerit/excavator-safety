import argparse
import sys
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import cv2

from baglanti import Gazebo, ayar_yap, pl
from ekran import birlestir, konum, ozet
from sahne_yap import YONLER

HIZ, TUR = 1.2, 16
YOLLAR = {"isci_1": [(9, 1.5), (2.6, 1.5), (5, 5), (9, 1.5)],
          "isci_2": [(-1, 8), (-1, 8.01), (-4, 5.5), (-1, 8)],
          "isci_3": [(-7, -4), (-3.2, -1), (-2, -5), (-7, -4)]}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--sure", type=float, default=0)
    ap.add_argument("--elle", action="store_true")
    ap.add_argument("--kaydet")
    ap.add_argument("--ekransiz", action="store_true")
    a = ap.parse_args(argv)

    print("Gazebo aciliyor...")
    g = Gazebo(pencere=a.elle)
    ayar = ayar_yap()
    yumusat = {ad: pl.UzaklikYumusatici(5) for ad in YONLER}
    sayim, yazici, yazilan = Counter(), None, 0
    try:
        g.bekle(3, 60)
        basla = time.time()
        with ThreadPoolExecutor(4) as havuz:
            while not a.sure or time.time() - basla < a.sure:
                t = time.time() - basla
                if not a.elle:
                    for ad, yol in YOLLAR.items():
                        x, y, yon = konum(t % TUR, yol, HIZ)
                        g.tasi(ad, x, y, 0.0, yon)
                kareler = g.bekle(1, sirada=True)
                ham = havuz.map(lambda ad: (ad, pl.isle(kareler[ad], ayar)), YONLER)
                sonuc = {ad: yumusat[ad].uygula(s, ayar) for ad, s in ham}
                resim = birlestir(sonuc)
                sayim[ozet(sonuc)[0]] += 1
                if a.kaydet:
                    if yazici is None:
                        Path(a.kaydet).parent.mkdir(parents=True, exist_ok=True)
                        yazici = cv2.VideoWriter(a.kaydet, cv2.VideoWriter_fourcc(*"mp4v"), 10,
                                                 resim.shape[1::-1])
                    while yazilan < (time.time() - basla) * 10:
                        yazici.write(resim)
                        yazilan += 1
                if not a.ekransiz:
                    cv2.imshow("Kepce guvenlik", resim)
                    tus = cv2.waitKey(1)
                    if tus == 32:
                        dur = time.time()
                        while cv2.waitKey(50) not in (32, 27):
                            pass
                        basla += time.time() - dur
                    if tus == 27:
                        break
    except KeyboardInterrupt:
        pass
    finally:
        if yazici is not None:
            yazici.release()
        g.kapat()
        cv2.destroyAllWindows()
    print(f"{sum(sayim.values())} kare: " + ", ".join(f"{k} {n}" for k, n in sayim.most_common()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
