"""
Procedural deathstalker scorpion (Leiurus quinquestriatus) for map colonies.

A slender buthid: a straw-yellow carapace with a dark eye tubercle, a mesosoma of seven
tergites with fine keels and faint darker smudges, a long, thin tail (metasoma) of five
lengthening segments curled high over the back, the fifth segment darkened, ending in a
yellow venom bulb and a dark, curved sting; slender pedipalps with long, thin fingers (the
weak claws of a scorpion that kills with its venom); eight thin yellow legs. Faces -Y, pivot on
the ground.

Usage:
  blender --background --python tools/blender/leiurus_quinquestriatus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Deathstalker.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_ar_living_spider as sp  # noqa: E402
from mathutils import Vector  # noqa: E402

NAME = "Deathstalker"
YELLOW = (0.90, 0.74, 0.30)
YELLOW_DARK = (0.45, 0.34, 0.14)
SMUDGE = (0.55, 0.42, 0.20)
SEG5 = (0.36, 0.24, 0.10)
STING = (0.10, 0.06, 0.03)
FINGER = (0.60, 0.42, 0.18)
EYE = (0.04, 0.03, 0.02)

BASE = 0.07


def gl(c, d=YELLOW_DARK, g=0.45):
    return sp.glossy(c, d, gloss=g)


TAIL = [(0.17, 0.10), (0.28, 0.15), (0.37, 0.26), (0.39, 0.40), (0.33, 0.52), (0.22, 0.57),
        (0.11, 0.53), (0.05, 0.45)]


def tail_curve(steps=12):
    ctrl = [Vector((0.0, y, z)) for y, z in TAIL]
    ctrl = [ctrl[0] * 2 - ctrl[1]] + ctrl + [ctrl[-1] * 2 - ctrl[-2]]
    pts = []
    for i in range(1, len(ctrl) - 2):
        p0, p1, p2, p3 = ctrl[i - 1:i + 3]
        for k in range(steps):
            t = k / steps
            pts.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                              + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    pts.append(ctrl[-2])
    return pts


def build():
    mb = nh.MeshBuilder()
    # ---- carapace
    c = Vector((0, -0.21, BASE + 0.03))
    mb.add(nh.uv_ellipsoid(c, (0.085, 0.095, 0.035), 16, 8,
                           deform=lambda n: (0.75 if n.z < 0 else 1.0) * (1.0 - 0.2 * max(0.0, -n.y))), gl(YELLOW))
    t = c + Vector((0, -0.01, 0.035))
    mb.add(nh.uv_ellipsoid(t, (0.020, 0.022, 0.010), 8, 5), (0.12, 0.08, 0.04))
    for s in (-1, 1):
        mb.add(nh.ellipsoid(t + Vector((s * 0.009, -0.004, 0.007)), (0.0065,) * 3, 2), EYE)
        for k in range(3):
            mb.add(nh.ellipsoid(c + Vector((s * (0.058 - 0.007 * k), -0.085 + 0.005 * k, 0.015)), (0.004,) * 3, 1), EYE)
        mb.add(nh.uv_ellipsoid(c + Vector((s * 0.018, -0.10, -0.01)), (0.016, 0.022, 0.013), 8, 5), gl(YELLOW))

    # ---- mesosoma: seven tergites, keels and smudges
    meso = [(-0.12, 0.085), (-0.075, 0.093), (-0.028, 0.098), (0.020, 0.100), (0.068, 0.098), (0.116, 0.090),
            (0.165, 0.070)]
    for i, (y, w) in enumerate(meso):
        cc = Vector((0, y, BASE + 0.028))

        def col(co, n, cc=cc):
            g = gl(YELLOW)(co, n)
            if n.z > 0.4 and 0.02 < abs(co.x) < 0.055:
                g = nh.lerp(g, SMUDGE, 0.55)
            if (co.y - cc.y) / 0.026 > 0.7 and n.z > 0.2:
                g = nh.lerp(g, YELLOW_DARK, 0.4)
            if abs(co.x) < 0.005 and n.z > 0.6:
                g = YELLOW_DARK
            return g
        # flat, overlapping plates (not beads): low dome, tergite front tucked under the one before
        mb.add(nh.uv_ellipsoid(cc + Vector((0, 0, 0.004 * i)), (w * 1.04, 0.036, 0.026), 16, 7,
                               deform=lambda n: 0.75 if n.z < 0 else 1.0), col)

    # ---- metasoma and telson
    path = tail_curve()
    acc = [0.0]
    for a, b in zip(path, path[1:]):
        acc.append(acc[-1] + (b - a).length)

    def at(s_):
        for i in range(1, len(acc)):
            if acc[i] >= s_:
                f = (s_ - acc[i - 1]) / max(acc[i] - acc[i - 1], 1e-6)
                return path[i - 1].lerp(path[i], f)
        return path[-1]
    lens = [0.09, 0.10, 0.11, 0.12, 0.14]
    scale = acc[-1] * 0.82 / sum(lens)
    s0 = 0.0
    for i, L in enumerate(lens):
        L *= scale
        pts = [at(s0 + L * f) for f in (0.0, 0.15, 0.5, 0.85, 1.0)]
        r = 0.032 - i * 0.001
        base_c = SEG5 if i == 4 else YELLOW
        mb.add(nh.tube(pts, [r * 0.7, r * 0.95, r, r * 0.95, r * 0.75], sides=8, scale_xy=(1.0, 0.9)),
               gl(base_c, tuple(x * 0.45 for x in base_c)))
        s0 += L
    v0 = at(s0 + 0.005)
    fwd = (path[-1] - v0).normalized()
    mb.add(nh.tube([v0, v0 + fwd * 0.03, v0 + fwd * 0.055, v0 + fwd * 0.085], [0.022, 0.034, 0.030, 0.016], sides=8),
           gl(YELLOW))
    down = Vector((0, 0.15, -1.0)).normalized()
    a0 = v0 + fwd * 0.08
    mb.add(nh.tube([a0, a0 + fwd * 0.03 + down * 0.008, a0 + fwd * 0.05 + down * 0.028, a0 + fwd * 0.058 + down * 0.055],
                   [0.012, 0.009, 0.005, 0.0], sides=6), STING)

    # ---- pedipalps: slender, long thin fingers
    for s in (-1, 1):
        root = Vector((s * 0.05, -0.28, BASE + 0.02))
        femur = root + Vector((s * 0.13, -0.05, 0.05))
        patella = femur + Vector((-s * 0.01, -0.13, 0.01))
        sp.segment_leg(mb, [root, femur, patella], [0.016, 0.017, 0.019], gl(YELLOW), gl(YELLOW), 6)
        hand_dir = Vector((-s * 0.25, -1.0, -0.05)).normalized()
        hand = patella + hand_dir * 0.07
        mb.add(nh.tube([patella, patella + hand_dir * 0.02, hand, hand + hand_dir * 0.03],
                       [0.018, 0.030, 0.030, 0.022], sides=8, scale_xy=(1.0, 0.8)), gl(YELLOW))
        b = hand + hand_dir * 0.03
        side = Vector((s, 0, 0))
        fixed = [b - side * 0.010, b + hand_dir * 0.06 - side * 0.014, b + hand_dir * 0.11 - side * 0.006]
        mov = [b + side * 0.010, b + hand_dir * 0.06 + side * 0.012, b + hand_dir * 0.105 + side * 0.002]
        mb.add(nh.tube(fixed, [0.011, 0.008, 0.0], sides=5), FINGER)
        mb.add(nh.tube(mov, [0.011, 0.008, 0.0], sides=5), FINGER)

    # ---- legs
    for s in (-1, 1):
        for y, reach, splay in ((-0.25, -0.12, 0.30), (-0.21, -0.02, 0.34), (-0.17, 0.09, 0.34), (-0.12, 0.21, 0.32)):
            hip = Vector((s * 0.07, y, BASE + 0.012))
            knee = Vector((s * splay * 0.55, y + reach * 0.45, BASE + 0.085))
            ankle = Vector((s * splay * 0.88, y + reach * 0.85, BASE + 0.025))
            foot = Vector((s * splay, y + reach, 0.0))
            sp.segment_leg(mb, [hip, knee, ankle, foot], [0.013, 0.012, 0.008, 0.003], gl(YELLOW),
                           gl(YELLOW), 5)
    return sp.finish(mb, NAME, BASE + 0.012)


if __name__ == "__main__":
    nh.run(build, NAME, ground=(0.70, 0.58, 0.40), views=((35, 30), (0, 75), (-90, 10)))
