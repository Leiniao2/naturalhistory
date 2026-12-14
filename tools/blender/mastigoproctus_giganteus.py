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
import nh_b3_insects_living_kit as ik  # noqa: E402
from mathutils import Vector  # noqa: E402

NAME = "GiantVinegaroon"
BLACK = (0.08, 0.055, 0.04)
DARK = (0.02, 0.015, 0.01)
RIM = (0.20, 0.10, 0.06)
PALP = (0.13, 0.065, 0.04)
LEG = (0.20, 0.12, 0.08)
EYE = (0.60, 0.55, 0.45)

BASE = 0.07


def gl(c, d=DARK, g=0.6):
    return sp.glossy(c, d, gloss=g)


# body fractions (front of carapace .. end of pygidium): carapace 0-0.38, a short waist,
# 9 broad tergites, then 3 small pygidial rings
Y0, Y1 = -0.40, 0.42
CAR = 0.37
EDGES = [0.0, CAR, 0.405] + [0.405 + 0.46 * k / 9 for k in range(1, 10)] + [0.90, 0.95, 1.0]


def _seg(t):
    for i in range(len(EDGES) - 1):
        if t <= EDGES[i + 1]:
            return i, (t - EDGES[i]) / (EDGES[i + 1] - EDGES[i])
    return len(EDGES) - 2, 1.0


def _hw(t):
    """Half width: a long carapace widening backwards, a slight waist, an oval abdomen widest
    at ~40%, then the narrow pygidium."""
    if t < CAR:
        u = t / CAR
        return 0.062 + 0.052 * math.sin(math.pi * 0.5 * min(1.0, u / 0.85)) - 0.012 * max(0.0, (u - 0.93) / 0.07)
    if t < 0.405:
        return 0.092
    if t < 0.865:
        u = (t - 0.405) / 0.46
        return 0.040 + 0.110 * math.sin(math.pi * (0.10 + 0.86 * u)) ** 0.8
    u = (t - 0.865) / 0.135
    return 0.040 - 0.026 * u


def _hh(t):
    if t < CAR:
        u = t / CAR
        return 0.020 + 0.016 * math.sin(math.pi * min(1.0, 0.15 + u))
    if t < 0.405:
        return 0.028
    if t < 0.865:
        u = (t - 0.405) / 0.46
        return 0.022 + 0.020 * math.sin(math.pi * (0.05 + 0.9 * u))
    return 0.024 - 0.010 * (t - 0.865) / 0.135


def body_col(co, n):
    t = max(0.0, min(1.0, (co.y - Y0) / (Y1 - Y0)))
    i, u = _seg(t)
    c = BLACK
    if i >= 2 and u > 0.78 and n.z > -0.2:          # pale reddish rear rim of each tergite
        c = nh.lerp(c, RIM, min(1.0, (u - 0.78) / 0.12) * 0.7)
    if n.z < -0.3:                                  # sternites a little browner
        c = nh.lerp(c, (0.14, 0.08, 0.05), 0.5)
    return gl(c)(co, n)


