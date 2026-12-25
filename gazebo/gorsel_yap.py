import math
from pathlib import Path

import cv2
import numpy as np

KLASOR = Path(__file__).with_name("gorsel")
KARO, ORTA = 10, 30  # metre


# Dokular
def gurultu(n, us, tohum, alt=1, ust=None):
    r = np.random.default_rng(tohum)
    f = np.hypot(np.fft.fftfreq(n)[:, None], np.fft.rfftfreq(n)[None]) * n
    g = np.where((f >= alt) & (f <= (ust or n)), np.maximum(f, 1) ** -us, 0)
    z = np.fft.irfft2(np.fft.rfft2(r.standard_normal((n, n))) * g, (n, n))
    return (z / z.std()).astype(np.float32)


def yaz(ad, rgb):
    cv2.imwrite(str(KLASOR / ad), np.clip(rgb * 255, 0, 255).astype(np.uint8)[..., ::-1],
                [cv2.IMWRITE_JPEG_QUALITY, 90])


def normal_yaz(ad, h, guc):
    dx = (np.roll(h, 1, 1) - np.roll(h, -1, 1)) * guc
    dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * guc
    n = np.dstack([dx, dy, np.ones_like(h)])
    yaz(ad, n / np.linalg.norm(n, axis=2, keepdims=True) / 2 + 0.5)


def toprak():
    n = 2048
    h = 0.5 * gurultu(n, 1.5, 1, 4) + 0.35 * gurultu(n, 0.7, 2, 40)
    tas = np.zeros((n, n), np.float32)
    r = np.random.default_rng(3)
    for _ in range(1500):
        x, y = r.integers(0, n, 2)
        a = r.uniform(1.5, 4) if r.random() < 0.93 else r.uniform(4, 9)
        renk, aci = r.uniform(0.5, 1), r.uniform(0, 180)
        for ox in (-n, 0, n):
            for oy in (-n, 0, n):
                if -10 < x + ox < n + 10 and -10 < y + oy < n + 10:
                    cv2.ellipse(tas, (int(x + ox), int(y + oy)), (int(a) + 1, int(a * 0.7) + 1), aci,
                                0, 360, renk, -1)
    tas = cv2.GaussianBlur(tas, (3, 3), 0)
    ton = 1 + 0.07 * h + 0.03 * gurultu(n, 1.2, 4, 3, 30)
    rgb = np.float32([0.69, 0.615, 0.51]) * ton[..., None]
    rgb = rgb * (1 - 0.5 * tas[..., None]) + np.float32([0.74, 0.71, 0.66]) * tas[..., None] * 0.5
    yaz("toprak.jpg", rgb)
    normal_yaz("toprak_n.jpg", h + 3 * tas, 0.35)
    return rgb


