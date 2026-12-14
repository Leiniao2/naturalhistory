"""
Procedural Isorophus cincinnatiensis (Late Ordovician edrioasteroid, Cincinnati region)
for map colonies (Fixed style).

An echinoderm that lived stuck to shells on the sea floor: a low, flexible, coin-sized
disc of overlapping plates with a raised rim of small plates round its edge and five
food grooves (ambulacra) curving out from the central mouth like the arms of a pinwheel,
each roofed by a double row of tiny cover plates that opened to let tube feet catch
food from the water. Only the animal is modelled (no host shell or mud): the disc sits
flat on the ground. Orange-tan disc, reddish ambulacra. Pivot on the sea floor (z = 0), facing -Y.

Usage:
  blender --background --python tools/blender/isorophus_cincinnatiensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/IsorophusCincinnatiensis.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Matrix, Vector, noise  # noqa: E402

import nh_model as nh  # noqa: E402
import nh_b2_ordovician_kit as kit  # noqa: E402

NAME = "IsorophusCincinnatiensis"
PLATE = (0.66, 0.54, 0.40)
PLATE_DARK = (0.56, 0.40, 0.25)
AMB = (0.74, 0.60, 0.44)
AMB_LIGHT = (0.92, 0.84, 0.68)
RIM = (0.90, 0.78, 0.58)

RD = 0.40      # disc radius
Z0 = 0.0       # disc base height
CURVE = 1.9    # ambulacral curvature (radians over the disc radius)


def amb_dist(x, y):
    r = math.hypot(x, y)
    th = math.atan2(y, x)
    best = 9.0
    for k in range(5):
        sg = -1.0 if k == 4 else 1.0   # isorophids: ambulacra I-IV curve one way, V the other
        c = k / 5 * math.tau + math.pi / 2 + sg * CURVE * (r / RD)
        d = math.atan2(math.sin(th - c), math.cos(th - c)) * r
        best = min(best, abs(d))
    return best, r


def h(x, y):
    d, r = amb_dist(x, y)
    t = r / RD
    z = Z0 + 0.13 * max(0.0, 1.0 - t ** 2) ** 0.7
    if t < 0.84:   # shallow sutures between the interambulacral plates
        e, _k = kit.voronoi_plates(Vector((x, y, 0.0)), 28.0, 1.0)
        z -= 0.005 * e
    z += 0.03 * math.exp(-(d / 0.045) ** 2) * (1.0 - nh.smoothstep(0.75, 0.82, t)) * nh.smoothstep(0.0, 0.08, t)
    z += 0.03 * math.exp(-((t - 0.92) / 0.06) ** 2)
    return z


def col(co, n):
    x, y = co.x, co.y
    d, r = amb_dist(x, y)
    t = r / RD
    if n.z < 0.1:
        return PLATE_DARK
    e, k = kit.voronoi_plates(co, 28.0, 1.0)
    c = nh.lerp(PLATE, PLATE_DARK, 0.4 * k + 0.6 * e)
    if t > 0.84:
        e2, k2 = kit.voronoi_plates(co, 40.0, 4.0)
        c = nh.lerp(RIM, PLATE_DARK, 0.7 * e2)
    w = 0.045
    if d < w and t < 0.82:
        th = math.atan2(y, x)
        chevron = 0.5 + 0.5 * math.sin(r * 120 + (d / w) * 2.0)
        c = nh.lerp(AMB, AMB_LIGHT, 0.7 * nh.smoothstep(0.5, 0.9, chevron))
        c = nh.lerp(c, PLATE_DARK, 0.7 * (1 - nh.smoothstep(0.0, 0.006, d)))
    if r < 0.04:
        c = PLATE_DARK
    return c


def build():
    mb = nh.MeshBuilder()
    disc = kit.heightfield_disc(RD, h, n_r=36, n_a=120)
    nh.transform(disc, Matrix.Translation((0, 0, -0.01)))
    mb.add(disc, col)
    return kit.finish_fixed(mb, NAME)


if __name__ == "__main__":
    nh.run(build, NAME, **kit.VIEWS)
