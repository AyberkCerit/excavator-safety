import json
from dataclasses import asdict, dataclass, field, replace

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


def profil_cikar(ornekler, ad, s_min=100, v_min=100, yuzdelik=(5, 95), h_aralik=(0, 180)):
    pikseller = []
    for bgr, (x, y, w, h) in ornekler:
        hsv = cv2.cvtColor(bgr[y:y + h, x:x + w], cv2.COLOR_BGR2HSV).reshape(-1, 3)
        secim = (hsv[:, 1] >= s_min) & (hsv[:, 2] >= v_min)
        secim &= (hsv[:, 0] >= h_aralik[0]) & (hsv[:, 0] < h_aralik[1])
        pikseller.append(hsv[secim])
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


def _hucre(hsv, bolme):
    h = hsv[..., 0].astype(np.intp) * bolme[0] // 180
    s = hsv[..., 1].astype(np.intp) * bolme[1] // 256
    v = hsv[..., 2].astype(np.intp) * bolme[2] // 256
    return (h * bolme[1] + s) * bolme[2] + v


def sayim(bgr, maske, bolme=(30, 32, 32)):
    hucre = _hucre(cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV), bolme).ravel()
    n = bolme[0] * bolme[1] * bolme[2]
    sinif = np.bincount(hucre[maske.ravel() > 0], minlength=n)
    return sinif, np.bincount(hucre, minlength=n)


def oran_yap(sinif, tum, bolme=(30, 32, 32), min_sayi=20):
    oran = np.where(tum >= min_sayi, sinif / np.maximum(tum, 1), 0)
    return oran.reshape(bolme).astype(np.float32)


def oran_histogrami(ornekler, bolme=(30, 32, 32), min_sayi=20):
    sinif = tum = 0
    for bgr, maske in ornekler:
        s, t = sayim(bgr, maske, bolme)
        sinif, tum = sinif + s, tum + t
    return oran_yap(sinif, tum, bolme, min_sayi)


def geri_izdusum(bgr, oran, esik=0.3):
    hucre = _hucre(cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV), oran.shape)
    return np.where(oran.ravel()[hucre] >= esik, 255, 0).astype(np.uint8)


def histerezis_izdusum(bgr, oran, dusuk, yuksek):
    hucre = _hucre(cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV), oran.shape)
    deger = oran.ravel()[hucre]
    zayif = (deger >= dusuk).astype(np.uint8)
    n, etiket = cv2.connectedComponents(zayif, connectivity=8)
    tut = np.zeros(n, bool)
    tut[np.unique(etiket[deger >= yuksek])] = True
    tut[0] = False
    return np.where(tut[etiket], 255, 0).astype(np.uint8)


def ucgensellik(maske):
    noktalar = cv2.findNonZero(maske)
    alan, _ = cv2.minEnclosingTriangle(cv2.convexHull(noktalar))
    return np.count_nonzero(maske) / max(alan, 1)


def modeli_kaydet(oranlar, yol):
    np.savez_compressed(yol, **oranlar)


def modeli_yukle(yol):
    with np.load(yol) as d:
        return {k: d[k] for k in d.files}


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


def kapat(maske, k, kat):
    if kat <= 1:
        return maske
    k = int(k * kat)
    k += 1 - k % 2
    cekirdek = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))
    return cv2.morphologyEx(maske, cv2.MORPH_CLOSE, cekirdek)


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
    yelek_min_oran: float = 0.001
    yelek_max_oran: float = 0.35
    yelek_min_dikeylik: float = 0.5
    cakisma_max: float = 0.5
    yelek_birlestirme: float = 0.25
    makine_birlestirme: float = 0.25
    parca_min_oran: float = 0.0002
    ucgen_max: float = 0.75


def _yakin(a, b, oran):
    ax, ay, aw, ah = a.kutu
    bx, by, bw, bh = b.kutu
    dx = max(0, max(ax, bx) - min(ax + aw, bx + bw))
    dy = max(0, max(ay, by) - min(ay + ah, by + bh))
    olcu = oran * max(ah, bh)
    return dx <= olcu and dy <= olcu


