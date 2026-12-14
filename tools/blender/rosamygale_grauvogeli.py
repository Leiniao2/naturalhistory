"""
Procedural Rosamygale grauvogeli (Middle Triassic, Grès à Voltzia of the northern Vosges,
France; a mygalomorph spider a few millimetres long, related to the funnel-web spiders)
for map colonies (Ground style).

A small, stout funnel-web-like mygalomorph: a glossy, near-black carapace with a low eye
mound and radial grooves, huge forward-jutting chelicerae with fangs folded under them,
a velvety dark-brown oval abdomen ending in the long, finger-like posterior spinnerets of
its family, and four pairs of thick, bristly legs. Built with nh_ar_fossil_spider.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/rosamygale_grauvogeli.py -- [--render out.png]

Output: Assets/Resources/Models/Species/RosamygaleGrauvogeli.fbx
"""

import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_ar_fossil_spider as sp  # noqa: E402
from mathutils import Vector  # noqa: E402

NAME = "RosamygaleGrauvogeli"
CARAPACE = (0.13, 0.08, 0.07)
GROOVE = (0.04, 0.03, 0.03)
ABDOMEN = (0.26, 0.17, 0.13)
ABD_DARK = (0.12, 0.08, 0.07)
LEG = (0.16, 0.10, 0.08)
LEG_DARK = (0.08, 0.05, 0.04)
HAIR = (0.34, 0.24, 0.17)
FANG = (0.05, 0.03, 0.02)

BASE = 0.075


def build():
    mb = nh.MeshBuilder()
    cr = (0.15, 0.18, 0.07)
    c = Vector((0, -0.24, BASE + cr[2]))
    top = sp.cephalothorax(mb, c, cr, CARAPACE, tubercle=0.022, grooves=GROOVE, front_narrow=0.2)
    sp.eyes(mb, top, 0.022, 0.0075, n_pairs=4)
    sp.chelicerae(mb, c, cr, CARAPACE, FANG, style="forward", size=1.35)
    sp.palps(mb, c, cr, LEG, length=1.2, r=0.02)
    # abdomen: velvety oval with a faint chevron pattern
    ac = Vector((0, 0.17, BASE + 0.10))
    ar_ = (0.17, 0.23, 0.125)

    def abd(co, n):
        v = (co.y - ac.y) / ar_[1]
        k = ABDOMEN
        if n.z > 0.2 and (abs(co.x) * 6 + v * 2.2) % 1.0 < 0.35 and abs(co.x) < 0.09:
            k = ABD_DARK
        return nh.lerp(tuple(x * 0.45 for x in k), k, nh.smoothstep(-0.5, 0.5, n.z))
    sp.abdomen_smooth(mb, ac, ar_, abd)
    rng = random.Random(7)
    for _ in range(60):  # short bristles over the abdomen
        d = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-0.1, 1))).normalized()
        p = ac + Vector((d.x * ar_[0], d.y * ar_[1], d.z * ar_[2])) * 0.97
        mb.add(nh.tube([p, p + (d + Vector((0, 0.8, 0.3))).normalized() * 0.03], [0.004, 0.0], sides=3), HAIR)
    # the long, jointed posterior spinnerets of hexathelids, curving up behind
    for s in (-1, 1):
        r0 = ac + Vector((s * 0.03, ar_[1] * 0.92, -0.03))
        pts = [r0, r0 + Vector((s * 0.025, 0.06, 0.01)), r0 + Vector((s * 0.045, 0.12, 0.03)),
               r0 + Vector((s * 0.055, 0.17, 0.06))]
        sp.ar.jointed(mb, pts, [0.016, 0.013, 0.010, 0.006], sp.glossy(ABDOMEN), ABD_DARK, sides=5)
    sp.legs(mb, c, cr, BASE,
            ((-0.85, -0.36, 0.48, 0.17), (-0.35, -0.14, 0.55, 0.19),
             (0.15, 0.10, 0.52, 0.17), (0.65, 0.42, 0.50, 0.20)),
            0.033, LEG, LEG_DARK, light_frac=0.3, bands=(1, 1, 1),
            hairs=12, hair_len=0.03, hair_col=HAIR, seed=5)
    return sp.finish(mb, NAME, BASE)


_tube = nh.tube


def round_tube(pts, radii, sides=8, **kw):
    """Rounder leg and chelicera segments (the kit's 6-sided tubes read as boxy close up); hairs
    (3-sided) stay as they are. Swapped in only while this script runs."""
    return _tube(pts, radii, sides=max(sides, 12) if sides >= 5 else sides, **kw)


if __name__ == "__main__":
    nh.tube = round_tube
    sp.run(build, NAME)
