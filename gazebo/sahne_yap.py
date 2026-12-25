import math
from pathlib import Path

import gorsel_yap

EN, BOY = 960, 720
GORUS = 1.75
YUKSEKLIK, EGIM = 3.0, 0.6
YONLER = {"on": 0.0, "sol": math.pi / 2, "arka": math.pi, "sag": -math.pi / 2}
KAMERA_YERI = {"on": (0.95, 0.0), "sol": (0.0, 1.05), "arka": (-1.55, 0.0), "sag": (0.0, -1.05)}
ISCILER = {"isci_1": (9, 1.5), "isci_2": (-1, 8), "isci_3": (-7, -4)}
EGIK = "isci_egik"
SAKLI = (0, 0, -20)

YELEK, SERIT = (0.72, 1.0, 0.08), (0.8, 0.8, 0.8)
TEN, BARET = (0.8, 0.6, 0.5), (0.95, 0.95, 0.95)

# Çevre: ad, x, y, yön
CEVRE = [("yigin_1", 8, -7, 0), ("yigin_2", -10, 6, 0), ("konteyner", 3, 13, 0), ("bariyer", -14, -2, 0),
         ("borular", -10.5, -10.5, 0.8), ("malzeme", 10.5, 10.5, -0.7)]
KONILER = [(6.6, -5.4), (6.1, -7.2), (7.0, -9.2), (-7.4, 7.0), (-8.6, 8.8), (-7.9, -8.6), (-9.3, -7.6)]
AGACLAR = [(-34, 30, 1.5), (-29, 33, 1.2), (-22, 34, 1.6), (-36, 8, 1.4), (-35, -9, 1.7), (-31, -21, 1.3),
           (-12, 36, 1.3), (14, -35, 1.6), (4, -33, 1.3), (-9, -36, 1.5), (-20, -33, 1.4), (33, -24, 1.5),
           (36, -12, 1.3), (35, 3, 1.6)]

odak = 0.5 / math.tan(GORUS / 2) * EN / BOY


def malzeme(r=(1, 1, 1), doku=None, normal=None, puruz=0.8, metal=0.0, isima=0.0):
    m = " ".join(f"{k:.3f}" for k in r) + " 1"
    e = " ".join(f"{k * isima:.3f}" for k in r) + " 1"
    h = f"<albedo_map>gorsel/{doku}</albedo_map>" if doku else ""
    h += f"<normal_map>gorsel/{normal}</normal_map>" if normal else ""
    return (f"<material><ambient>{m}</ambient><diffuse>{m}</diffuse><specular>0.2 0.2 0.2 1</specular>"
            f"<emissive>{e}</emissive><pbr><metal>{h}<roughness>{puruz}</roughness>"
            f"<metalness>{metal}</metalness></metal></pbr></material>")


def ag(ad, m, olcek=1.0, golge=True):
    return (f'<visual name="{ad}"><cast_shadows>{str(golge).lower()}</cast_shadows><geometry><mesh>'
            f"<uri>gorsel/{ad}.obj</uri><scale>{olcek} {olcek} {olcek}</scale></mesh></geometry>{m}</visual>")


def model(ad, konum, icerik, yon=0.0):
    p = " ".join(f"{k:.3f}" for k in konum)
    return (f'<model name="{ad}"><static>true</static><pose>{p} 0 0 {yon:.3f}</pose>'
            f'<link name="govde">{icerik}</link></model>\n')


def isci(ad, konum, durus="isci"):
    kumas = malzeme(doku="kumas.jpg", puruz=0.95)
    g = [ag(f"{durus}_yelek", malzeme(YELEK, puruz=0.9, isima=0.55)),
         ag(f"{durus}_pantolon", kumas), ag(f"{durus}_kol", kumas),
         ag(f"{durus}_bot", malzeme((0.16, 0.11, 0.07))), ag(f"{durus}_eldiven", malzeme((0.12, 0.12, 0.13))),
         ag(f"{durus}_ten", malzeme(TEN, puruz=0.7)), ag(f"{durus}_baret", malzeme(BARET, puruz=0.35))]
    if durus == "isci":
        g.append(ag("isci_serit", malzeme(SERIT, puruz=0.5)))
    return model(ad, konum, "".join(g))


