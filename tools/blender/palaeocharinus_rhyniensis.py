"""
Procedural Palaeocharinus rhyniensis for the map: a trigonotarbid arachnid from the Early
Devonian (Pragian, about 410 million years ago) Rhynie chert of Aberdeenshire, Scotland;
a few millimetres long. Trigonotarbids were spider-like arachnids without silk glands or
venom and among the first land predators; the Rhynie chert preserves even their book
lungs, showing they breathed air.

A small, squarish carapace (prosoma) with a pair of median eyes on a small tubercle,
short chelicerae and pedipalps, four pairs of walking legs, and a broad, oval, flattened
opisthosoma whose tergites are split into a row of median plates and two rows of lateral
plates - the trigonotarbid hallmark.

Built with nh_dev_arthro pieces. Colours are unknown: dark chestnut brown.

Usage:
  blender --background --python tools/blender/palaeocharinus_rhyniensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Palaeocharinus.fbx (Ground: pivot on the ground,
facing -Y).
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from mathutils import Matrix, Vector  # noqa: E402

import nh_model as nh  # noqa: E402
import nh_dev_arthro as ar  # noqa: E402

NAME = "Palaeocharinus"

BODY = (0.30, 0.18, 0.10)
DARK = (0.09, 0.06, 0.04)
RIM = (0.48, 0.32, 0.18)
LEG = (0.36, 0.24, 0.14)
LEG_TIP = (0.50, 0.36, 0.22)
EYE = (0.70, 0.66, 0.55)

BASE = 0.10


def _opi_top(x, y, oc, orad):
    """Height of the opisthosoma's (flattened, gently domed) upper surface at (x, y)."""
    u = ((x / orad[0]) ** 2 + ((y - oc.y) / orad[1]) ** 2)
    return oc.z + orad[2] * math.sqrt(max(0.0, 1.0 - u)) ** 0.6


def build():
    mb = nh.MeshBuilder()
    # carapace: flat, narrowing to a rounded point in front (clypeus), widest behind
    c = Vector((0, -0.26, BASE + 0.035))
    cr = (0.15, 0.17, 0.045)

    def cara(n):
        return 0.65 if n.z < 0 else 1.0
    bm = nh.uv_ellipsoid(c, cr, 18, 9, deform=cara)
    for v in bm.verts:
        f = max(0.0, (c.y + 0.06 - v.co.y) / (cr[1] + 0.06))   # 0 behind the middle .. 1 at the front
        v.co.x = c.x + (v.co.x - c.x) * (1.0 - 0.62 * f ** 1.4)
    mb.add(bm, ar.glossy(BODY))
    mb.add(nh.uv_ellipsoid(c + Vector((0, -0.15, 0.0)), (0.035, 0.045, 0.022), 8, 5), ar.glossy(BODY))  # clypeus
    # median eyes on a low tubercle, small lateral eye tubercles
    t = c + Vector((0, -0.06, 0.042))
    mb.add(nh.uv_ellipsoid(t, (0.026, 0.024, 0.014), 8, 5), ar.glossy(BODY))
    for s in (-1, 1):
        mb.add(nh.ellipsoid(t + Vector((s * 0.012, -0.008, 0.010)), (0.008,) * 3, 1), EYE)
        mb.add(nh.ellipsoid(c + Vector((s * 0.10, -0.08, 0.030)), (0.007,) * 3, 1), EYE)
        # chelicerae hanging under the clypeus
        mb.add(nh.uv_ellipsoid(c + Vector((s * 0.03, -0.16, -0.035)), (0.025, 0.030, 0.028), 8, 5),
               ar.glossy(RIM))
    # opisthosoma: a broad, flattened oval shield
    oc = Vector((0, 0.13, BASE + 0.03))
    orad = (0.21, 0.27, 0.055)
    # one shield, its top stepped into 8 tergites (each sloping back up to a raised rear edge) and
    # split by two longitudinal grooves into a median and two lateral plate rows
    n = 8
    y_front, seg = oc.y - orad[1] * 0.92, orad[1] * 1.84 / n
    # poles along the body axis (no pinched pole on the back), fine rings for the tergite steps
    shield = nh.uv_ellipsoid((0, 0, 0), (orad[0], orad[2], orad[1]), 32, 48,
                             deform=lambda n_: 0.6 if n_.y < 0 else 1.0)
    nh.transform(shield, Matrix.Translation(oc) @ Matrix.Rotation(-math.pi / 2, 4, "X"))
    for v in shield.verts:
        if v.co.z > oc.z:
            ph = (v.co.y - y_front) / seg
            if 0.0 < ph < n:
                v.co.z += 0.012 * (ph - math.floor(ph)) * min(1.0, (v.co.z - oc.z) / (orad[2] * 0.08))
    base_col = ar.glossy(BODY)

    def shield_col(co, nn):
        k = base_col(co, nn)
        if nn.z > -0.15:
            ph = (co.y - y_front) / seg
            half = orad[0] * math.sqrt(max(0.05, 1.0 - ((co.y - oc.y) / orad[1]) ** 2))
            groove = 0.0
            if 0.0 < ph < n:
                groove = max(groove, 1.0 - nh.smoothstep(0.0, 0.14, ph - math.floor(ph)))
                groove = max(groove, 1.0 - nh.smoothstep(0.0, 0.05, abs(abs(co.x) - half * 0.40)))
            k = nh.lerp(k, DARK, 0.75 * groove)
            # lateral plates a shade lighter
            k = nh.lerp(k, RIM, 0.10 * nh.smoothstep(0.38, 0.45, abs(co.x) / max(half, 1e-6)))
        return k
    mb.add(shield, shield_col)
    mb.add(nh.tube([c + Vector((0, 0.12, -0.005)), oc - Vector((0, orad[1] * 0.9, 0.0))], [0.06, 0.07], sides=8),
           ar.glossy(BODY))
    # pygidium: the last small rings at the rear
    mb.add(nh.uv_ellipsoid(oc + Vector((0, orad[1] * 0.98, -0.01)), (0.04, 0.025, 0.02), 8, 4), ar.glossy(BODY))
    # leg-like pedipalps and four pairs of fairly stout legs
    for s in (-1, 1):
        root = Vector((s * 0.07, -0.38, BASE + 0.01))
        ar.jointed(mb, [root, root + Vector((s * 0.07, -0.06, 0.04)), root + Vector((s * 0.06, -0.14, 0.0)),
                        root + Vector((s * 0.05, -0.18, -0.05))],
                   [0.018, 0.016, 0.013, 0.008], ar.glossy(LEG), RIM)
        for hy, reach, splay in ((-0.36, -0.26, 0.42), (-0.30, -0.08, 0.50), (-0.23, 0.10, 0.49), (-0.16, 0.30, 0.44)):
            ar.leg(mb, s, (0.12, hy, BASE + 0.02), reach, splay, BASE + 0.14, 0.022, ar.glossy(LEG), RIM, LEG_TIP)
    return ar.finish_ground(mb, NAME, BASE + 0.02)


if __name__ == "__main__":
    nh.run(build, NAME, **ar.GROUND_VIEWS)
