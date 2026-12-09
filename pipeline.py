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
