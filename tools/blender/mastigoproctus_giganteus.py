"""
Procedural giant vinegaroon (Mastigoproctus giganteus, a whip scorpion) for map colonies.

A thelyphonid: a long, flat, dark carapace with small eyes at the front, a broad, flattened,
segmented abdomen narrowing at the rear into three small ring segments and a long, thin whip
(flagellum) curving up and back; massive, thick, spiny pedipalps held in front like a pair of
pincers (the short claws formed by the tibia and its spur, reddish-brown); the first legs long,
thin and held forward as feelers; three pairs of sturdy walking legs. Glossy black-brown, the
palps and leg tips more reddish. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/mastigoproctus_giganteus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/GiantVinegaroon.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_ar_living_spider as sp  # noqa: E402
from mathutils import Vector  # noqa: E402

NAME = "GiantVinegaroon"
BLACK = (0.08, 0.055, 0.04)
DARK = (0.02, 0.015, 0.01)
RIM = (0.20, 0.10, 0.06)
PALP = (0.22, 0.09, 0.05)
LEG = (0.20, 0.12, 0.08)
EYE = (0.60, 0.55, 0.45)

BASE = 0.07


def gl(c, d=DARK, g=0.6):
    return sp.glossy(c, d, gloss=g)


def build():
    mb = nh.MeshBuilder()
    # ---- carapace: long, flat, a little narrower at the front
    cc = Vector((0, -0.16, BASE + 0.04))
    mb.add(nh.uv_ellipsoid(cc, (0.10, 0.15, 0.042), 18, 10,
                           deform=lambda n: (0.7 if n.z < 0 else 1.0) * (1.0 - 0.18 * max(0.0, -n.y))), gl(BLACK))
    for s in (-1, 1):
        mb.add(nh.ellipsoid(cc + Vector((s * 0.012, -0.13, 0.032)), (0.008,) * 3, 2), EYE)
        for k in range(3):
            mb.add(nh.ellipsoid(cc + Vector((s * (0.055 + 0.008 * k), -0.10 + 0.008 * k, 0.03)), (0.006,) * 3, 1), EYE)

    # ---- abdomen: 9 broad flat tergites, then 3 small rings, then the whip
    y = 0.0
    for i in range(9):
        t = i / 8
        w = 0.12 * math.sin(math.pi * (0.22 + 0.70 * t)) + 0.035
        l = 0.032
        c = Vector((0, y + l, BASE + 0.040 - 0.004 * t))

        def col(co, n, c=c, l=l):
            g = gl(BLACK)(co, n)
            if (co.y - c.y) / l > 0.6 and n.z > 0.2:
                g = nh.lerp(g, RIM, 0.6)
            return g
        mb.add(nh.uv_ellipsoid(c, (w, l * 1.55, 0.040), 14, 8, deform=lambda n: 0.7 if n.z < 0 else 1.0), col)
        y += l * 1.85
    for k in range(3):
        c = Vector((0, y + 0.02 + k * 0.035, BASE + 0.040 + k * 0.006))
        mb.add(nh.uv_ellipsoid(c, (0.028 - k * 0.004, 0.022, 0.022 - k * 0.002), 10, 6), gl(BLACK))
    w0 = Vector((0, y + 0.10, BASE + 0.05))
    whip = [w0, w0 + Vector((0, 0.10, 0.06)), w0 + Vector((0, 0.20, 0.10)), w0 + Vector((0, 0.32, 0.11)),
            w0 + Vector((0, 0.44, 0.09))]
    mb.add(nh.tube(whip, [0.010, 0.008, 0.006, 0.004, 0.0015], sides=5), gl(LEG, DARK, 0.3))

    # ---- pedipalps: massive, spiny, held forward and in, ending in short pincers
    for s in (-1, 1):
        root = Vector((s * 0.05, -0.28, BASE + 0.03))
        troch = root + Vector((s * 0.06, -0.05, 0.03))
        femur = troch + Vector((s * 0.09, -0.06, 0.05))
        patella = femur + Vector((-s * 0.02, -0.12, 0.0))
        tibia = patella + Vector((-s * 0.06, -0.06, -0.02))
        pts = [root, troch, femur, patella, tibia]
        sp.segment_leg(mb, pts, [0.030, 0.036, 0.040, 0.044, 0.036], gl(PALP), gl(PALP), 8)
        # patellar spine (apophysis) and the claw: tarsus closing on the tibial spur
        mb.add(nh.tube([patella, patella + Vector((-s * 0.065, -0.02, 0.005))], [0.016, 0.0], sides=6), gl(PALP))
        fin = tibia + Vector((-s * 0.04, -0.04, -0.005))
        mb.add(nh.tube([tibia, fin, fin + Vector((s * 0.01, -0.035, 0))], [0.026, 0.018, 0.0], sides=6), DARK)
        spur = tibia + Vector((-s * 0.01, -0.055, 0.0))
        mb.add(nh.tube([tibia, spur, spur + Vector((-s * 0.03, -0.02, 0))], [0.022, 0.016, 0.0], sides=6), gl(PALP))
        # small spines along the femur/patella
        for k in range(3):
            a = femur.lerp(patella, 0.2 + 0.3 * k)
            mb.add(nh.tube([a, a + Vector((-s * 0.03, -0.005, 0.02))], [0.007, 0.0], sides=4), DARK)

    # ---- legs I: thin feelers; II-IV walking legs
    for s in (-1, 1):
        root = Vector((s * 0.085, -0.24, BASE + 0.02))
        pts = [root, root + Vector((s * 0.13, -0.02, 0.12)), root + Vector((s * 0.22, -0.18, 0.10)),
               root + Vector((s * 0.29, -0.40, 0.04)), root + Vector((s * 0.33, -0.62, 0.0))]
        sp.segment_leg(mb, pts, [0.012, 0.010, 0.008, 0.006, 0.002], gl(LEG), DARK, 5)
        for hy, reach, splay, kh, rr in ((-0.18, -0.05, 0.46, 0.16, 0.017),
                                         (-0.12, 0.12, 0.50, 0.17, 0.018),
                                         (-0.06, 0.34, 0.48, 0.19, 0.019)):
            hip = Vector((s * 0.08, hy, BASE + 0.02))
            foot = Vector((s * splay, hy + reach, 0.0))
            knee = Vector((s * splay * 0.42, hy + reach * 0.35, BASE + kh))
            ankle = Vector((s * splay * 0.82, hy + reach * 0.80, BASE + kh * 0.35))
            sp.segment_leg(mb, [hip, knee, ankle, foot], [rr, rr * 0.9, rr * 0.65, rr * 0.3], gl(LEG), DARK, 6)
    return sp.finish(mb, NAME, BASE + 0.02)


if __name__ == "__main__":
    nh.run(build, NAME, ground=(0.62, 0.52, 0.38), views=((35, 30), (0, 75), (-90, 10), (0, 15)))
