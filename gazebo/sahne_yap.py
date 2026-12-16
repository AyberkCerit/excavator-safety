import math
from pathlib import Path

EN, BOY = 960, 720
GORUS = 1.75
YUKSEKLIK, EGIM = 3.0, 0.6
YONLER = {"on": 0.0, "sol": math.pi / 2, "arka": math.pi, "sag": -math.pi / 2}
KAMERA_YERI = {"on": (0.95, 0.0), "sol": (0.0, 1.05), "arka": (-1.55, 0.0), "sag": (0.0, -1.05)}
ISCILER = {"isci_1": (9, 1.5), "isci_2": (-1, 8), "isci_3": (-7, -4)}
EGIK = "isci_egik"
SAKLI = (0, 0, -20)

SARI, KOYU, GRI = (0.95, 0.6, 0.05), (0.1, 0.1, 0.11), (0.45, 0.45, 0.47)
YELEK, SERIT = (0.72, 1.0, 0.08), (0.8, 0.8, 0.8)
PANTOLON, TEN, BARET = (0.1, 0.12, 0.25), (0.8, 0.6, 0.5), (0.95, 0.95, 0.95)

odak = 0.5 / math.tan(GORUS / 2) * EN / BOY


def renk(r, isima=0.0):
    m = " ".join(f"{k:.3f}" for k in r) + " 1"
    e = " ".join(f"{k * isima:.3f}" for k in r) + " 1"
    return (f"<material><ambient>{m}</ambient><diffuse>{m}</diffuse>"
            f"<specular>0.05 0.05 0.05 1</specular><emissive>{e}</emissive></material>")


def parca(ad, konum, sekil, r, donus=(0, 0, 0), isima=0.0):
    if len(sekil) == 3:
        g = f"<box><size>{sekil[0]} {sekil[1]} {sekil[2]}</size></box>"
    elif len(sekil) == 2:
        g = f"<cylinder><radius>{sekil[0]}</radius><length>{sekil[1]}</length></cylinder>"
    else:
        g = f"<sphere><radius>{sekil[0]}</radius></sphere>"
    p = " ".join(f"{k:.3f}" for k in (*konum, *donus))
    return (f'<visual name="{ad}"><pose>{p}</pose><geometry>{g}</geometry>'
            f"{renk(r, isima)}</visual>")


def model(ad, konum, icerik):
    p = " ".join(f"{k:.3f}" for k in konum)
    return (f'<model name="{ad}"><static>true</static><pose>{p} 0 0 0</pose>'
            f'<link name="govde">{icerik}</link></model>\n')


def isci(ad, konum):
    g = [parca("bacak_sol", (0, 0.1, 0.45), (0.17, 0.15, 0.9), PANTOLON),
         parca("bacak_sag", (0, -0.1, 0.45), (0.17, 0.15, 0.9), PANTOLON),
         parca("yelek", (0, 0, 1.2), (0.26, 0.44, 0.6), YELEK, isima=0.55),
         parca("kol_sol", (0, 0.28, 1.17), (0.06, 0.6), PANTOLON),
         parca("kol_sag", (0, -0.28, 1.17), (0.06, 0.6), PANTOLON),
         parca("bas", (0, 0, 1.62), (0.11,), TEN),
         parca("baret", (0, 0, 1.70), (0.13,), BARET)]
    g += [parca(f"serit_{i}", (0, 0, z), (0.27, 0.45, 0.05), SERIT) for i, z in enumerate((1.05, 1.3))]
    return model(ad, konum, "".join(g))


def isci_egik(ad, konum):
    g = [parca("bacak", (0, 0, 0.2), (0.45, 0.34, 0.4), PANTOLON),
         parca("yelek", (0.05, 0, 0.65), (0.28, 0.44, 0.5), YELEK, (0, 0.5, 0), 0.55),
         parca("bas", (0.28, 0, 0.98), (0.11,), TEN),
         parca("baret", (0.30, 0, 1.05), (0.13,), BARET)]
    return model(ad, konum, "".join(g))