def birlestir(parcalar, oran):
    if oran <= 0 or len(parcalar) < 2:
        return parcalar
    ata = list(range(len(parcalar)))

    def bul(i):
        while ata[i] != i:
            ata[i] = ata[ata[i]]
            i = ata[i]
        return i

    for i in range(len(parcalar)):
        for j in range(i + 1, len(parcalar)):
            if _yakin(parcalar[i], parcalar[j], oran):
                ata[bul(i)] = bul(j)
    gruplar = {}
    for i, p in enumerate(parcalar):
        gruplar.setdefault(bul(i), []).append(p)

    sonuc = []
    for grup in gruplar.values():
        maske = grup[0].maske.copy()
        for p in grup[1:]:
            maske |= p.maske
        x0 = min(p.kutu[0] for p in grup)
        y0 = min(p.kutu[1] for p in grup)
        x1 = max(p.kutu[0] + p.kutu[2] for p in grup)
        y1 = max(p.kutu[1] + p.kutu[3] for p in grup)
        sonuc.append(Bilesen(maske, (x0, y0, x1 - x0, y1 - y0), sum(p.alan for p in grup)))
    return sonuc


def _nesneler(maske, min_oran, birlestirme, parca_min_oran):
    toplam = maske.shape[0] * maske.shape[1]
    parcalar = bilesenler(maske, min(min_oran, parca_min_oran) * toplam)
    return [b for b in birlestir(parcalar, birlestirme) if b.alan >= min_oran * toplam]


def ayir(yelek_maske, makine_maske, sekil):
    toplam = yelek_maske.shape[0] * yelek_maske.shape[1]
    makineler = _nesneler(makine_maske, sekil.makine_min_oran, sekil.makine_birlestirme,
                          sekil.parca_min_oran)
    makine_alani = np.zeros_like(makine_maske)
    for m in makineler:
        makine_alani |= m.maske

    yelekler = []
    for b in _nesneler(yelek_maske, sekil.yelek_min_oran, sekil.yelek_birlestirme,
                       sekil.parca_min_oran):
        _, _, w, h = b.kutu
        if b.alan > sekil.yelek_max_oran * toplam:
            continue
        if h / w < sekil.yelek_min_dikeylik:
            continue
        if sekil.ucgen_max < 1.0 and ucgensellik(b.maske) >= sekil.ucgen_max:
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


def kameraya_uzaklik(boy, goruntu_boyu, ayar):
    return ayar.odak * ayar.yelek_boyu * goruntu_boyu / boy


def yerden_uzaklik(kutu, boyut, ayar):
    # Bakış yönü
    boy, en = boyut
    x, y, w, h = kutu
    f = ayar.odak * boy
    sag, asagi = (x + w / 2 - en / 2) / f, (y + h - boy / 2) / f
    c, s = np.cos(ayar.kamera_egim), np.sin(ayar.kamera_egim)
    ileri, inis = c - asagi * s, s + asagi * c
    if inis <= 0.02:
        return None

    # Yelek altı
    t = (ayar.kamera_yukseklik - ayar.yelek_alti) / inis
    return float(t * np.hypot(ileri, sag))


def kamera_uzakligi(kutu, boyut, ayar):
    if ayar.kamera_yukseklik is not None:
        metre = yerden_uzaklik(kutu, boyut, ayar)
        if metre is not None:
            return metre
    return kameraya_uzaklik(kutu[3], boyut[0], ayar)


def cokgen_seviyesi(yelek, dikkat, tehlike):
    x, y, w, h = yelek.kutu
    nokta = (float(x + w / 2), float(y + h - 1))
    if cv2.pointPolygonTest(tehlike.reshape(-1, 1, 2), nokta, False) >= 0:
        return "tehlike"
    if cv2.pointPolygonTest(dikkat.reshape(-1, 1, 2), nokta, False) >= 0:
        return "dikkat"
    return "guvenli"


