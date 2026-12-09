import json
from dataclasses import asdict, dataclass

import cv2
import numpy as np


def cekirdek_boyu(bgr, bolen=128):
    k = max(3, min(bgr.shape[:2]) // bolen)
    return k if k % 2 == 1 else k + 1


def incele(bgr):
    v = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)[..., 2]
    return {
        "boyut": bgr.shape[:2],
        "v_ort": float(v.mean()),
        "v_std": float(v.std()),
        "v_hist": cv2.calcHist([v], [0], None, [256], [0, 256]).ravel(),
    }


def on_isle(bgr, los_esik=80.0, std_esik=40.0, gama=0.6):
    bilgi = incele(bgr)
    uygulanan = []
    if bilgi["v_ort"] >= los_esik and bilgi["v_std"] >= std_esik:
        return bgr.copy(), uygulanan

    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    v = hsv[..., 2]
    if bilgi["v_ort"] < los_esik:
        tablo = (255 * (np.arange(256) / 255) ** gama).astype(np.uint8)
        v = cv2.LUT(v, tablo)
        uygulanan.append("gama")
    if bilgi["v_std"] < std_esik:
        v = cv2.equalizeHist(v)
        uygulanan.append("esitleme")
    hsv[..., 2] = v
    return cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR), uygulanan


def yumusat(bgr, k=None):
    k = k or cekirdek_boyu(bgr)
    return cv2.GaussianBlur(bgr, (k, k), 0)


@dataclass
class RenkProfili:
    ad: str
    alt: tuple
    ust: tuple


def profil_cikar(ornekler, ad, s_min=100, v_min=100, yuzdelik=(5, 95)):
    pikseller = []
    for bgr, (x, y, w, h) in ornekler:
        hsv = cv2.cvtColor(bgr[y:y + h, x:x + w], cv2.COLOR_BGR2HSV).reshape(-1, 3)
        pikseller.append(hsv[(hsv[:, 1] >= s_min) & (hsv[:, 2] >= v_min)])
    p = np.concatenate(pikseller)
    h_alt, h_ust = np.percentile(p[:, 0], yuzdelik)
    s_alt = np.percentile(p[:, 1], yuzdelik[0])
    v_alt = np.percentile(p[:, 2], yuzdelik[0])
    return RenkProfili(ad, (int(np.floor(h_alt)), int(s_alt), int(v_alt)),
                       (int(np.ceil(h_ust)), 255, 255))


def profilleri_kaydet(profiller, yol):
    veri = {k: [asdict(p) for p in v] for k, v in profiller.items()}
    with open(yol, "w", encoding="utf-8") as f:
        json.dump(veri, f, indent=2, ensure_ascii=False)


def profilleri_yukle(yol):
    with open(yol, encoding="utf-8") as f:
        veri = json.load(f)
    return {k: [RenkProfili(p["ad"], tuple(p["alt"]), tuple(p["ust"])) for p in v]
            for k, v in veri.items()}


def hsv_maske(bgr, profiller):
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    maske = np.zeros(bgr.shape[:2], np.uint8)
    for p in profiller:
        maske |= cv2.inRange(hsv, np.array(p.alt), np.array(p.ust))
    return maske


def temizle(maske, k=None):
    k = k or cekirdek_boyu(maske)
    cekirdek = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))
    acik = cv2.morphologyEx(maske, cv2.MORPH_OPEN, cekirdek)
    return cv2.morphologyEx(acik, cv2.MORPH_CLOSE, cekirdek)


@dataclass
class Bilesen:
    maske: np.ndarray
    kutu: tuple
    alan: int


def bilesenler(maske, min_alan):
    n, etiket, ist, _ = cv2.connectedComponentsWithStats(maske, connectivity=8)
    sonuc = []
    for i in range(1, n):
        x, y, w, h, alan = (int(v) for v in ist[i])
        if alan >= min_alan:
            sonuc.append(Bilesen((etiket == i).astype(np.uint8) * 255, (x, y, w, h), alan))
    return sonuc


@dataclass
class SekilEsikleri:
    makine_min_oran: float = 0.02
    yelek_min_oran: float = 0.0002
    yelek_max_oran: float = 0.02
    yelek_min_dikeylik: float = 0.8
    cakisma_max: float = 0.5


def ayir(yelek_maske, makine_maske, sekil):
    toplam = yelek_maske.shape[0] * yelek_maske.shape[1]
    makineler = bilesenler(makine_maske, sekil.makine_min_oran * toplam)
    makine_alani = np.zeros_like(makine_maske)
    for m in makineler:
        makine_alani |= m.maske

    yelekler = []
    for b in bilesenler(yelek_maske, sekil.yelek_min_oran * toplam):
        _, _, w, h = b.kutu
        if b.alan > sekil.yelek_max_oran * toplam:
            continue
        if h / w < sekil.yelek_min_dikeylik:
            continue
        cakisma = np.count_nonzero(b.maske & makine_alani) / b.alan
        if cakisma > sekil.cakisma_max:
            continue
        yelekler.append(b)
    return yelekler, makineler


def yelekleri_bol(yelek, tepe_orani=0.6):
    maske = yelek.maske
    mesafe = cv2.distanceTransform(maske, cv2.DIST_L2, 5)
    tepe = (mesafe > tepe_orani * mesafe.max()).astype(np.uint8) * 255
    n, isaret = cv2.connectedComponents(tepe)
    if n - 1 <= 1:
        return [yelek]

    isaret = isaret + 1
    isaret[(maske > 0) & (tepe == 0)] = 0
    isaret = cv2.watershed(cv2.cvtColor(maske, cv2.COLOR_GRAY2BGR), isaret.astype(np.int32))

    parcalar = []
    for i in range(2, n + 1):
        parca = ((isaret == i) & (maske > 0)).astype(np.uint8) * 255
        parcalar.extend(bilesenler(parca, 1))
    return parcalar


def en_yakin(yelek, makine_maske):
    if not makine_maske.any():
        return float("inf"), None, None
    kaynak = np.where(makine_maske > 0, 0, 255).astype(np.uint8)
    mesafe, etiket = cv2.distanceTransformWithLabels(
        kaynak, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    ys, xs = np.nonzero(yelek.maske)
    i = int(np.argmin(mesafe[ys, xs]))
    makine_pikselleri = np.argwhere(kaynak == 0)
    my, mx = makine_pikselleri[etiket[ys[i], xs[i]] - 1]
    return float(mesafe[ys[i], xs[i]]), (int(xs[i]), int(ys[i])), (int(mx), int(my))


def seviye(norm, dikkat=3.0, tehlike=1.5):
    if norm <= tehlike:
        return "tehlike"
    if norm <= dikkat:
        return "dikkat"
    return "guvenli"


def cokgen_seviyesi(yelek, dikkat, tehlike):
    x, y, w, h = yelek.kutu
    nokta = (float(x + w / 2), float(y + h - 1))
    if cv2.pointPolygonTest(tehlike.reshape(-1, 1, 2), nokta, False) >= 0:
        return "tehlike"
    if cv2.pointPolygonTest(dikkat.reshape(-1, 1, 2), nokta, False) >= 0:
        return "dikkat"
    return "guvenli"