def ekskavator():
    g = [ag("eks_sari", malzeme(doku="sari.jpg", puruz=0.55)), ag("eks_koyu", malzeme(doku="koyu.jpg", puruz=0.7)),
         ag("eks_celik", malzeme(doku="celik.jpg", puruz=0.6, metal=0.3)),
         ag("eks_cam", malzeme((0.05, 0.08, 0.1), puruz=0.1)),
         ag("eks_mil", malzeme((0.6, 0.6, 0.62), puruz=0.35, metal=0.5))]
    for ad, yon in YONLER.items():
        x, y = KAMERA_YERI[ad]
        g.append(f'<visual name="direk_{ad}"><pose>{x * 0.9:.3f} {y * 0.9:.3f} 2.45 0 0 0</pose><geometry><cylinder>'
                 f"<radius>0.03</radius><length>1.1</length></cylinder></geometry>{malzeme((0.1, 0.1, 0.11))}</visual>")
        g.append(f'<sensor name="kamera_{ad}" type="camera"><pose>{x} {y} {YUKSEKLIK} 0 {EGIM} {yon:.4f}</pose>'
                 f"<topic>/kamera/{ad}</topic><update_rate>10</update_rate><always_on>1</always_on>"
                 f"<camera><horizontal_fov>{GORUS}</horizontal_fov><image><width>{EN}</width>"
                 f"<height>{BOY}</height></image><clip><near>0.05</near><far>80</far></clip>"
                 f"</camera></sensor>")
    return model("ekskavator", (0, 0, 0), "".join(g))


def cevre():
    toprak = malzeme((0.8, 0.72, 0.64), "toprak.jpg", "toprak_n.jpg", 0.95)
    beton, tahta = malzeme(doku="beton.jpg", puruz=0.9), malzeme(doku="tahta.jpg", puruz=0.85)
    govde = {"yigin_1": ag("yigin_1", toprak), "yigin_2": ag("yigin_2", toprak),
             "konteyner": ag("konteyner", malzeme(doku="konteyner.jpg", puruz=0.6))
             + ag("konteyner_detay", malzeme((0.55, 0.55, 0.56), puruz=0.5)),
             "bariyer": ag("bariyer", beton), "borular": ag("borular", beton),
             "malzeme": ag("tahta", tahta) + ag("briket", malzeme((0.85, 0.85, 0.85), "beton.jpg", puruz=0.95))}
    m = [model(a, (x, y, 0), govde[a], yon) for a, x, y, yon in CEVRE]
    koni = (ag("koni", malzeme((0.85, 0.16, 0.06), puruz=0.6), golge=True)
            + ag("koni_serit", malzeme((0.9, 0.9, 0.9), puruz=0.4)))
    m += [model(f"koni_{i}", (x, y, 0), koni) for i, (x, y) in enumerate(KONILER)]

    # Uzak çevre
    cit = ag("cit", malzeme(doku="cit.jpg", puruz=0.6)) + ag("cit_direk", malzeme((0.3, 0.3, 0.32)))
    for i, yon in enumerate((0, math.pi / 2, math.pi, -math.pi / 2)):
        m.append(model(f"cit_{i}", (-27 * math.sin(yon), 27 * math.cos(yon), 0), cit, yon))
    m.append(model("bina", (24, 38, 0), ag("bina", malzeme((0.9, 0.9, 0.9), "beton.jpg", puruz=0.9)), -0.3))
    m += [model(f"agac_{i}", (x, y, 0), ag("agac_yaprak", malzeme(doku="yaprak.jpg", puruz=1), o)
                + ag("agac_govde", malzeme((0.2, 0.15, 0.1)), o), i * 1.3)
          for i, (x, y, o) in enumerate(AGACLAR)]

    # Zemin
    y = -gorsel_yap.ORTA / 2
    for a, d in (("orta", "orta.jpg"), ("dis", "toprak.jpg")):
        m.append(model(f"yer_{a}", (y, y, 0), ag(a, malzeme(doku=d, normal="toprak_n.jpg" if a == "dis" else None,
                                                             puruz=0.95), golge=False)))
    return "".join(m)


def sahne():
    if not (gorsel_yap.KLASOR / "dis.obj").exists():
        gorsel_yap.uret()
    eklenti = "".join(f'<plugin filename="gz-sim-{d}-system" name="gz::sim::systems::{s}"/>\n'
                      for d, s in (("physics", "Physics"), ("user-commands", "UserCommands"),
                                   ("scene-broadcaster", "SceneBroadcaster")))
    isciler = "".join(isci(a, (x, y, 0)) for a, (x, y) in ISCILER.items()) + isci(EGIK, SAKLI, "egik")
    return f"""<?xml version="1.0"?>
<sdf version="1.11"><world name="santiye">
{eklenti}<plugin filename="gz-sim-sensors-system" name="gz::sim::systems::Sensors"><render_engine>ogre2</render_engine></plugin>
<light type="directional" name="gunes"><cast_shadows>true</cast_shadows><pose>0 0 10 0 0 0</pose><diffuse>1 0.96 0.88 1</diffuse><specular>0.4 0.4 0.4 1</specular><direction>-0.4 0.3 -0.9</direction></light>
<scene><ambient>0.55 0.56 0.6 1</ambient><background>0.7 0.8 0.95 1</background><grid>false</grid><sky></sky></scene>
{ekskavator()}{cevre()}{isciler}</world></sdf>
"""


if __name__ == "__main__":
    yol = Path(__file__).with_name("santiye.sdf")
    yol.write_text(sahne(), encoding="utf-8")
    print(yol)