SIRA = {"belirsiz": -1, "guvenli": 0, "dikkat": 1, "tehlike": 2}
RENK = {"tehlike": (0, 0, 255), "dikkat": (0, 140, 255), "guvenli": (0, 180, 0)}


@dataclass
class Ayar:
    profiller: dict
    sekil: SekilEsikleri = field(default_factory=SekilEsikleri)
    dikkat: float = 3.0
    tehlike: float = 1.5
    on_isleme: bool = True
    yumusatma: bool = True
    morfoloji: bool = True
    watershed: bool = False
    yelek_kapama: float = 1.0
    makine_kapama: float = 1.0
    oranlar: dict | None = None
    yelek_onceligi: bool = True
    yelek_tohum_esik: float | None = 0.6
    oran_esikleri: dict = field(default_factory=lambda: {"yelek": 0.4, "makine": 0.4})
    makine_renk: tuple | None = ((8, 40, 0), (35, 255, 255))
    mod: str = "dis"
    cokgenler: dict | None = None
    yelek_boyu: float = 0.6
    odak: float = 1.0
    dikkat_m: float = 6.0
    tehlike_m: float = 3.0
    renk_suzgeci: bool = True
    kamera_yukseklik: float | None = None
    kamera_egim: float = 0.0
    yelek_alti: float = 0.9


@dataclass
class Sonuc:
    ara: dict
    yelekler: list
    makineler: list
    uyarilar: list
    genel_seviye: str
    uygulanan: list


def bgr_yap(goruntu):
    if goruntu.ndim == 2:
        return cv2.cvtColor(goruntu, cv2.COLOR_GRAY2BGR)
    if goruntu.shape[2] == 4:
        return cv2.cvtColor(goruntu, cv2.COLOR_BGRA2BGR)
    return goruntu


def renk_maskesi(bgr, ayar, sinif):
    if ayar.oranlar and sinif in ayar.oranlar:
        if sinif == "yelek" and ayar.yelek_tohum_esik:
            return histerezis_izdusum(bgr, ayar.oranlar[sinif], ayar.oran_esikleri[sinif],
                                      ayar.yelek_tohum_esik)
        maske = geri_izdusum(bgr, ayar.oranlar[sinif], ayar.oran_esikleri[sinif])
        if sinif == "makine" and ayar.makine_renk:
            hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
            maske &= cv2.inRange(hsv, *(np.array(u) for u in ayar.makine_renk))
        return maske
    return hsv_maske(bgr, ayar.profiller[sinif])


def alan_bilesenleri(alanlar, boyut):
    sonuc = []
    for a in alanlar:
        maske = np.zeros(boyut, np.uint8)
        cv2.fillPoly(maske, [np.array(a, np.int32)], 255)
        sonuc.append(Bilesen(maske, cv2.boundingRect(maske), int(np.count_nonzero(maske))))
    return sonuc


def cimen_mi(kutu, en, ton, parlaklik):
    x, _, w, h = kutu
    kenarda = x <= 2 or x + w >= en - 2
    return kenarda and w / h > 0.9 and ton >= 36 and parlaklik < 215


def kol_mu(kutu, ton, sapma):
    _, _, w, h = kutu
    return w / h < 0.3 and ton < 24 and sapma < 9


def yelek_disi(bgr, renk_m, yelek, los=False):
    x, y, w, h = yelek.kutu
    dilim = np.s_[y:y + h, x:x + w]
    secili = (yelek.maske[dilim] > 0) & (renk_m[dilim] > 0)
    if not secili.any():
        return False
    hsv = cv2.cvtColor(bgr[dilim], cv2.COLOR_BGR2HSV)[secili]
    ton, parlaklik = np.median(hsv[:, 0]), np.median(hsv[:, 2])
    isci_payi = ((hsv[:, 0] < 30) | (hsv[:, 2] >= 235)).mean()
    cimen = not los and isci_payi < 0.05 and cimen_mi(yelek.kutu, bgr.shape[1], ton, parlaklik)
    return cimen or kol_mu(yelek.kutu, ton, hsv[:, 2].std())


