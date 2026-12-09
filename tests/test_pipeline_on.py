import cv2
import numpy as np

import pipeline as pl


def hsv_goruntu(h, s, v, boy=(64, 64)):
    hsv = np.zeros((*boy, 3), np.uint8)
    hsv[..., 0], hsv[..., 1], hsv[..., 2] = h, s, v
    return cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)


def test_incele_alanlar():
    bilgi = pl.incele(hsv_goruntu(25, 200, 100, (30, 40)))
    assert bilgi["boyut"] == (30, 40)
    assert abs(bilgi["v_ort"] - 100) < 1
    assert bilgi["v_hist"].shape == (256,)
    assert bilgi["v_hist"].sum() == 30 * 40


def test_on_isle_los_goruntu():
    bgr = hsv_goruntu(25, 220, 40)
    cikti, uygulanan = pl.on_isle(bgr)
    assert "gama" in uygulanan
    once = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    sonra = cv2.cvtColor(cikti, cv2.COLOR_BGR2HSV)
    assert sonra[..., 2].mean() > once[..., 2].mean()
    assert np.abs(sonra[..., 0].astype(int) - once[..., 0].astype(int)).max() <= 2


def test_on_isle_iyi_goruntu():
    hsv = np.zeros((64, 64, 3), np.uint8)
    hsv[..., 0], hsv[..., 1] = 25, 200
    hsv[:32, :, 2], hsv[32:, :, 2] = 70, 190
    bgr = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)
    cikti, uygulanan = pl.on_isle(bgr)
    assert uygulanan == []
    assert np.array_equal(cikti, bgr)


def test_yumusat_gurultu_azaltir():
    rng = np.random.default_rng(0)
    gurultu = np.clip(128 + rng.normal(0, 30, (64, 64, 3)), 0, 255).astype(np.uint8)
    assert pl.yumusat(gurultu).std() < gurultu.std() * 0.6


def test_cekirdek_boyu():
    assert pl.cekirdek_boyu(np.zeros((640, 640, 3), np.uint8)) == 5
    assert pl.cekirdek_boyu(np.zeros((1280, 1920, 3), np.uint8)) == 11
    assert pl.cekirdek_boyu(np.zeros((200, 300, 3), np.uint8)) == 3