def ekskavator():
    g = []
    for i, y in enumerate((0.95, -0.95)):
        g.append(parca(f"palet_{i}", (0, y, 0.4), (3.4, 0.5, 0.8), KOYU))
    g += [parca("sasi", (0, 0, 0.85), (1.6, 1.5, 0.3), GRI),
          parca("govde_ust", (-0.45, 0, 1.45), (2.1, 2.0, 0.9), SARI),
          parca("kabin", (0.35, 0.5, 2.0), (1.1, 0.9, 1.6), SARI),
          parca("cam_on", (0.91, 0.5, 2.1), (0.02, 0.75, 1.1), KOYU),
          parca("cam_yan", (0.35, 0.96, 2.2), (0.8, 0.02, 0.8), KOYU),
          parca("bom", (1.75, -0.45, 2.2), (2.5, 0.28, 0.38), SARI, (0, -0.55, 0)),
          parca("kol", (3.2, -0.45, 2.1), (0.26, 0.24, 1.9), SARI, (0, 0.25, 0)),
          parca("kova", (2.95, -0.45, 1.0), (0.6, 0.8, 0.55), GRI)]
    for ad, yon in YONLER.items():
        x, y = KAMERA_YERI[ad]
        g.append(parca(f"direk_{ad}", (x * 0.9, y * 0.9, 2.45), (0.03, 1.1), KOYU))
        g.append(f'<sensor name="kamera_{ad}" type="camera"><pose>{x} {y} {YUKSEKLIK} 0 {EGIM} {yon:.4f}</pose>'
                 f"<topic>/kamera/{ad}</topic><update_rate>10</update_rate><always_on>1</always_on>"
                 f"<camera><horizontal_fov>{GORUS}</horizontal_fov><image><width>{EN}</width>"
                 f"<height>{BOY}</height></image><clip><near>0.05</near><far>80</far></clip>"
                 f"</camera></sensor>")
    return model("ekskavator", (0, 0, 0), "".join(g))


def sahne():
    eklenti = "".join(f'<plugin filename="gz-sim-{d}-system" name="gz::sim::systems::{s}"/>\n'
                      for d, s in (("physics", "Physics"), ("user-commands", "UserCommands"),
                                   ("scene-broadcaster", "SceneBroadcaster")))
    cevre = [("toprak_1", (8, -7, 0), (1.8,), (0.42, 0.31, 0.2)),
             ("toprak_2", (-10, 6, 0), (2.4,), (0.4, 0.3, 0.2)),
             ("konteyner", (3, 13, 1.3), (6, 2.4, 2.6), (0.15, 0.3, 0.5)),
             ("duvar", (-14, -2, 1), (0.3, 14, 2), (0.6, 0.58, 0.55))]
    modeller = "".join(model(a, (0, 0, 0), parca("v", p, s, r)) for a, p, s, r in cevre)
    modeller += "".join(isci(a, (x, y, 0)) for a, (x, y) in ISCILER.items())
    modeller += isci_egik(EGIK, SAKLI)
    return f"""<?xml version="1.0"?>
<sdf version="1.11"><world name="santiye">
{eklenti}<plugin filename="gz-sim-sensors-system" name="gz::sim::systems::Sensors"><render_engine>ogre2</render_engine></plugin>
<light type="directional" name="gunes"><cast_shadows>true</cast_shadows><pose>0 0 10 0 0 0</pose><diffuse>0.9 0.9 0.88 1</diffuse><direction>-0.4 0.3 -0.9</direction></light>
<scene><ambient>0.55 0.55 0.55 1</ambient><background>0.7 0.8 0.95 1</background></scene>
<model name="yer"><static>true</static><link name="l"><visual name="v"><geometry><plane><normal>0 0 1</normal><size>80 80</size></plane></geometry>{renk((0.45, 0.4, 0.33))}</visual></link></model>
{ekskavator()}{modeller}</world></sdf>
"""


if __name__ == "__main__":
    yol = Path(__file__).with_name("santiye.sdf")
    yol.write_text(sahne(), encoding="utf-8")
    print(yol)
