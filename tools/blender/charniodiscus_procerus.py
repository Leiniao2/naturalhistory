"""
Procedural Charniodiscus procerus (Ediacaran arboreomorph frond) for the map, Fixed style.

A small lance-shaped frond (~0.4 as wide as long) held on a long bare stalk (~half the
0.5 m total height), anchored by a low bulbous disc holdfast ~0.2 of the height across. The leaf has a strong central axis and simple primary branches running straight out
to the margin, not the fractal rangeomorph branching of Charnia. Two fronds, one tall, one
young (no microbial mat modelled, only the animals). Greyish rose, darker branch furrows. Pivot at the base (z = 0), faces -Y.

Output: Assets/Resources/Models/Species/Charniodiscus.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_b2_ediacaran_plan as ep  # noqa: E402

CREST = (0.84, 0.66, 0.64)
BLADE = (0.70, 0.52, 0.50)
FURROW = (0.36, 0.22, 0.22)
AXIS = (0.60, 0.44, 0.40)
STALK = (0.55, 0.42, 0.38)
DISC = (0.66, 0.54, 0.46)


def leaf(length, prim):
    """Petalodium: lance-shaped, ~0.4 as wide as long, pointed tip, a raised central axis and
    broad primary branches that curve up toward the tip (Dunn et al. 2021 Fig. 6)."""
    width = length * 0.20

    def wfn(v):
        return math.sin(math.pi * min(1.0, 0.12 + 0.88 * v)) ** 0.7 * (1.0 - 0.45 * v ** 2)

    def stripes(s, v):
        a = abs(s)
        t = (v * prim - 0.9 * a ** 1.4 + (0.5 if s < 0 else 0)) % 1.0
        return 1.0 - nh.smoothstep(0.0, 0.16, min(t, 1 - t))

    def relief(s, v, front):
        ridge = 1.0 - stripes(s, v)
        edge = 1.0 - nh.smoothstep(0.75, 1.0, abs(s))
        return (0.022 * length * ridge * edge * (0.4 + 0.6 * abs(s))
                + 0.035 * length * nh.smoothstep(0.10, 0.0, abs(s)))

    def color(s, v, front):
        f = stripes(s, v)
        c = nh.lerp(CREST, BLADE, 0.3 + 0.3 * abs(s))
        c = nh.lerp(c, FURROW, f * 0.85)
        return nh.lerp(c, AXIS, nh.smoothstep(0.1, 0.0, abs(s)))

    return ep.blade(length, width, wfn, relief, color, nv=72, nu=28, thick=0.05 * length,
                    cup=0.12, bend=lambda v: -0.06 * length * v * v)


def disc_height(r, th):
    # low bulbous holdfast, largely buried, two or three faint growth rings
    return 0.035 * (1 - r ** 2) ** 0.5 + 0.003 * math.cos(r * 3 * math.tau) + 0.004


def disc_color(r, th, co):
    ring = 0.5 + 0.5 * math.cos(r * 3 * math.tau)
    c = nh.lerp(DISC, (0.48, 0.38, 0.32), ring * 0.4)
    return ep.mottle(nh.lerp(c, STALK, nh.smoothstep(0.3, 0.0, r)), co)


def frond(mb, x, y, h, yaw, lean=4.0):
    stalk = h * 0.52
    pts = [(0, 0, 0.0), (0, -0.01 * h, stalk * 0.5), (0, -0.025 * h, stalk + 0.02 * h)]
    st = nh.tube(pts, [0.03 * h, 0.022 * h, 0.018 * h], sides=10)
    mb.add(ep.place(st, x, y, yaw), STALK)
    p = leaf(h - stalk, 11)
    ep.place(p[0], 0, -0.025 * h, 0, 0, z=stalk)
    ep.place(p[0], x, y, yaw)
    ep.add(mb, p)
    d = ep.polar_disc(0.10 * h, lambda r, th: disc_height(r, th) * h, disc_color, rings=10, segs=32)
    ep.place(d[0], x, y)
    ep.add(mb, d)


def build():
    mb = nh.MeshBuilder()
    frond(mb, 0.0, 0.02, 0.50, 10)
    frond(mb, 0.13, -0.06, 0.30, -35)
    return ep.finish(mb, "Charniodiscus")


if __name__ == "__main__":
    ep.export(build, "Charniodiscus")
