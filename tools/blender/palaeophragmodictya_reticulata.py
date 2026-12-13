"""
Procedural Palaeophragmodictya reticulata (Ediacaran possible glass sponge) for the map, Fixed style.

A low, round dome sitting on the seabed, its surface netted with a raised lattice of fine
spicule bundles: radial struts crossed by concentric rings, with a small opening at the top.
One large and two small (no mat
or sediment modelled, only the animals). Pale ivory lattice over a buff-grey body. Pivot at the base
(z = 0), faces -Y.

Output: Assets/Resources/Models/Species/Palaeophragmodictya.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_b2_ediacaran_plan as ep  # noqa: E402
from mathutils import Vector  # noqa: E402

BODY = (0.60, 0.55, 0.46)
LATTICE = (0.86, 0.82, 0.72)
OSCULUM = (0.20, 0.17, 0.14)
SPINE = (0.88, 0.84, 0.74)
RADIALS = 24      # radiating struts (Gehling & Rigby 1996: reticulate radial + concentric ridges)
RINGS = 6         # concentric ridges crossing them


def net(r, th):
    """Raised lattice: strong radial struts, finer slightly wavy concentric rings."""
    radial = (0.5 + 0.5 * math.cos(th * RADIALS)) ** 10
    rr = r + 0.012 * math.sin(th * 7.0 + r * 9.0)
    ring = (0.5 + 0.5 * math.cos(rr * RINGS * math.tau)) ** 12 * 0.7
    return max(radial, ring) * nh.smoothstep(0.10, 0.20, r)


def height(r, th):
    h = 0.42 * (1 - r ** 2) ** 0.55 + 0.02
    h += 0.022 * net(r, th)
    h -= 0.06 * math.exp(-(r / 0.07) ** 2)
    return h


def color(r, th, co):
    c = nh.lerp(BODY, LATTICE, net(r, th) * 0.8)
    c = nh.lerp(c, OSCULUM, math.exp(-(r / 0.07) ** 2))
    return ep.mottle(c, co, 0.06)


def fringe(mb, x, y, R, n, seed):
    """Ray-like filaments (spicule tufts) splaying out from the margin of the dome."""
    import random
    rng = random.Random(seed)
    for k in range(n):
        th = (k + rng.random() * 0.5) / n * math.tau
        d = Vector((math.cos(th), math.sin(th), 0.0))
        ln = R * (0.22 + 0.12 * rng.random())
        p0 = Vector((x, y, 0.012 * R)) + d * R * 0.97
        p1 = p0 + d * ln * 0.55 + Vector((0, 0, 0.05 * ln))
        p2 = p0 + d * ln + Vector((0, 0, 0.02 * ln))
        mb.add(nh.tube([p0, p1, p2], [0.010 * R, 0.007 * R, 0.0], sides=4, scale_xy=(1.0, 0.5)), SPINE)


def build():
    mb = nh.MeshBuilder()
    for i, (x, y, R) in enumerate([(-0.05, 0.05, 0.42), (0.45, -0.30, 0.19), (-0.40, -0.34, 0.15)]):
        d = ep.polar_disc(R, lambda r, th, R=R: height(r, th) * R, color,
                          rings=int(16 * R / 0.42) + 6, segs=RADIALS * (4 if R > 0.3 else 2))
        ep.place(d[0], x, y)
        ep.add(mb, d)
        fringe(mb, x, y, R, int(52 * R / 0.42) + 14, 11 + i)
    return ep.finish(mb, "Palaeophragmodictya")


if __name__ == "__main__":
    ep.export(build, "Palaeophragmodictya")
