"""
Procedural Lytoceras fimbriatum (Jurassic-Cretaceous ammonite, loosely coiled and an
opportunistic "disaster taxon" after mass extinctions) for map colonies (Swim style, swims
backward). A loosely coiled (evolute) shell about 18 cm across whose whorls barely touch,
giving it the look of a coiled snake, round in cross-section and covered in fine crinkled
growth lines rather than strong ribs. The living animal sits in the aperture: a fleshy head
with big eyes and ten arms. The coil stands upright with the aperture at the bottom; faces
-Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/lytoceras_fimbriatum.py -- [--render out.png]

Output: Assets/Resources/Models/Species/LytocerasFimbriatum.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_ammonite as am  # noqa: E402
from mathutils import Vector  # noqa: E402

CREAM = (0.85, 0.76, 0.60)
TAN = (0.66, 0.52, 0.36)
BAND = (0.50, 0.36, 0.22)

W = 1.55
K = math.log(W) / math.tau
WHORLS = 3.4
A_END = -math.pi / 2
PHI = [i / 16 * math.tau for i in range(16)]


def outer(a):
    return math.exp(K * (a - A_END))


def radial(a):
    return Vector((0.0, -math.cos(a), math.sin(a)))


def shell():
    rings, colors = [], []
    a = A_END - WHORLS * math.tau
    i = 0
    while True:
        w = (a - (A_END - WHORLS * math.tau)) / (WHORLS * math.tau)
        ro = outer(a)
        rd = outer(a - math.tau) * 0.92   # evolute: whorls barely touch
        rc, hh = (ro + rd) / 2, (ro - rd) / 2
        e = radial(a)
        crinkle = 1.0 if i % 2 == 0 else 0.0
        crinkle *= 1.0 - nh.smoothstep(0.93, 1.0, w)
        ring, cols = [], []
        for phi in PHI:
            c, s = math.cos(phi), math.sin(phi)
            k = 1.0 + 0.03 * crinkle
            ring.append(e * (rc + c * hh * k) + Vector((s * hh * k, 0, 0)))
            col = nh.lerp(CREAM, TAN, 0.3 + 0.2 * c)
            col = nh.lerp(col, BAND, 0.5 * crinkle)
            cols.append(tuple(min(1.0, x) for x in col))
        rings.append(ring)
        colors.append(cols)
        if a >= A_END - 1e-6:
            break
        ribs = 60 + 20 * w
        a = min(A_END, a + math.tau / (2 * ribs))
        i += 1
    return am.grid_mesh(rings, colors), radial(A_END) * (outer(A_END) + outer(A_END - math.tau) * 0.92) / 2, \
        (outer(A_END) - outer(A_END - math.tau) * 0.92) / 2


def build():
    mb = nh.MeshBuilder()
    bm, aperture, hh = shell()
    mb.add(bm, None)
    am.soft_body(mb, aperture, (0, -1, 0), (0, 0, 1), hh * 0.68, arm_len=2.2, droop=0.4)
    obj = mb.to_object("LytocerasFimbriatum", roughness=0.42)
    corners = [Vector(c) for c in obj.bound_box]
    centre = sum(corners, Vector()) / 8
    for v in obj.data.vertices:
        v.co -= centre
    return obj


if __name__ == "__main__":
    nh.run(build, "LytocerasFimbriatum", views=((35, 20), (-90, 5), (0, 10), (30, 50)))
