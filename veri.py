import io
import json
import tarfile
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path

import cv2
import numpy as np

SINIF_ESLE = {
    "excavators": "makine",
    "EXCAVATORS": "makine",
    "dump truck": "kamyon",
    "wheel loader": "makine",
    "vest": "yelek",
    "person": "insan",
    "helmet": "baret",
}


@dataclass
class Kayit:
    kaynak: str
    split: str
    image_id: int
    dosya: str
    goruntu: np.ndarray | None
    kutular: list


def arsiv_indir(repo, hedef):
    hedef = Path(hedef)
    ad = repo.split("/")[-1]
    klasor = hedef / ad
    if klasor.exists():
        return klasor
    arsiv = hedef / f"{ad}.tar.gz"
    if not arsiv.exists():
        url = f"https://huggingface.co/datasets/{repo}/resolve/main/dataset.tar.gz"
        urllib.request.urlretrieve(url, arsiv)
    with tarfile.open(arsiv) as t:
        t.extractall(klasor, filter="data")
    return klasor


def kayitlari_oku(klasor, kaynak, split, goruntu=True):
    ann = next(Path(klasor).rglob(f"{split}/_annotations.coco.json"))
    coco = json.loads(ann.read_text(encoding="utf-8"))
    adlar = {c["id"]: c["name"] for c in coco["categories"]}
    kutular = {}
    for a in coco["annotations"]:
        sinif = SINIF_ESLE.get(adlar[a["category_id"]])
        if sinif:
            kutu = tuple(int(round(v)) for v in a["bbox"])
            kutular.setdefault(a["image_id"], []).append((sinif, kutu))
    for im in coco["images"]:
        bgr = cv2.imread(str(ann.parent / im["file_name"])) if goruntu else None
        yield Kayit(kaynak, split, im["id"], im["file_name"], bgr, kutular.get(im["id"], []))


CROWDTRACK = "https://huggingface.co/datasets/Fleyderer/CrowdTrack-MOT/resolve/main/train"


def _indir(url, deneme=5):
    for i in range(deneme):
        try:
            with urllib.request.urlopen(url, timeout=60) as r:
                return r.read()
        except OSError:
            if i == deneme - 1:
                raise
            time.sleep(2 ** i)


def dizi_indir(dizi, hedef, genislik=1280, al=_indir, is_sayisi=8):
    klasor = Path(hedef) / dizi
    resimler = klasor / "img1"
    resimler.mkdir(parents=True, exist_ok=True)
    gt = np.loadtxt(io.BytesIO(al(f"{CROWDTRACK}/track{dizi}/gt/gt.txt")), delimiter=",", ndmin=2)

    def kare_indir(no):
        yol = resimler / f"{no:06d}.jpg"
        if yol.exists():
            return None
        bgr = cv2.imdecode(np.frombuffer(al(f"{CROWDTRACK}/track{dizi}/img1/{no:06d}.jpg"), np.uint8),
                           cv2.IMREAD_COLOR)
        oran = genislik / bgr.shape[1]
        kucuk = cv2.resize(bgr, (genislik, round(bgr.shape[0] * oran)), interpolation=cv2.INTER_AREA)
        gecici = resimler / f"{no:06d}.gecici.jpg"
        cv2.imwrite(str(gecici), kucuk, [cv2.IMWRITE_JPEG_QUALITY, 95])
        gecici.replace(yol)
        return oran

    oran = kare_indir(1)
    if oran is not None:
        (klasor / "oran.txt").write_text(repr(oran))
    oran = float((klasor / "oran.txt").read_text())
    with ThreadPoolExecutor(is_sayisi) as havuz:
        list(havuz.map(kare_indir, range(2, int(gt[:, 0].max()) + 1)))
    gt[:, 2:6] *= oran
    np.savetxt(klasor / "gt.txt", gt[:, :6], fmt="%.2f", delimiter=",")
    return klasor


def dizi_oku(klasor, adim=1, goruntu=True):
    klasor = Path(klasor)
    kutular = {}
    for no, _, x, y, w, h in np.loadtxt(klasor / "gt.txt", delimiter=",", ndmin=2):
        kutular.setdefault(int(no), []).append(("insan", tuple(int(round(v)) for v in (x, y, w, h))))
    for yol in sorted((klasor / "img1").glob("[0-9]*[0-9].jpg"))[::adim]:
        no = int(yol.stem)
        yield Kayit("crowdtrack", klasor.name, no, yol.name,
                    cv2.imread(str(yol)) if goruntu else None, kutular.get(no, []))


def kontak_sayfasi(kayitlar, cikti, sutun=8, boyut=160):
    satir = (len(kayitlar) + sutun - 1) // sutun
    sayfa = np.zeros((satir * boyut, sutun * boyut, 3), np.uint8)
    for i, k in enumerate(kayitlar):
        r, c = divmod(i, sutun)
        kucuk = cv2.resize(k.goruntu, (boyut, boyut), interpolation=cv2.INTER_AREA)
        cv2.putText(kucuk, f"{k.kaynak[:3]}:{k.split}:{k.image_id}", (3, 14),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 0, 255), 1, cv2.LINE_AA)
        sayfa[r * boyut:(r + 1) * boyut, c * boyut:(c + 1) * boyut] = kucuk
    Path(cikti).parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(cikti), sayfa)


