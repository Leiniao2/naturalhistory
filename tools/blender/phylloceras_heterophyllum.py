"""
Procedural Phylloceras heterophyllum (Jurassic-Cretaceous ammonite, one of the longest-lived
ammonite lines, a specialist of deep open water) for map colonies (Swim style, swims
backward). A smooth, tightly coiled (involute), strongly compressed shell about 15 cm
across, almost free of ribs or ornament, with only fine growth lines. The living animal
sits in the aperture: a fleshy head with big eyes and ten arms. The coil stands upright with
the aperture at the bottom; faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/phylloceras_heterophyllum.py -- [--render out.png]

Output: Assets/Resources/Models/Species/PhyllocerasHeterophyllum.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_ammonite as am  # noqa: E402
from mathutils import Vector  # noqa: E402

CREAM = (0.88, 0.82, 0.70)
TAN = (0.70, 0.58, 0.42)
DORSUM = (0.48, 0.38, 0.28)

W = 1.7
K = math.log(W) / math.tau
WHORLS = 4.4
A_END = -math.pi / 2
PHI = [0.0, 0.15, 0.32, 0.5, 0.72, 1.0, 1.3, 1.65, 2.05, 2.5, 2.9]
PHI = PHI + [math.pi] + [-p for p in reversed(PHI[1:])]


def outer(a):
    return math.exp(K * (a - A_END))


def radial(a):
    return Vector((0.0, -math.cos(a), math.sin(a)))


def section(phi):
    c, s = math.cos(phi), math.sin(phi)
    n = 2.4
    u = math.copysign(abs(c) ** (2 / n), c)
    v = math.copysign(abs(s) ** (2 / n), s)
    return u, v


def shell():
    rings, colors = [], []
    a = A_END - WHORLS * math.tau
    i = 0
    while True:
        w = (a - (A_END - WHORLS * math.tau)) / (WHORLS * math.tau)
        ro = outer(a)
        rd = outer(a - math.tau) * 0.18   # involute: deeply overlapping whorls
        rc, hh = (ro + rd) / 2, (ro - rd) / 2
        hw = 0.72 * hh
        e = radial(a)
        line = 1.0 if i % 3 == 0 else 0.0
        line *= 1.0 - nh.smoothstep(0.93, 1.0, w)
        ring, cols = [], []
        for phi in PHI:
            u, v = section(phi)
            ap = abs(phi)
            k = 1.0 + 0.015 * line
            ring.append(e * (rc + u * hh * k) + Vector((v * hw * k, 0, 0)))
            col = nh.lerp(CREAM, TAN, nh.smoothstep(0.3, 1.0, ap))
            col = tuple(x * (0.94 if line else 1.0) for x in col)
            col = nh.lerp(col, DORSUM, nh.smoothstep(2.3, 2.9, ap))
            cols.append(tuple(min(1.0, x) for x in col))
        rings.append(ring)
        colors.append(cols)
        if a >= A_END - 1e-6:
            break
        lines = 46 + 30 * w
        a = min(A_END, a + math.tau / (2 * lines))
        i += 1
    return am.grid_mesh(rings, colors), radial(A_END) * (outer(A_END) + outer(A_END - math.tau) * 0.18) / 2, \
        (outer(A_END) - outer(A_END - math.tau) * 0.18) / 2


def build():
    mb = nh.MeshBuilder()
    bm, aperture, hh = shell()
    mb.add(bm, None)
    am.soft_body(mb, aperture, (0, -1, 0), (0, 0, 1), hh * 0.65, arm_len=2.3, droop=0.4)
    obj = mb.to_object("PhyllocerasHeterophyllum", roughness=0.4)
    corners = [Vector(c) for c in obj.bound_box]
    centre = sum(corners, Vector()) / 8
    for v in obj.data.vertices:
        v.co -= centre
    return obj


if __name__ == "__main__":
    nh.run(build, "PhyllocerasHeterophyllum", views=((35, 20), (-90, 5), (0, 10), (30, 50)))