def orta_zemin(karo):
    n = 4096
    rgb = cv2.resize(np.tile(karo, (3, 3, 1)), (n, n), interpolation=cv2.INTER_AREA)
    iz = np.zeros((n, n), np.float32)
    px = n / ORTA

    def nokta(x, y):
        return (x + ORTA / 2) * px, (ORTA / 2 - y) * px

    def yol(xy, aralik, en, adim):
        xy = np.float32(xy)
        t = np.linspace(0, 1, 2000)
        k = np.linspace(0, 1, len(xy))
        p = np.column_stack([np.interp(t, k, xy[:, i]) for i in (0, 1)])
        c = np.ones(161) / 161
        p = np.column_stack([np.convolve(np.pad(p[:, i], 80, "edge"), c, "valid") for i in (0, 1)])
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
        for d in np.arange(0, s[-1], adim):
            q = np.array([np.interp(d, s, p[:, i]) for i in (0, 1)])
            q2 = np.array([np.interp(d + 0.05, s, p[:, i]) for i in (0, 1)])
            v = (q2 - q) / max(np.hypot(*(q2 - q)), 1e-6)
            m = np.array([-v[1], v[0]])
            for yan in (-1, 1):
                o = q + m * yan * aralik / 2
                kose = [nokta(*(o + m * a * en / 2 + v * b * adim * 0.27)) for a, b in
                        ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                cv2.fillPoly(iz, [np.int32(kose)], 1.0)

    yol([(-14, 0.3), (-8, 0.2), (0, 0), (2, 0)], 1.9, 0.5, 0.2)
    yol([(-13, 10), (-6, 9), (2, 10), (9, 8), (12, 0), (11, -12)], 1.8, 0.3, 0.12)
    yol([(-12, -12), (-4, -9), (5, -10), (13, -13)], 1.8, 0.3, 0.12)
    iz = cv2.GaussianBlur(iz, (0, 0), 2.5) * np.clip(0.75 + 0.3 * gurultu(n, 1.5, 7, 3, 80), 0, 1)
    nem = np.clip(gurultu(n, 2, 8, 2, 40) - 0.5, 0, 1.5) / 1.5
    e = np.abs(np.linspace(-1, 1, n))
    kenar = np.clip((1 - np.maximum(e[:, None], e[None])) / 0.15, 0, 1).astype(np.float32)
    koyu = 1 - kenar * np.maximum(0.2 * iz, 0.2 * cv2.GaussianBlur(nem, (0, 0), 6))
    yaz("orta.jpg", rgb * koyu[..., None])


def kirli(ad, renk, kir, miktar, tohum, n=1024, cizik=0):
    g = gurultu(n, 1.6, tohum, 2)
    k = np.clip((g - 1.1) * 0.5, 0, 1) * miktar + miktar * 0.12
    rgb = np.float32(renk) * (1 + 0.03 * gurultu(n, 0.8, tohum + 1, 20))[..., None]
    rgb = rgb * (1 - k[..., None]) + np.float32(kir) * k[..., None]
    r = np.random.default_rng(tohum)
    for _ in range(cizik):
        p = r.integers(0, n, 2)
        q = p + r.integers(-50, 50, 2)
        cv2.line(rgb, [int(i) for i in p], [int(i) for i in q], [float(c * 0.6) for c in renk], 1, cv2.LINE_AA)
    yaz(ad, rgb)


def tahta():
    n = 512
    y = np.linspace(0, 1, n)[:, None]
    damar = np.sin(60 * y + 1.5 * gurultu(n, 2, 31, 1, 20)) * 0.06 + 0.05 * gurultu(n, 1, 32, 10)
    yaz("tahta.jpg", np.float32([0.5, 0.38, 0.25]) * (1 + damar)[..., None])


# Ağ kurma
class Ag:
    def __init__(self):
        self.ucgen = []

    def dortgen(self, a, b, c, d):
        self.ucgen += [(a, b, c), (a, c, d)]

    def halkalar(self, h, kapak=True):
        h = [np.asarray(x, float) for x in h]
        n = len(h[0])
        for a, b in zip(h, h[1:]):
            for i in range(n):
                j = (i + 1) % n
                self.dortgen(a[i], a[j], b[j], b[i])
        if kapak:
            for x, ters in ((h[0], True), (h[-1], False)):
                m = x.mean(0)
                for i in range(n):
                    a, b = x[i], x[(i + 1) % n]
                    self.ucgen.append((m, b, a) if ters else (m, a, b))
        return self

    def elips(self, katlar, us=2.0, n=28):
        t = np.linspace(0, 2 * np.pi, n, endpoint=False)
        c, s = np.cos(t), np.sin(t)
        ux, uy = np.sign(c) * np.abs(c) ** (2 / us), np.sign(s) * np.abs(s) ** (2 / us)
        return self.halkalar([np.column_stack([x + a * ux, y + b * uy, np.full(n, z)])
                              for z, a, b, x, y in katlar])

    def boru(self, noktalar, yaricap, n=14):
        p = np.asarray(noktalar, float)
        r = np.broadcast_to(yaricap, len(p))
        t = np.linspace(0, 2 * np.pi, n, endpoint=False)
        h = []
        for i in range(len(p)):
            v = p[min(i + 1, len(p) - 1)] - p[max(i - 1, 0)]
            v = v / np.linalg.norm(v)
            e = np.array([0, 1.0, 0]) if abs(v[1]) < 0.9 else np.array([1.0, 0, 0])
            u = np.cross(e, v)
            u /= np.linalg.norm(u)
            w = np.cross(v, u)
            h.append(p[i] + r[i] * (np.cos(t)[:, None] * u + np.sin(t)[:, None] * w))
        return self.halkalar(h)

    def kure(self, m, r, n=20):
        a = np.linspace(-np.pi / 2 + 0.05, np.pi / 2 - 0.05, n // 2)
        return self.elips([(m[2] + r[2] * math.sin(i), r[0] * math.cos(i), r[1] * math.cos(i), m[0], m[1])
                           for i in a], n=n)

    def kutu(self, m, boy, pah=0.0, egim=0.0):
        a, b, c = np.asarray(boy, float) / 2
        p = pah

        def halka(z, k):
            x, y = a - k, b - k
            q = p if k == 0 else p * 0.5
            return [(x, -y + q, z), (x, y - q, z), (x - q, y, z), (-x + q, y, z),
                    (-x, y - q, z), (-x, -y + q, z), (-x + q, -y, z), (x - q, -y, z)]
        if p:
            h = [halka(-c, p), halka(-c + p, 0), halka(c - p, 0), halka(c, p)]
        else:
            h = [[(a, -b, z), (a, b, z), (-a, b, z), (-a, -b, z)] for z in (-c, c)]
        d = np.array([[math.cos(egim), 0, math.sin(egim)], [0, 1, 0], [-math.sin(egim), 0, math.cos(egim)]])
        return self.halkalar([np.asarray(x) @ d.T + m for x in h])

    def profil(self, xz, y0, y1):
        xz = np.asarray(xz, float)
        if np.sum(xz[:, 0] * np.roll(xz[:, 1], -1) - np.roll(xz[:, 0], -1) * xz[:, 1]) > 0:
            xz = xz[::-1]
        return self.halkalar([[(x, y, z) for x, z in xz] for y in (y0, y1)])

    def dondur(self, egim, m):
        d = np.array([[math.cos(egim), 0, math.sin(egim)], [0, 1, 0], [-math.sin(egim), 0, math.cos(egim)]])
        self.ucgen = [tuple(d @ np.asarray(k) + m for k in u) for u in self.ucgen]
        return self

    def kaydet(self, ad, olcek=1.0, yumusak=40):
        u = np.asarray(self.ucgen, float)
        n = np.cross(u[:, 1] - u[:, 0], u[:, 2] - u[:, 0])
        alan = np.linalg.norm(n, axis=1)
        u, n, alan = u[alan > 1e-10], n[alan > 1e-10], alan[alan > 1e-10]
        birim = n / alan[:, None]
        komsu = {}
        anahtar = np.round(u * 1e4).astype(int)
        for i, uc in enumerate(anahtar):
            for k in uc:
                komsu.setdefault(tuple(k), []).append(i)
        sinir = math.cos(math.radians(yumusak))
        satir, yuz, s = [], [], 0
        for i, uc in enumerate(u):
            eksen = int(np.argmax(np.abs(birim[i])))
            kalan = [e for e in (0, 1, 2) if e != eksen]
            for k, p in zip(anahtar[i], uc):
                j = np.array(komsu[tuple(k)])
                j = j[birim[j] @ birim[i] >= sinir]
                v = n[j].sum(0)
                v = v / np.linalg.norm(v)
                t = p[kalan] / olcek
                satir.append(f"v {p[0]:.4f} {p[1]:.4f} {p[2]:.4f}\nvt {t[0]:.4f} {t[1]:.4f}\n"
                             f"vn {v[0]:.4f} {v[1]:.4f} {v[2]:.4f}\n")
            yuz.append(f"f {s + 1}/{s + 1}/{s + 1} {s + 2}/{s + 2}/{s + 2} {s + 3}/{s + 3}/{s + 3}\n")
            s += 3
        (KLASOR / ad).write_text("".join(satir + yuz))


# İşçiler
def yelek_agi():
    return Ag().elips([(0.90, 0.13, 0.22, 0, 0), (1.2, 0.13, 0.22, 0, 0), (1.47, 0.13, 0.22, 0, 0),
                       (1.49, 0.12, 0.21, 0, 0), (1.50, 0.1, 0.18, 0, 0)], us=12, n=48)


def bas_agi(x, z):
    ten = Ag().kure((x, 0, z), (0.1, 0.085, 0.125))
    ten.boru([(x - 0.01, 0, z - 0.2), (x, 0, z - 0.05)], 0.055)
    b = Ag().elips([(z + 0.04 + 0.145 * math.sin(a), 0.135 * math.cos(a), 0.12 * math.cos(a), x, 0)
                    for a in np.linspace(0, 1.5, 9)])
    b.elips([(z + 0.03, 0.15, 0.125, x + 0.025, 0), (z + 0.045, 0.145, 0.12, x + 0.02, 0)])
    b.kutu((x, 0, z + 0.172), (0.14, 0.03, 0.03), 0.005)
    return ten, b


def isciler():
    yelek_agi().kaydet("isci_yelek.obj")
    s = Ag()
    for z in (1.05, 1.3):
        s.elips([(z - 0.025, 0.135, 0.225, 0, 0), (z + 0.025, 0.135, 0.225, 0, 0)], us=12, n=48)
    s.kaydet("isci_serit.obj")
    bacak, bot, el, kol = Ag(), Ag(), Ag(), Ag()
    for y, a in ((0.1, 0.15), (-0.1, -0.13)):
        bacak.boru([(0, y * 0.9, 0.93), (a * 0.45 + 0.03, y, 0.52), (a * 0.7, y, 0.3), (a, y, 0.1)],
                   [0.095, 0.075, 0.07, 0.065])
        bot.elips([(0.0, 0.14, 0.055, a + 0.05, y), (0.05, 0.14, 0.055, a + 0.05, y),
                   (0.1, 0.085, 0.052, a + 0.01, y), (0.17, 0.07, 0.065, a, y)], us=3)
    for y, a in ((0.28, -0.05), (-0.28, 0.05)):
        kol.boru([(0, y * 0.95, 1.46), (0, y, 1.4), (a * 0.5, y * 1.03, 1.17), (a, y * 1.03, 0.95)],
                 [0.055, 0.06, 0.05, 0.042])
        el.kure((a, y * 1.03, 0.9), (0.045, 0.035, 0.06), 12)
    kol.elips([(0.87, 0.115, 0.18, 0, 0), (0.95, 0.115, 0.18, 0, 0)], us=3)
    for ad, g in (("pantolon", bacak), ("bot", bot), ("kol", kol), ("eldiven", el)):
        g.kaydet(f"isci_{ad}.obj")
    ten, baret = bas_agi(0, 1.625)
    ten.kaydet("isci_ten.obj")
    baret.kaydet("isci_baret.obj")

    Ag().elips([(-0.25, 0.14, 0.22, 0, 0), (0.23, 0.14, 0.22, 0, 0), (0.24, 0.13, 0.21, 0, 0),
                (0.25, 0.11, 0.19, 0, 0)], us=12, n=48).dondur(0.5, (0.05, 0, 0.65)).kaydet("egik_yelek.obj")
    bacak, bot, el, kol = Ag(), Ag(), Ag(), Ag()
    for y in (0.12, -0.12):
        bacak.boru([(-0.1, y, 0.42), (0.2, y * 1.15, 0.36), (0.22, y * 1.15, 0.33)], [0.1, 0.08, 0.075])
        bacak.boru([(0.21, y * 1.15, 0.36), (0.0, y, 0.1)], [0.075, 0.065])
        bot.elips([(0.0, 0.14, 0.055, 0.05, y), (0.05, 0.14, 0.055, 0.05, y), (0.13, 0.075, 0.06, 0, y)], us=3)
        g = 1 if y > 0 else -1
        kol.boru([(0.22, 0.19 * g, 0.83), (0.31, 0.24 * g, 0.58), (0.38, 0.2 * g, 0.34)], [0.045, 0.045, 0.04])
        el.kure((0.39, 0.19 * g, 0.29), (0.045, 0.035, 0.05), 12)
    for ad, g in (("pantolon", bacak), ("bot", bot), ("kol", kol), ("eldiven", el)):
        g.kaydet(f"egik_{ad}.obj")
    ten, baret = bas_agi(0.28, 0.98)
    ten.kaydet("egik_ten.obj")
    baret.kaydet("egik_baret.obj")


# Ekskavatör
def ekskavator():
    sari, koyu, celik, cam, mil = Ag(), Ag(), Ag(), Ag(), Ag()
    for y in (0.95, -0.95):
        dis = 1 if y > 0 else -1
        t = np.linspace(-np.pi / 2, np.pi / 2, 9)
        ic = [(1.33 + 0.34 * math.cos(a), 0.4 + 0.34 * math.sin(a)) for a in t]
        ic += [(-1.33 - 0.34 * math.cos(a), 0.4 - 0.34 * math.sin(a)) for a in t]
        koyu.profil(ic, y - 0.19, y + 0.19)
        for x in np.arange(-1.3, 1.31, 0.165):
            for z in (0.03, 0.77):
                celik.kutu((x, y, z), (0.14, 0.5, 0.06), 0.012)
        for a in np.linspace(-1.2, 1.2, 6):
            for u in (1, -1):
                celik.kutu((u * (1.33 + 0.35 * math.cos(a)), y, 0.4 + 0.35 * math.sin(a)), (0.05, 0.5, 0.14),
                           0.01, -u * a)
        for x, r in ((1.33, 0.25), (-1.33, 0.25), (-0.8, 0.1), (-0.4, 0.1), (0, 0.1), (0.4, 0.1), (0.8, 0.1)):
            z = 0.4 if r > 0.2 else 0.2
            celik.boru([(x, y + dis * 0.15, z), (x, y + dis * 0.215, z)], r, 20)
            sari.boru([(x, y + dis * 0.2, z), (x, y + dis * 0.235, z)], r * 0.45, 14)
        sari.kutu((0, y + dis * 0.19, 0.42), (1.9, 0.05, 0.2), 0.02)
    celik.kutu((0, 0, 0.72), (1.5, 1.5, 0.3), 0.04)
    koyu.boru([(0, 0, 0.8), (0, 0, 1.0)], 0.62, 32)

    sari.kutu((-0.45, 0, 1.08), (2.1, 2.0, 0.16), 0.03)
    sari.kutu((-0.2, -0.5, 1.5), (1.55, 0.98, 0.76), 0.06)
    sari.kutu((-0.6, 0.5, 1.5), (0.75, 0.96, 0.76), 0.06)
    koyu.elips([(1.03, 0.36, 0.99, -1.14, 0), (1.12, 0.36, 1.0, -1.14, 0), (1.8, 0.36, 1.0, -1.14, 0),
                (1.9, 0.31, 0.95, -1.12, 0)], us=4, n=40)
    for z in np.arange(1.3, 1.75, 0.07):
        koyu.kutu((-0.35, -0.99, z), (0.75, 0.02, 0.035))
        koyu.kutu((-0.6, 0.98, z), (0.5, 0.02, 0.035))
    koyu.boru([(-0.55, -0.3, 1.85), (-0.55, -0.3, 2.15), (-0.62, -0.3, 2.25)], 0.045)
    koyu.kutu((0.33, -0.99, 1.45), (0.35, 0.02, 0.4), 0.005)

    # Kabin
    x0, x1, y0, y1 = -0.2, 0.9, 0.05, 0.95
    sari.kutu((0.35, 0.5, 1.4), (1.1, 0.9, 0.4), 0.03)
    sari.kutu((0.35, 0.5, 2.75), (1.1, 0.9, 0.1), 0.03)
    for x in (x0 + 0.04, x1 - 0.04, 0.25):
        for y in (y0 + 0.04, y1 - 0.04):
            koyu.kutu((x, y, 2.15), (0.07, 0.07, 1.14), 0.01)
    cam.kutu((0.35, 0.5, 2.15), (1.04, 0.84, 1.12), 0.01)
    koyu.boru([(0.6, 0.97, 1.7), (0.6, 0.99, 1.75), (0.6, 0.99, 2.1), (0.6, 0.97, 2.15)], 0.012, 8)

    # Bom ve kol
    e = -0.55
    bom = np.array([1.75, -0.45, 2.2])
    v, dik = np.array([math.cos(e), 0, -math.sin(e)]), np.array([math.sin(e), 0, math.cos(e)])
    sari.kutu(bom, (2.5, 0.28, 0.38), 0.015, e)
    kol, ke = np.array([3.2, -0.45, 2.1]), 0.25
    kv = np.array([math.sin(ke), 0, math.cos(ke)])
    sari.kutu(kol, (0.26, 0.24, 1.9), 0.012, ke)
    uc, ust = bom + v * 1.15, kol + kv * 0.8
    sari.boru([uc, ust], 0.1, 4)
    yan = np.array([0, 1.0, 0])
    for m, r, d in ((bom - v * 1.15, 0.12, 0.16), (bom + v * 1.15, 0.09, 0.15), (kol - kv * 0.87, 0.07, 0.15),
                    (kol + kv * 0.6, 0.07, 0.14)):
        mil.boru([m - yan * d, m + yan * d], r, 20)
    for k in (-0.35, 0.35):
        sari.kutu(bom + v * k - yan * 0.145, (0.5, 0.012, 0.2), 0, e)
    s0 = bom - v * 0.9 - dik * 0.1 - yan * 0.2
    s1 = bom + v * 0.75 + dik * 0.05 - yan * 0.2
    koyu.boru([s0, s0 + (s1 - s0) * 0.6], 0.05)
    mil.boru([s0 + (s1 - s0) * 0.6, s1], 0.03)
    s0, s1 = kol + kv * 0.7 - yan * 0.17, kol - kv * 0.7 - yan * 0.17
    koyu.boru([s0, s0 + (s1 - s0) * 0.6], 0.045)
    mil.boru([s0 + (s1 - s0) * 0.6, s1], 0.027)

    # Kova
    t = np.linspace(0.1, 1.0, 12) * np.pi
    dis = [(2.95 + 0.29 * math.sin(a) ** 0.8, 1.0 + 0.265 * math.cos(a)) for a in t]
    ic = [(2.95 + (x - 2.95) * 0.88, 1.0 + (z - 1.0) * 0.88) for x, z in dis]
    celik.profil(dis + [(2.7, 0.735), (2.7, 0.765)] + ic[::-1] + [(2.7, 1.22), (2.7, 1.25)], -0.83, -0.07)
    for y in (-0.84, -0.06):
        celik.profil(dis + [(2.7, 0.735), (2.7, 1.25)], y - 0.01, y + 0.01)
    for y in np.linspace(-0.8, -0.1, 5):
        mil.kutu((2.7, y, 0.75), (0.1, 0.07, 0.04), 0.008)
    celik.kutu((3.0, -0.45, 1.24), (0.3, 0.3, 0.07), 0.01)
    for ad, g in (("sari", sari), ("koyu", koyu), ("celik", celik), ("cam", cam), ("mil", mil)):
        g.kaydet(f"eks_{ad}.obj", 1.5)


# Çevre
def yigin(ad, r, tohum):
    n, g = 64, gurultu(64, 1.4, tohum, 2, 16)
    x = np.linspace(-1.3 * r, 1.3 * r, n)
    X, Y = np.meshgrid(x, x)
    d = np.hypot(X, Y) / r * (1 + 0.05 * g)
    Z = r * np.where(d < 1, np.clip(1 - d ** 1.7, 0, 1) ** 0.75 * (1 + 0.05 * g), 0)
    Z = cv2.GaussianBlur(Z.astype(np.float32), (3, 3), 0) - 0.02
    p = np.dstack([X, Y, Z])
    a = Ag()
    for i in range(n - 1):
        for j in range(n - 1):
            if Z[i:i + 2, j:j + 2].max() > 0:
                a.dortgen(p[i, j], p[i, j + 1], p[i + 1, j + 1], p[i + 1, j])
    a.kaydet(ad, 4, 80)


def oluklu(a, x0, x1, y, z0, z1, yon, adim=0.14, der=0.035):
    p, x, i = [], x0, 0
    while x < x1:
        p += [(x, der * (i % 2)), (min(x + adim * 0.7, x1), der * (i % 2))]
        x, i = x + adim, i + 1
    for (xa, da), (xb, db) in zip(p, p[1:]):
        k = [(xa, y + yon * da, z0), (xb, y + yon * db, z0), (xb, y + yon * db, z1), (xa, y + yon * da, z1)]
        a.dortgen(*(k if yon < 0 else k[::-1]))


def cevre():
    yigin("yigin_1.obj", 1.8, 41)
    yigin("yigin_2.obj", 2.4, 42)

    k, c = Ag(), Ag()
    k.kutu((0, 0, 1.3), (5.9, 2.28, 2.5))
    oluklu(k, -2.95, 2.95, -1.15, 0.1, 2.5, -1)
    oluklu(k, -2.95, 2.95, 1.15, 0.1, 2.5, 1)
    for y in (-1.15, 1.15):
        for z in (0.07, 2.53):
            k.kutu((0, y, z), (6, 0.1, 0.14), 0.01)
        for x in (-2.95, 2.95):
            k.kutu((x, y, 1.3), (0.12, 0.12, 2.6), 0.01)
    for x in (1.6, 2.4):
        c.kutu((x, -1.2, 1.3), (0.04, 0.04, 2.2))
    k.kaydet("konteyner.obj", 3)
    c.kaydet("konteyner_detay.obj")

    d = Ag()
    for y in np.arange(-6, 6.1, 2):
        d.halkalar([[(x, y0, z) for x, z in ((-0.3, 0), (-0.3, 0.12), (-0.1, 0.4), (-0.08, 0.9), (0.08, 0.9),
                                             (0.1, 0.4), (0.3, 0.12), (0.3, 0))] for y0 in (y - 0.96, y + 0.96)])
    d.kaydet("bariyer.obj", 2)

    b = Ag()
    for s, (y, z) in enumerate([(i * 0.42, 0.2) for i in range(5)] + [(0.21 + i * 0.42, 0.56) for i in range(4)]
                               + [(0.42 + i * 0.42, 0.92) for i in range(3)]):
        t = np.linspace(0, 2 * np.pi, 20, endpoint=False)
        h = [[(x, y + r * math.cos(a), z + r * math.sin(a)) for a in t]
             for x, r in ((-1.5, 0.16), (-1.5, 0.2), (1.5, 0.2), (1.5, 0.16), (-1.5, 0.16))]
        b.halkalar(h, False)
    b.kaydet("borular.obj", 2)

    t, g = Ag(), Ag()
    for x in (0, 1.5):
        for i in range(5):
            t.kutu((x, -0.48 + i * 0.24, 0.13), (1.1, 0.14, 0.03))
        for y in (-0.48, 0, 0.48):
            t.kutu((x, y, 0.06), (1.1, 0.1, 0.1))
        for kat in range(5 if x else 3):
            for i in range(4):
                for j in range(3):
                    g.kutu((x - 0.39 + i * 0.26, -0.36 + j * 0.36, 0.25 + kat * 0.2), (0.25, 0.35, 0.19), 0.006)
    for i in range(14):
        t.kutu((0.7 + 0.02 * (i % 3), 2 + (i % 5) * 0.24, 0.05 + (i // 5) * 0.06), (3, 0.2, 0.05))
    t.kaydet("tahta.obj", 1)
    g.kaydet("briket.obj", 1)

    for ad, z0, r0, z1, r1 in (("koni", 0.04, 0.14, 0.7, 0.025),):
        Ag().kutu((0, 0, 0.02), (0.38, 0.38, 0.04), 0.008).elips(
            [(z0, r0, r0, 0, 0), (z1, r1, r1, 0, 0)]).kaydet(f"{ad}.obj")
        Ag().elips([(0.3, 0.101, 0.101, 0, 0), (0.45, 0.075, 0.075, 0, 0)]).kaydet(f"{ad}_serit.obj")

    c, p = Ag(), Ag()
    oluklu(c, -27, 27, 0, 0.15, 2.2, -1, 0.3, 0.05)
    for x in np.arange(-27, 27.1, 3):
        p.kutu((x, 0.08, 1.15), (0.08, 0.08, 2.3))
    p.kutu((0, 0.04, 2.2), (54, 0.06, 0.06))
    c.kaydet("cit.obj", 4)
    p.kaydet("cit_direk.obj")

    b = Ag()
    for kat in range(5):
        b.kutu((0, 0, 3.2 * kat + 3.1), (16, 9, 0.25))
        for x in np.linspace(-7.6, 7.6, 5):
            for y in (-4.1, 0, 4.1):
                b.kutu((x, y, 3.2 * kat + 1.5), (0.4, 0.4, 3.2))
    for x in (-5.7, 1.9):
        for kat in range(3):
            b.kutu((x, -4.1, 3.2 * kat + 1.5), (3.4, 0.15, 3.2))
    b.kaydet("bina.obj", 4)

    a, v = Ag(), Ag()
    r = np.random.default_rng(5)
    v.boru([(0, 0, 0), (0.05, 0, 1.5), (0, 0.1, 3)], [0.18, 0.13, 0.08])
    for _ in range(90):
        m = r.normal(0, 1, 3)
        m = m / np.linalg.norm(m) * r.uniform(0.5, 1) * (1.5, 1.5, 1.3) + (0, 0, 4)
        s = r.uniform(0.25, 0.5)
        a.kure(m, (s, s, s * 0.8), 8)
    a.kaydet("agac_yaprak.obj", 2)
    v.kaydet("agac_govde.obj")


def zemin():
    def duz(a, x0, x1, y0, y1):
        a.dortgen((x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0))
    y = ORTA / 2
    a = Ag()
    duz(a, 0, ORTA, 0, ORTA)
    a.kaydet("orta.obj", ORTA)
    a, b = Ag(), 85
    for k in ((-b, b, y, b), (-b, b, -b, -y), (-b, -y, -y, y), (y, b, -y, y)):
        duz(a, *k)
    # Karo sınırı
    a.ucgen = [tuple(np.add(p, (y, y, 0)) for p in u) for u in a.ucgen]
    a.kaydet("dis.obj", KARO)


def uret():
    KLASOR.mkdir(exist_ok=True)
    orta_zemin(toprak())
    kirli("sari.jpg", (0.95, 0.6, 0.05), (0.4, 0.33, 0.25), 0.55, 11, cizik=60)
    kirli("koyu.jpg", (0.1, 0.1, 0.11), (0.3, 0.26, 0.21), 0.5, 13)
    kirli("celik.jpg", (0.36, 0.36, 0.37), (0.38, 0.3, 0.23), 0.8, 15, cizik=150)
    kirli("beton.jpg", (0.6, 0.59, 0.56), (0.4, 0.37, 0.33), 0.6, 17)
    kirli("konteyner.jpg", (0.15, 0.3, 0.5), (0.33, 0.2, 0.13), 0.6, 19, cizik=40)
    kirli("cit.jpg", (0.74, 0.77, 0.8), (0.5, 0.45, 0.4), 0.2, 21)
    kirli("yaprak.jpg", (0.27, 0.38, 0.2), (0.15, 0.22, 0.11), 0.9, 23)
    kirli("kumas.jpg", (0.1, 0.12, 0.25), (0.3, 0.27, 0.23), 0.35, 25, 512)
    tahta()
    isciler()
    ekskavator()
    cevre()
    zemin()


if __name__ == "__main__":
    uret()
    print(KLASOR)
