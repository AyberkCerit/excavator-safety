import argparse
import json
import sys
from collections import Counter
from pathlib import Path

import cv2
import numpy as np

import hareket as hr
import pipeline as pl


def kareler(girdi):
    if not girdi.is_dir():
        v = cv2.VideoCapture(str(girdi))
        while True:
            var, kare = v.read()
            if not var:
                return
            yield kare
    for yol in sorted(p for p in girdi.iterdir() if p.suffix.lower() in {".jpg", ".png"}):
        kare = cv2.imread(str(yol))
        if kare is None:
            print(f"okunamadi, atlandi: {yol.name}", file=sys.stderr)
            continue
        yield kare


def ciz(kare, adaylar, harita, cokgen):
    cikti, genel = kare.copy(), "belirsiz"
    if cokgen is not None:
        cv2.polylines(cikti, [cokgen], True, (255, 0, 0), 2)
    for a in adaylar:
        sev, _ = hr.uyari(a.kutu, harita)
        genel = max(genel, sev, key=pl.SIRA.get)
        x, y, w, h = a.kutu
        cv2.rectangle(cikti, (x, y), (x + w, y + h), pl.RENK.get(sev, (0, 255, 255)), 2)
    cv2.putText(cikti, f"{genel.upper()}  isci: {len(adaylar)}", (10, kare.shape[0] - 15),
                cv2.FONT_HERSHEY_SIMPLEX, 0.9, pl.RENK.get(genel, (0, 255, 255)), 2, cv2.LINE_AA)
    return cikti, genel


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("girdi")
    ap.add_argument("--cikti", default="cikti/demo/video.mp4")
    ap.add_argument("--model", default="renk_modeli.npz")
    ap.add_argument("--alan", default="veri/makine_alani.json")
    ap.add_argument("--sahne")
    ap.add_argument("--isinma", type=int, default=100)
    ap.add_argument("--fps", type=float, default=12)
    a = ap.parse_args(argv)

    bulucu = hr.HareketBulucu(pl.modeli_yukle(a.model)["yelek"], hr.HareketAyar(isinma=a.isinma))
    alan = json.loads(Path(a.alan).read_text(encoding="utf-8")) if a.sahne else None
    Path(a.cikti).parent.mkdir(parents=True, exist_ok=True)
    yazici = harita = cokgen = None
    sayac = Counter()
    for kare in kareler(Path(a.girdi)):
        H, W = kare.shape[:2]
        if yazici is None:
            yazici = cv2.VideoWriter(a.cikti, cv2.VideoWriter_fourcc(*"mp4v"), a.fps, (W, H))
            if alan:
                en, boy = alan["boyut"]
                cokgen = np.round(np.array(alan[a.sahne]) * [W / en, H / boy]).astype(np.int32)
                harita = hr.uzaklik_haritasi(cokgen, (H, W))
        cikti, genel = ciz(kare, bulucu.isle(kare), harita, cokgen)
        sayac[genel] += 1
        yazici.write(cikti)
    if yazici is None:
        print("okunabilir kare yok", file=sys.stderr)
        return 1
    yazici.release()
    print(f"{a.cikti}: {sum(sayac.values())} kare, {dict(sayac)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
