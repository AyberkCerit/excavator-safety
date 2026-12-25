import os
import signal
import subprocess
import sys
import time
from pathlib import Path

os.environ.setdefault("GZ_IP", "127.0.0.1")  # ağ kopabilir
KOK = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KOK))
sys.path.append("/usr/lib/python3/dist-packages")

import numpy as np
from gz.msgs.boolean_pb2 import Boolean
from gz.msgs.image_pb2 import Image
from gz.msgs.pose_pb2 import Pose
from gz.transport import Node

import pipeline as pl
import sahne_yap as sy


def ayar_yap():
    sekil = pl.SekilEsikleri(yelek_min_oran=0.0003, parca_min_oran=0.0001)
    return pl.Ayar(pl.profilleri_yukle(KOK / "profiller.json"), sekil=sekil,
                   oranlar=pl.modeli_yukle(KOK / "renk_modeli.npz"), mod="kamera",
                   odak=sy.odak, kamera_yukseklik=sy.YUKSEKLIK, kamera_egim=sy.EGIM)


class GoruntuYok(RuntimeError):
    pass


class GazeboKapandi(RuntimeError):
    pass


class Gazebo:
    def __init__(self, pencere=False):
        sdf = Path(__file__).with_name("santiye.sdf")
        sdf.write_text(sy.sahne(), encoding="utf-8")
        ek = [] if pencere else ["-s", "--headless-rendering"]
        self.surec = subprocess.Popen(["gz", "sim", "-r", *ek, str(sdf)], start_new_session=True,
                                      stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        self.kareler, self.sayac = {}, dict.fromkeys(sy.YONLER, 0)
        self.gorulen = dict(self.sayac)
        self.node = Node()
        for ad in sy.YONLER:
            self.node.subscribe(Image, f"/kamera/{ad}", lambda m, ad=ad: self._al(ad, m))

    def _al(self, ad, m):
        self.kareler[ad] = np.frombuffer(m.data, np.uint8).reshape(m.height, m.width, 3)[..., ::-1]
        self.sayac[ad] += 1

    def bekle(self, kare=1, sure=40, sirada=False):
        hedef = {a: n + kare for a, n in (self.gorulen if sirada else self.sayac).items()}
        son = time.time() + sure
        while any(self.sayac[a] < n for a, n in hedef.items()):
            if self.surec.poll() is not None:
                raise GazeboKapandi("Gazebo kapandi")
            if time.time() > son:
                raise GoruntuYok("Gazebo'dan goruntu gelmedi")
            time.sleep(0.005)
        self.gorulen = dict(self.sayac)
        return dict(self.kareler)

    def tasi(self, ad, x, y, z=0.0, yon=0.0):
        p = Pose(name=ad)
        p.position.x, p.position.y, p.position.z = x, y, z
        p.orientation.w, p.orientation.z = np.cos(yon / 2), np.sin(yon / 2)
        sonuc, cevap = self.node.request("/world/santiye/set_pose", p, Pose, Boolean, 1000)
        return sonuc and cevap.data

    def kapat(self):
        if self.surec.poll() is None:
            os.killpg(self.surec.pid, signal.SIGINT)
            try:
                self.surec.wait(8)
            except subprocess.TimeoutExpired:
                os.killpg(self.surec.pid, signal.SIGKILL)
