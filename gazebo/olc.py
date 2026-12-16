import math
import sys

import numpy as np

from baglanti import Gazebo, ayar_yap, pl
from sahne_yap import EGIK, ISCILER, KAMERA_YERI, SAKLI, YONLER

UZAKLIKLAR = (1.5, 2, 2.5, 3, 4, 5, 6, 7, 8)
ACILAR = (-35, -18, 0, 18, 35)
KAMERALAR = ("on", "sol", "sag", "arka")


def main():
    g, ayar = Gazebo(), ayar_yap()
    kayit = []
    try:
        g.bekle(3, 60)
        for ad in (*ISCILER, EGIK):
            g.tasi(ad, *SAKLI)
        for durus, ad in (("ayakta", "isci_1"), ("egilen", EGIK)):
            for r in UZAKLIKLAR:
                for i, aci in enumerate(ACILAR):
                    for j, kam in enumerate(KAMERALAR):
                        yon = YONLER[kam] + math.radians(aci)
                        x = KAMERA_YERI[kam][0] + r * math.cos(yon)
                        y = KAMERA_YERI[kam][1] + r * math.sin(yon)
                        g.tasi(ad, x, y, 0.0, (i * 4 + j) * 0.9)
                        s = pl.isle(g.bekle(2)[kam], ayar)
                        b = max(s.yelekler, key=lambda b: b.alan, default=None)
                        if b is None:
                            kayit.append((durus, r, None, None))
                        else:
                            boy = pl.kameraya_uzaklik(b.kutu[3], 720, ayar)
                            yer = pl.yerden_uzaklik(b.kutu, (720, 960), ayar)
                            kayit.append((durus, r, boy, yer if yer is not None else boy))
            g.tasi(ad, *SAKLI)
    finally:
        g.kapat()

    sev = lambda m: pl.seviye(m, ayar.dikkat_m, ayar.tehlike_m)
    for durus in ("ayakta", "egilen"):
        hepsi = [k for k in kayit if k[0] == durus]
        var = [k for k in hepsi if k[2] is not None]
        print(f"\n{durus}: {len(var)}/{len(hepsi)} konumda bulundu")
        for ad, i in (("yelek boyu", 2), ("yerden", 3)):
            fark = np.array([k[i] - k[1] for k in var])
            uzak = np.mean([pl.SIRA[sev(k[i])] < pl.SIRA[sev(k[1])] for k in var])
            dogru = np.mean([sev(k[i]) == sev(k[1]) for k in var])
            print(f"  {ad:11} ort. hata {abs(fark).mean():.2f} m, yanlilik {fark.mean():+.2f} m, "
                  f"en buyuk {abs(fark).max():.2f} m, seviye dogru %{100 * dogru:.0f}, "
                  f"oldugundan guvenli %{100 * uzak:.0f}")
        for r in UZAKLIKLAR:
            b = [k for k in var if k[1] == r]
            n = sum(k[1] == r for k in hepsi)
            if b:
                print(f"    {r:>4} m: bulunan {len(b)}/{n}, boydan {np.mean([k[2] for k in b]):.2f}, "
                      f"yerden {np.mean([k[3] for k in b]):.2f}")
            else:
                print(f"    {r:>4} m: bulunan 0/{n}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