def build():
    mb = nh.MeshBuilder()
    # ---- one lofted, flattened oval body: carapace, waist, tergites (stepped), pygidium
    rows = []
    n = 140
    for k in range(n + 1):
        t = k / n
        i, u = _seg(t)
        step = 1.0 if i < 2 else (0.88 + 0.12 * min(1.0, u / 0.8))
        hw, hh = _hw(t) * (0.97 + 0.03 * step), _hh(t) * step
        rows.append((0.0, Y0 + (Y1 - Y0) * t, BASE + 0.006 + _hh(t) * 0.9, hw, hh))
    mb.add(ik.body(rows, sides=28, power=2.0, steps=1), body_col)
    # eyes: a median pair on a low tubercle near the front, a lateral triad at each front corner
    ey = Y0 + 0.035
    mb.add(nh.uv_ellipsoid((0, ey, BASE + 0.040), (0.016, 0.014, 0.008), 10, 6), gl(BLACK))
    for s in (-1, 1):
        mb.add(nh.ellipsoid((s * 0.008, ey - 0.004, BASE + 0.047), (0.006,) * 3, 2), EYE)
        for k in range(3):
            mb.add(nh.ellipsoid((s * (0.056 + 0.004 * k), Y0 + 0.022 + 0.008 * k, BASE + 0.030),
                                (0.0045,) * 3, 1), EYE)

    # ---- flagellum: long, thin, many-ringed whip held up and back
    ik.antenna(mb, [(0, Y1 - 0.01, BASE + 0.03), (0, Y1 + 0.12, BASE + 0.08), (0, Y1 + 0.30, BASE + 0.13),
                    (0, Y1 + 0.50, BASE + 0.12), (0, Y1 + 0.62, BASE + 0.08)],
               0.008, 0.0025, gl(LEG, DARK, 0.3), segs=26, sides=6)

    # ---- pedipalps: massive, flattened, spiny; forward from the front corners, then curving in
    # so the short claws nearly meet in front of the carapace (a ring / heart outline from above)
    pal = gl(PALP, DARK, 0.5)
    for s in (-1, 1):
        root = Vector((s * 0.050, Y0 + 0.04, BASE + 0.022))
        troch = Vector((s * 0.105, Y0 - 0.010, BASE + 0.034))
        femur = Vector((s * 0.165, Y0 - 0.085, BASE + 0.040))
        patella = Vector((s * 0.150, Y0 - 0.190, BASE + 0.036))
        tibia = Vector((s * 0.070, Y0 - 0.245, BASE + 0.030))
        pts = [root, troch, femur, patella, tibia]
        rad = [0.030, 0.037, 0.042, 0.052, 0.046]
        for a, b, ra, rb in zip(pts, pts[1:], rad, rad[1:]):
            mb.add(nh.tube([a, a.lerp(b, 0.5), b], [ra, max(ra, rb) * 1.05, rb], sides=12,
                           scale_xy=(1.0, 0.72)), pal)
        for q, r in zip(pts[1:-1], rad[1:-1]):
            mb.add(nh.uv_ellipsoid(q, (r * 1.02, r * 1.02, r * 0.74), 10, 6), pal)
        # patellar apophysis: a stout inner spine pointing in and forward
        mb.add(nh.tube([patella + Vector((-s * 0.025, 0.005, 0)), patella + Vector((-s * 0.075, -0.015, 0.004)),
                        patella + Vector((-s * 0.100, -0.030, 0.004))], [0.020, 0.010, 0.0], sides=8), pal)
        # claw: tarsus closing against the tibial spur, both pointing inward
        mb.add(nh.tube([tibia, tibia + Vector((-s * 0.045, -0.020, 0.0)), tibia + Vector((-s * 0.065, -0.002, -0.002))],
                       [0.020, 0.012, 0.0], sides=8), DARK)
        mb.add(nh.tube([tibia + Vector((0, 0.012, 0)), tibia + Vector((-s * 0.048, 0.030, 0)),
                        tibia + Vector((-s * 0.062, 0.050, 0))], [0.016, 0.010, 0.0], sides=8), pal)
        # a row of small spines along the inner edge of femur and patella
        for k in range(5):
            a = femur.lerp(patella, 0.1 + 0.2 * k) if k < 3 else patella.lerp(tibia, 0.2 + 0.3 * (k - 3))
            mb.add(nh.tube([a + Vector((-s * 0.028, 0, 0.008)), a + Vector((-s * 0.048, -0.006, 0.014))],
                           [0.006, 0.0], sides=4), DARK)

    # ---- legs I: very long, thin antenniform feelers held forward and out
    feet = []
    for s in (-1, 1):
        hip = Vector((s * 0.080, Y0 + 0.07, BASE + 0.018))
        knee = Vector((s * 0.200, Y0 + 0.01, BASE + 0.110))
        sp.segment_leg(mb, [hip, knee], [0.012, 0.010], gl(LEG), DARK, 6)
        ik.antenna(mb, [knee, Vector((s * 0.27, Y0 - 0.12, BASE + 0.10)), Vector((s * 0.33, Y0 - 0.36, BASE + 0.06)),
                        Vector((s * 0.37, Y0 - 0.62, BASE + 0.015))], 0.009, 0.0025, gl(LEG, DARK, 0.3),
                   segs=24, sides=5)
        # legs II-IV: sturdy walking legs, the hind pair longest and reaching back
        for hy, (kx, ky, kz), (fx, fy), r, pair in ((Y0 + 0.13, (0.22, Y0 + 0.05, 0.14), (0.40, Y0 - 0.02), 0.021, 0),
                                                    (Y0 + 0.19, (0.25, Y0 + 0.21, 0.15), (0.46, Y0 + 0.30), 0.022, 1),
                                                    (Y0 + 0.25, (0.24, Y0 + 0.40, 0.15), (0.42, Y0 + 0.68), 0.023, 2)):
            h = Vector((s * 0.075, hy, BASE + 0.016))
            k_ = Vector((s * kx, ky, BASE + kz - 0.05))
            f = Vector((s * fx, fy, 0.0))
            an = k_.lerp(f, 0.62) + Vector((0, 0, 0.012))
            ik.leg(mb, [h, k_, an, f], [r, r * 0.95, r * 0.6, r * 0.3], gl(LEG), tarsi=3, spines=3,
                   spine_col=DARK)
            feet.append((pair, f))
    return sp.finish(mb, NAME, BASE + 0.02)


if __name__ == "__main__":
    nh.run(build, NAME, ground=(0.62, 0.52, 0.38), views=((35, 30), (0, 75), (-90, 10), (0, 15)))