def _json_oku(yol):
    yol = Path(yol)
    return json.loads(yol.read_text(encoding="utf-8")) if yol.exists() else {}


def _json_yaz(yol, veri):
    Path(yol).write_text(json.dumps(veri, indent=1, ensure_ascii=False), encoding="utf-8")


def secilenleri_kaydet(secim, ham, hedef):
    hedef = Path(hedef)
    (hedef / "secilen").mkdir(parents=True, exist_ok=True)
    etiket_yolu = hedef / "etiketler.json"
    etiketler = _json_oku(etiket_yolu)
    for s in _json_oku(secim):
        k = next(k for k in kayitlari_oku(Path(ham) / s["kaynak"], s["kaynak"], s["split"])
                 if k.image_id == s["image_id"])
        ad = f"{s['kaynak']}_{s['image_id']}.png"
        cv2.imwrite(str(hedef / "secilen" / ad), k.goruntu)
        renk = s.get("makine_renk")
        kutular = [{"sinif": sinif, "renk": renk if sinif == "makine" else None,
                    "kutu": list(kutu)} for sinif, kutu in k.kutular]
        eski = etiketler.get(ad, {})
        kutular += [b for b in eski.get("kutular", []) if b not in kutular]
        etiketler[ad] = {**eski, **{x: s[x] for x in s if x != "image_id"},
                         "image_id": s["image_id"], "kutular": kutular}
    _json_yaz(etiket_yolu, etiketler)


def kutu_ekle(etiket_yolu, dosya, sinif, kutular, renk=None):
    etiketler = _json_oku(etiket_yolu)
    for kutu in kutular:
        etiketler[dosya]["kutular"].append(
            {"sinif": sinif, "renk": renk, "kutu": [int(v) for v in kutu]})
    _json_yaz(etiket_yolu, etiketler)


def eksik_siniflar(etiket):
    var = {b["sinif"] for b in etiket["kutular"]}
    return [s for s in ("yelek", "makine") if s not in var]


def etiket_ekle(klasor, dosya, sinif, renk=None):
    klasor = Path(klasor)
    img = cv2.imread(str(klasor / "secilen" / dosya))
    for b in _json_oku(klasor / "etiketler.json")[dosya]["kutular"]:
        x, y, w, h = b["kutu"]
        cv2.rectangle(img, (x, y), (x + w, y + h), (255, 0, 0), 1)
    kutular = cv2.selectROIs(f"{sinif}: kutu ciz, Enter; bitince Esc", img, showCrosshair=False)
    cv2.destroyAllWindows()
    kutu_ekle(klasor / "etiketler.json", dosya, sinif, [tuple(k) for k in kutular], renk)


def bolumle(etiketler):
    sonuc = {k: dict(v) for k, v in etiketler.items()}
    gruplar = {}
    for ad in sorted(sonuc):
        gruplar.setdefault(sonuc[ad].get("makine_renk"), []).append(ad)
    for adlar in gruplar.values():
        for i, ad in enumerate(adlar):
            sonuc[ad]["bolum"] = "ayar" if i % 2 == 0 else "olcum"
    return sonuc


BUYUK_KAYNAK = {"yelek": "construction-safety-gsnvb", "makine": "excavators-czvg9"}
BUYUK_BOLUM = {"ayar": ("train",), "olcum": ("valid", "test")}


def sari_mi(bgr, kutu, h_aralik=(12, 30), oran=0.5):
    x, y, w, h = kutu
    hsv = cv2.cvtColor(bgr[y:y + h, x:x + w], cv2.COLOR_BGR2HSV).reshape(-1, 3)
    doygun = hsv[(hsv[:, 1] >= 80) & (hsv[:, 2] >= 80)]
    if len(doygun) < 0.1 * len(hsv):
        return False
    return np.mean((doygun[:, 0] >= h_aralik[0]) & (doygun[:, 0] < h_aralik[1])) >= oran


def buyuk_set(ham, sinif, bolum, haric=()):
    kaynak = BUYUK_KAYNAK[sinif]
    secilen = []
    for split in BUYUK_BOLUM[bolum]:
        for k in kayitlari_oku(Path(ham) / kaynak, kaynak, split):
            if (kaynak, split, k.image_id) in haric:
                continue
            if sinif == "makine":
                siniflar = [s for s, _ in k.kutular]
                if "kamyon" in siniflar or "makine" not in siniflar:
                    continue
                if not all(sari_mi(k.goruntu, b) for s, b in k.kutular if s == "makine"):
                    continue
            secilen.append(k)
    return secilen


def secim_haric(secim_yolu):
    return {(s["kaynak"], s["split"], s["image_id"]) for s in _json_oku(secim_yolu)}
