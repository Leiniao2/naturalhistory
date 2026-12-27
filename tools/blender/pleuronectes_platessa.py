"""
Procedural European plaice (Pleuronectes platessa; sandy and muddy floors of European seas)
for the map.

A right-eyed flatfish usually 25-50 cm long: an oval, very flat body lying on its blind left
side, both eyes on the upper (right) side close together near the front of the small head,
a row of 4-7 bony knobs on the ridge behind the eyes, a long dorsal fin fringing one edge
from above the eye to the tail stalk and an anal fin fringing the other, and a rounded tail
fan. The upper side is warm brown with scattered bright orange-red spots (on the fins too),
the blind underside porcelain white.

Laid out lying flat on its blind side: length along Y (head at -Y), the eyed side up (+Z),
the dorsal edge toward +X; pivot at the body centre.

Usage:
  blender --background --python tools/blender/pleuronectes_platessa.py -- [--quality --detail scales] [--render out.png]

Output: Assets/Resources/Models/Species/PleuronectesPlatessa.fbx (Swim).
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector, noise  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_cre_core as cc  # noqa: E402
import nh_cre_tetrapod as tp  # noqa: E402
import nh_tl_open_kit as kit  # noqa: E402

NAME = "PleuronectesPlatessa"
BROWN = (0.40, 0.29, 0.16)
BROWN_DK = (0.28, 0.20, 0.10)
ORANGE = (0.90, 0.30, 0.04)
WHITE = (0.90, 0.89, 0.86)
FIN_EDGE = (0.42, 0.30, 0.16)

# rows (y, z, half width across the flat body, half thickness), tail stalk -> snout
AXIS = [(0.40, 0.0, 0.0, 0.0), (0.38, 0.0, 0.040, 0.012), (0.33, 0.0, 0.050, 0.014),
        (0.24, 0.0, 0.110, 0.024), (0.10, 0.0, 0.175, 0.036), (-0.05, 0.0, 0.200, 0.042),
        (-0.20, 0.0, 0.185, 0.040), (-0.31, 0.0, 0.140, 0.034), (-0.39, 0.0, 0.085, 0.026),
        (-0.44, 0.0, 0.040, 0.018), (-0.46, 0.0, 0.0, 0.0)]
P = kit.Profile(AXIS)
SPOTS = [(0.10, -0.05), (-0.09, -0.02), (0.02, 0.10), (0.12, 0.13), (-0.11, 0.15), (0.03, -0.18),
         (-0.06, -0.26), (0.13, -0.22), (0.00, 0.25), (-0.13, 0.04), (0.15, 0.03), (0.07, -0.33),
         (-0.04, 0.17), (0.09, 0.22)]


def spot_k(co, r=0.026):
    best = 9.0
    for sx, sy in SPOTS:
        best = min(best, math.hypot(co.x - sx, co.y - sy))
    return 1.0 - nh.smoothstep(r * 0.75, r, best)


def top_col(co):
    c = nh.lerp(BROWN, BROWN_DK, 0.5 + 0.5 * noise.noise(Vector((co.x * 9, co.y * 9, 2.0))))
    return c


def paint(co, n):
    up = nh.smoothstep(-0.25, 0.25, n.z)
    return nh.lerp(WHITE, top_col(co), up)


def fin_col_fn(fin_spots):
    def fn(co, n):
        if n.z < -0.3:
            return WHITE
        c = nh.lerp(BROWN, FIN_EDGE, 0.5)
        return c
    return fn


def edge_fin(mb, y0, y1, side, reach, fin_spots, cols=26):
    """Long fin fringing the body edge (side +1 dorsal edge at +X, -1 anal edge at -X)."""
    base, tip = [], []
    for i in range(cols):
        t = i / (cols - 1)
        y = y0 + (y1 - y0) * t
        w = P.hw(y)
        h = reach * math.sin(math.pi * min(1.0, 0.08 + t * 0.95)) ** 0.7
        base.append((side * (w - 0.012), y, 0.0))
        tip.append((side * (w + 0.010 + h), y + 0.015 * t, 0.0))
    kit.fin(mb, base, tip, fin_col_fn(fin_spots), thickness=0.008, side=1, nv=3, n=cols)


def make():
    s = tp.Spec(name=NAME, axis=AXIS, paint=paint, power=2.0, pivot="centre", voxel=0.006, max_tris=8000,
                # the head: a little hump where the eyes and the bony ridge sit
                blobs=[((0.030, -0.33, 0.020), (0.05, 0.07, 0.022), False)])

    def crisp(mb, s):
        edge_fin(mb, -0.38, 0.36, 1, 0.065, [(0.23, -0.12), (0.24, 0.05), (0.19, 0.22)])
        edge_fin(mb, -0.20, 0.36, -1, 0.060, [(-0.23, 0.0), (-0.20, 0.18)])
        # rounded tail fan
        base, tip = [], []
        for i in range(9):
            t = i / 8
            x = -0.045 + 0.09 * t
            base.append((x, 0.37, 0.0))
            a = math.pi * (t - 0.5) * 0.9
            tip.append((0.16 * math.sin(a), 0.37 + 0.15 * math.cos(a) ** 0.6, 0.0))
        kit.fin(mb, base, tip, fin_col_fn([]), thickness=0.008, side=1, nv=3, n=9)
        for sx, sy in ((0.04, 0.46), (-0.05, 0.44)):
            mb.add(nh.ellipsoid((sx, sy, 0.003), (0.013, 0.013, 0.003), subdivisions=2), ORANGE)
        # both eyes on the upper side, close together near the front
        for (x, y) in ((0.010, -0.385), (0.055, -0.355)):
            z = 0.040
            mb.add(nh.ellipsoid((x, y, z), (0.018, 0.020, 0.016), subdivisions=2), (0.55, 0.45, 0.22))
            mb.add(nh.ellipsoid((x, y - 0.004, z + 0.011), (0.008, 0.010, 0.007), subdivisions=2), (0.03, 0.03, 0.04))
        # bony knobs on the ridge behind the eyes
        for k in range(5):
            y = -0.33 + 0.022 * k
            mb.add(nh.ellipsoid((0.035 - 0.004 * k, y, 0.040 - 0.002 * k), (0.007, 0.008, 0.007), subdivisions=1),
                   (0.62, 0.52, 0.38))
        # small mouth at the front, twisted toward the blind side
        mb.add(nh.ellipsoid((-0.012, -0.455, 0.002), (0.016, 0.010, 0.008), subdivisions=1), (0.75, 0.62, 0.52))
        # pectoral fin of the eyed side lying back on the body
        kit.fin(mb, [(0.085, -0.28, 0.037), (0.060, -0.28, 0.039)], [(0.105, -0.22, 0.034), (0.075, -0.215, 0.037)],
                nh.lerp(BROWN, FIN_EDGE, 0.5), thickness=0.005, side=1, nv=2, n=4)
        # the bright orange spots: thin round discs laid on the upper surface
        for sx, sy in SPOTS:
            w = max(1e-3, P.hw(sy))
            z = P.hh(sy) * math.sqrt(max(0.0, 1.0 - (sx / w) ** 2))
            r = 0.022 + 0.006 * math.sin(sx * 40 + sy * 17)
            mb.add(nh.ellipsoid((sx, sy, z - 0.0015), (r, r, 0.004), subdivisions=2), ORANGE)
    s.crisp = crisp
    return s


if __name__ == "__main__":
    kit.run(make, NAME)