def isle(goruntu, ayar, alanlar=None):
    # Giriş
    bgr = bgr_yap(goruntu)
    uygulanan = []
    on = bgr
    if ayar.on_isleme:
        on, uygulanan = on_isle(bgr)
    yumusak = yumusat(on) if ayar.yumusatma else on

    # Maske
    yelek_m = renk_maskesi(yumusak, ayar, "yelek")
    makine_m = renk_maskesi(yumusak, ayar, "makine")
    if ayar.yelek_onceligi:
        makine_m = cv2.bitwise_and(makine_m, cv2.bitwise_not(yelek_m))
    if ayar.mod in ("makine_ustu", "kamera") or alanlar:
        makine_m = np.zeros_like(makine_m)
    k = cekirdek_boyu(bgr)
    temiz_yelek, temiz_makine = yelek_m, makine_m
    if ayar.morfoloji:
        temiz_yelek, temiz_makine = temizle(yelek_m, k), temizle(makine_m, k)
    temiz_yelek = kapat(temiz_yelek, k, ayar.yelek_kapama)
    temiz_makine = kapat(temiz_makine, k, ayar.makine_kapama)
    yelekler, makineler = ayir(temiz_yelek, temiz_makine, ayar.sekil)
    if alanlar:
        makineler = alan_bilesenleri(alanlar, bgr.shape[:2])
        temiz_makine = np.bitwise_or.reduce([m.maske for m in makineler])
    if ayar.watershed:
        yelekler = [p for y in yelekler for p in yelekleri_bol(y)]

    if ayar.mod == "kamera" and ayar.renk_suzgeci:
        yelekler = [y for y in yelekler if not yelek_disi(bgr, yelek_m, y, bool(uygulanan))]

    # Uyarı
    uyarilar = []
    if ayar.mod == "makine_ustu":
        for y in yelekler:
            uyarilar.append((cokgen_seviyesi(y, ayar.cokgenler["dikkat"],
                                             ayar.cokgenler["tehlike"]), None, None, None))
    elif ayar.mod == "kamera":
        for y in yelekler:
            metre = kamera_uzakligi(y.kutu, bgr.shape[:2], ayar)
            uyarilar.append((seviye(metre, ayar.dikkat_m, ayar.tehlike_m), metre, None, None))
    elif makineler:
        makine_alani = np.zeros_like(temiz_makine)
        for m in makineler:
            makine_alani |= m.maske
        for y in yelekler:
            mesafe, p1, p2 = en_yakin(y, makine_alani)
            norm = mesafe / y.kutu[3]
            uyarilar.append((seviye(norm, ayar.dikkat, ayar.tehlike), norm, p1, p2))
    genel = max((u[0] for u in uyarilar), key=SIRA.get, default="belirsiz")

    sonuc = Sonuc({"orijinal": bgr, "on_islenmis": on, "yelek_maske": yelek_m,
                   "makine_maske": makine_m, "temiz_yelek": temiz_yelek,
                   "temiz_makine": temiz_makine}, yelekler, makineler, uyarilar, genel, uygulanan)
    sonuc.ara["sonuc"] = ciz(bgr, sonuc, ayar, alanlar)
    return sonuc


def _ortusme(a, b):
    en = min(a[0] + a[2], b[0] + b[2]) - max(a[0], b[0])
    boy = min(a[1] + a[3], b[1] + b[3]) - max(a[1], b[1])
    return max(0, en) * max(0, boy) / min(a[2] * a[3], b[2] * b[3])


