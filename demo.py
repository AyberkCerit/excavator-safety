import argparse
import json
import sys
from collections import Counter
from pathlib import Path

import cv2
import numpy as np

import pipeline as pl

UZANTILAR = {".png", ".jpg", ".jpeg", ".bmp"}
VIDEOLAR = {".mp4", ".avi", ".mov", ".mkv", ".webm"}


def oku(yol):
    veri = np.fromfile(str(yol), np.uint8)
    return cv2.imdecode(veri, cv2.IMREAD_UNCHANGED) if veri.size else None


def video_isle(yol, ayar, cikti, goster=False, alan=None):
    video = cv2.VideoCapture(str(yol))
    fps = video.get(cv2.CAP_PROP_FPS) or 30
    yazici, sayim = None, Counter()
    yumusat = pl.UzaklikYumusatici(max(1, round(fps / 2))) if ayar.mod == "kamera" else None
    while True:
        var, kare = video.read()
        if not var:
            break
        s = pl.isle(kare, ayar, alan)
        if yumusat:
            s = yumusat.uygula(s, ayar)
        sonuc = s.ara["sonuc"]
        if yazici is None:
            boy, en = sonuc.shape[:2]
            yazici = cv2.VideoWriter(str(cikti / f"{yol.stem}_sonuc.mp4"),
                                     cv2.VideoWriter_fourcc(*"mp4v"), fps, (en, boy))
        yazici.write(sonuc)
        sayim[s.genel_seviye] += 1
        if goster:
            cv2.imshow("sonuc", sonuc)
            if cv2.waitKey(1) == 27:
                break
    video.release()
    if yazici is not None:
        yazici.release()
    return sayim


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("girdi")
    ap.add_argument("--cikti", default="cikti/demo")
    ap.add_argument("--goster", action="store_true")
    ap.add_argument("--mod", choices=["kamera", "dis", "makine_ustu"])
    ap.add_argument("--cokgen")
    ap.add_argument("--alan")
    ap.add_argument("--profil", default="profiller.json")
    a = ap.parse_args(argv)
    a.mod = a.mod or ("dis" if a.alan else "kamera")

    cokgenler = None
    if a.mod == "makine_ustu":
        if not a.cokgen:
            print("makine_ustu modu --cokgen ister", file=sys.stderr)
            return 2
        veri = json.loads(Path(a.cokgen).read_text(encoding="utf-8"))
        cokgenler = {k: np.array(v, np.int32) for k, v in veri.items()}
    model = Path(a.profil).with_name("renk_modeli.npz")
    oranlar = pl.modeli_yukle(model) if model.exists() else None
    ayar = pl.Ayar(profiller=pl.profilleri_yukle(a.profil), mod=a.mod, cokgenler=cokgenler,
                   oranlar=oranlar)

    alanlar = json.loads(Path(a.alan).read_text(encoding="utf-8")) if a.alan else {}
    girdi = Path(a.girdi)
    dosyalar = sorted(p for p in girdi.iterdir() if p.suffix.lower() in UZANTILAR | VIDEOLAR) \
        if girdi.is_dir() else [girdi]
    cikti = Path(a.cikti)
    cikti.mkdir(parents=True, exist_ok=True)

    for yol in dosyalar:
        if yol.suffix.lower() in VIDEOLAR:
            sayim = video_isle(yol, ayar, cikti, a.goster, alanlar.get(yol.name))
            if sayim:
                print(f"{yol.name}: {sum(sayim.values())} kare, "
                      + ", ".join(f"{k} {n}" for k, n in sayim.most_common()))
            else:
                print(f"okunamadi, atlandi: {yol.name}", file=sys.stderr)
            continue
        goruntu = oku(yol)
        if goruntu is None:
            print(f"okunamadi, atlandi: {yol.name}", file=sys.stderr)
            continue
        alan = alanlar.get(yol.name)
        s = pl.isle(goruntu, ayar, alan)
        if a.mod == "kamera":
            yakin = min((u[1] for u in s.uyarilar), default=None)
            ek = f", en yakin {yakin:.1f} m" if yakin else ""
        else:
            ek = f", {len(s.makineler)} makine{', elle' if alan else ''}"
        cv2.imwrite(str(cikti / f"{yol.stem}_sonuc.png"), s.ara["sonuc"])
        print(f"{yol.name}: {s.genel_seviye} ({len(s.yelekler)} yelek{ek})")
        if a.goster:
            cv2.imshow("sonuc", s.ara["sonuc"])
            if cv2.waitKey(0) == 27:
                break
    if a.goster:
        cv2.destroyAllWindows()
    return 0


if __name__ == "__main__":
    sys.exit(main())
