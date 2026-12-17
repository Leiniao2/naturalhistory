"""
Procedural Jurarchaea zherikhini (Late Jurassic, Karatau, Kazakhstan; an archaeid "pelican"
or "assassin" spider a few millimetres long) for map colonies (Ground style).

The pelican-spider look: a low thorax from which the head rises on a long "neck", tilted
forward, with the eyes on top and a pair of very long, slender chelicerae hanging down
in front like a pelican's bill, each with a small fang at the tip that it uses to spear
other spiders; small palps; a tall, humped, globular abdomen with pale chevrons;
slender banded legs. Reddish brown. Built with nh_ar_fossil_spider.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/jurarchaea_zherikhini.py -- [--render out.png]

Output: Assets/Resources/Models/Species/JurarchaeaZherikhini.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_ar_fossil_spider as sp  # noqa: E402
from mathutils import Vector  # noqa: E402

NAME = "JurarchaeaZherikhini"
CARAPACE = (0.46, 0.22, 0.11)
NECK = (0.40, 0.19, 0.10)
ABDOMEN = (0.34, 0.20, 0.12)
MOTTLE = (0.70, 0.56, 0.38)
LEG = (0.60, 0.40, 0.22)
LEG_DARK = (0.26, 0.14, 0.07)
FANG = (0.08, 0.04, 0.02)

BASE = 0.09


def build():
    mb = nh.MeshBuilder()
    cr = (0.11, 0.13, 0.05)
    c = Vector((0, -0.12, BASE + cr[2]))
    sp.cephalothorax(mb, c, cr, CARAPACE, front_narrow=0.35)
    # the long neck rising forward to the raised head
    n0 = c + Vector((0, -cr[1] * 0.5, cr[2] * 0.3))
    head = Vector((0, c.y - 0.24, BASE + 0.36))
    mid = n0.lerp(head, 0.5) + Vector((0, 0.03, 0.02))
    mb.add(nh.tube([n0 + Vector((0, 0.03, -0.01)), n0, mid, head], [0.085, 0.070, 0.046, 0.042], sides=14), sp.glossy(NECK))
    mb.add(nh.uv_ellipsoid(head, (0.050, 0.055, 0.045), 10, 7), sp.glossy(CARAPACE))
    sp.eyes(mb, head + Vector((0, -0.01, 0.04)), 0.020, 0.0065, n_pairs=3)
    # long "pelican bill" chelicerae: down and forward from the front of the head
    for s in (-1, 1):
        # long 'pelican bill' chelicerae: broad, slightly flattened, lying side by side, hanging
        # down and forward from the head, fangs curving inward at the tips (Afrarchaea photos)
        r0 = head + Vector((s * 0.021, -0.038, -0.012))
        tip = Vector((s * 0.020, head.y - 0.125, BASE * 0.55))
        knee = r0.lerp(tip, 0.45) + Vector((0, -0.018, 0.0))
        mb.add(nh.tube([r0, knee, tip.lerp(knee, 0.15), tip], [0.022, 0.020, 0.017, 0.013], sides=10),
               sp.glossy(NECK))
        f0 = tip + Vector((0, -0.004, -0.004))
        mb.add(nh.tube([f0, f0 + Vector((-s * 0.010, 0.004, -0.016)), f0 + Vector((-s * 0.022, 0.012, -0.020))],
                       [0.007, 0.005, 0.0], sides=6), sp.glossy(FANG, gloss=0.8))
        # small palps from the thorax front
        p0 = c + Vector((s * 0.05, -cr[1] * 0.8, -0.01))
        sp.ar.jointed(mb, [p0, p0 + Vector((s * 0.03, -0.05, 0.03)), p0 + Vector((s * 0.03, -0.09, -0.01))],
                      [0.010, 0.009, 0.007], sp.glossy(LEG))
    # tall, humped abdomen with pale chevrons
    ac = Vector((0, 0.16, BASE + 0.16))
    ar_ = (0.15, 0.17, 0.17)

    def abd(co, n):
        k = ABDOMEN
        # pale chevrons down the back, and a pale band round the front
        v = (co.y - ac.y) / ar_[1]
        if n.z > 0.1 and abs(co.x) < 0.11 and (abs(co.x) * 5 - v * 2.5) % 1.0 < 0.3:
            k = MOTTLE
        if v < -0.55 and n.z > -0.2:
            k = nh.lerp(k, MOTTLE, 0.6)
        return nh.lerp(tuple(x * 0.45 for x in k), k, nh.smoothstep(-0.5, 0.5, n.z))
    sp.abdomen_smooth(mb, ac, ar_, abd, segs=20, rings=14)
    mb.add(nh.tube([c + Vector((0, cr[1] * 0.8, 0)), ac + Vector((0, -ar_[1] * 0.85, -0.06))], [0.03, 0.03],
                   sides=6), sp.glossy(CARAPACE))
    # seven-podomere legs, banded; leg I longest (archaeids)
    sp.fine_legs(mb, c, cr, BASE,
                 ((-0.80, -0.42, 0.60, 0.28), (-0.30, -0.14, 0.64, 0.28),
                  (0.20, 0.14, 0.54, 0.23), (0.70, 0.42, 0.58, 0.27)),
                 0.0125, LEG, LEG_DARK, light_frac=0.45, bands=(0, 2, 0, 2, 2, 1), spines=2, seed=5)
    return sp.finish(mb, NAME, BASE)


if __name__ == "__main__":
    sp.run(build, NAME)