class UzaklikYumusatici:
    def __init__(self, pencere=15, esik=0.3):
        self.pencere, self.esik = pencere, esik
        self.izler = []

    def uygula(self, sonuc, ayar):
        # Eşleştir
        kutular = [y.kutu for y in sonuc.yelekler]
        ciftler = sorted(((_ortusme(k, iz["kutu"]), i, j) for i, k in enumerate(kutular)
                          for j, iz in enumerate(self.izler)), reverse=True)
        es = {}
        for oran, i, j in ciftler:
            if oran >= self.esik and i not in es and j not in es.values():
                es[i] = j
        eski = self.izler
        self.izler = [dict(iz, kayip=iz["kayip"] + 1) for j, iz in enumerate(eski)
                      if j not in es.values() and iz["kayip"] + 1 < self.pencere]

        # Ortanca
        uyarilar = []
        for i, kutu in enumerate(kutular):
            onceki = eski[es[i]]["metreler"] if i in es else []
            metreler = (onceki + [sonuc.uyarilar[i][1]])[-self.pencere:]
            self.izler.append({"kutu": kutu, "metreler": metreler, "kayip": 0})
            kisa = metreler[-max(3, self.pencere // 3):]
            metre = float(min(np.median(metreler), np.median(kisa)))
            uyarilar.append((seviye(metre, ayar.dikkat_m, ayar.tehlike_m), metre, None, None))
        genel = max((u[0] for u in uyarilar), key=SIRA.get, default="belirsiz")
        yeni = replace(sonuc, uyarilar=uyarilar, genel_seviye=genel, ara=dict(sonuc.ara))
        yeni.ara["sonuc"] = ciz(sonuc.ara["orijinal"], yeni, ayar)
        return yeni


def eksik_yazisi(yelekler, makineler, mod="dis"):
    if mod != "dis":
        return "yelek bulunamadi"
    eksik = [ad for ad, liste in (("makine", makineler), ("yelek", yelekler)) if not liste]
    return " ve ".join(eksik) + " bulunamadi"


def ciz(bgr, sonuc, ayar=None, alanlar=None):
    cikti = bgr.copy()
    kalin = max(2, cekirdek_boyu(bgr) // 2)
    olcek = max(0.6, min(bgr.shape[:2]) / 640)
    if ayar is not None and ayar.mod == "makine_ustu":
        for ad in ("dikkat", "tehlike"):
            cv2.polylines(cikti, [ayar.cokgenler[ad].reshape(-1, 1, 2)], True, RENK[ad], kalin)
    for a in alanlar or ():
        cv2.polylines(cikti, [np.array(a, np.int32)], True, (255, 0, 0), kalin)
    for m in () if alanlar else sonuc.makineler:
        x, y, w, h = m.kutu
        cv2.rectangle(cikti, (x, y), (x + w, y + h), (255, 0, 0), kalin)
    uyarilar = sonuc.uyarilar or [(None, None, None, None)] * len(sonuc.yelekler)
    for yelek, (sev, uzak, p1, p2) in zip(sonuc.yelekler, uyarilar):
        x, y, w, h = yelek.kutu
        renk = RENK.get(sev, (0, 255, 0))
        cv2.rectangle(cikti, (x, y), (x + w, y + h), renk, kalin)
        if p1 is not None:
            cv2.line(cikti, p1, p2, renk, kalin)
        if ayar is not None and ayar.mod == "kamera":
            for r, k in (((0, 0, 0), kalin + 2), (renk, max(1, kalin - 1))):
                cv2.putText(cikti, f"{uzak:.1f} m", (x, max(y - 6, 14)), cv2.FONT_HERSHEY_SIMPLEX,
                            olcek, r, k, cv2.LINE_AA)
    if sonuc.genel_seviye == "belirsiz":
        yazi, renk = eksik_yazisi(sonuc.yelekler, sonuc.makineler, ayar.mod if ayar else "dis"), (200, 200, 200)
    else:
        yazi, renk = sonuc.genel_seviye.upper(), RENK[sonuc.genel_seviye]
    for r, k in (((0, 0, 0), kalin + 4), (renk, kalin)):
        cv2.putText(cikti, yazi, (10, int(35 * olcek)), cv2.FONT_HERSHEY_SIMPLEX,
                    olcek, r, k, cv2.LINE_AA)
    return cikti
