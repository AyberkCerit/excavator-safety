import cv2
import numpy as np

import demo


def _video(yol, kare=6):
    im = np.full((240, 320, 3), 90, np.uint8)
    im[80:140, 140:180] = (40, 255, 200)
    y = cv2.VideoWriter(str(yol), cv2.VideoWriter_fourcc(*"mp4v"), 10, (320, 240))
    for _ in range(kare):
        y.write(im)
    y.release()


def test_video_her_kareyi_isler(tmp_path, capsys):
    _video(tmp_path / "a.mp4")
    assert demo.main([str(tmp_path / "a.mp4"), "--cikti", str(tmp_path / "c")]) == 0
    v = cv2.VideoCapture(str(tmp_path / "c" / "a_sonuc.mp4"))
    n = 0
    while v.read()[0]:
        n += 1
    assert n == 6
    assert (v.get(3), v.get(4), round(v.get(5))) == (320, 240, 10)
    assert "a.mp4: 6 kare" in capsys.readouterr().out


def test_bozuk_video_atlanir(tmp_path, capsys):
    (tmp_path / "b.mp4").write_bytes(b"bozuk")
    assert demo.main([str(tmp_path / "b.mp4"), "--cikti", str(tmp_path / "c")]) == 0
    assert "b.mp4" in capsys.readouterr().err
    assert not (tmp_path / "c" / "b_sonuc.mp4").exists()


def test_klasorde_video_ve_foto(tmp_path, capsys):
    _video(tmp_path / "a.mp4", 2)
    cv2.imwrite(str(tmp_path / "f.png"), np.zeros((60, 60, 3), np.uint8))
    demo.main([str(tmp_path), "--cikti", str(tmp_path / "c")])
    assert (tmp_path / "c" / "a_sonuc.mp4").exists() and (tmp_path / "c" / "f_sonuc.png").exists()
