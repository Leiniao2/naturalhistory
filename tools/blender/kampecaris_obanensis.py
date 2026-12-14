"""
Procedural Kampecaris obanensis (Silurian millipede-like myriapod, Kampecarida, from the
island of Kerrera near Oban, Scotland, dated by U/Pb zircons to about 425 million years
ago, one of the oldest land animals known) for map colonies (Ground style).

About 2-3 cm long and slender (length about 10x width, fossil photo with 1 cm bar). A
cylindrical trunk of 14 simple ring-like segments behind the head, tapering slightly
toward the front, ending in a swollen tail segment that narrows into a small anal segment
(Wikipedia after Almond 1985 / Brookfield et al. 2020). One pair of short legs per ring
(as in Peach's drawing of Kampecaris), a small head with short jointed antennae.
Dark brown with paler segment margins (colour inferred).

Own geometry (cylindrical rings; the old nh_arthropleura build gave a hollow tent of
flat tergites). Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/kampecaris_obanensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/KampecarisObanensis.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
from mathutils import Vector  # noqa: E402

NAME = "KampecarisObanensis"
RING = (0.30, 0.19, 0.11)
MARGIN = (0.56, 0.42, 0.28)
UNDER = (0.50, 0.40, 0.28)
LEG = (0.48, 0.35, 0.22)
LEG_TIP = (0.28, 0.19, 0.11)
EYE = (0.05, 0.04, 0.03)

NSEG = 14
Y_HEAD, Y0, Y1 = -0.70, -0.62, 0.62
R = 0.070
ZC = 0.105


def radius(t):
    """Half-width along the trunk: slightly narrower in front, a swollen last ring."""
    return R * (0.82 + 0.18 * min(1.0, t * 1.6)) * (1 + 0.18 * math.exp(-((t - 0.93) / 0.05) ** 2))


def bend_x(y):
    return 0.05 * math.sin(y * 3.2)


def build():
    mb = nh.MeshBuilder()
    seg = (Y1 - Y0) / NSEG
    pts, radii = [], []
    sub = 6
    for i in range(NSEG * sub + 1):
        u = i / (NSEG * sub)
        y = Y0 + (Y1 - Y0) * u
        f = (i % sub) / sub
        groove = 1 - 0.10 * math.exp(-((min(f, 1 - f)) / 0.12) ** 2)
        pts.append((bend_x(y), y, ZC))
        radii.append(radius(u) * groove)
    # anal segment: a short narrow cone behind the swollen last ring
    for k, (dy, rr) in enumerate(((0.03, 0.045), (0.06, 0.032), (0.08, 0.0))):
        pts.append((bend_x(Y1 + dy), Y1 + dy, ZC - 0.005))
        radii.append(rr)
    radii[0] = radius(0.0) * 0.8

    def ring_color(co, n):
        u = ((co.y - Y0) / seg) % 1.0
        c = nh.lerp(RING, MARGIN, 0.7 * nh.smoothstep(0.75, 0.95, u))
        return nh.lerp(c, UNDER, nh.smoothstep(0.1, -0.6, n.z))
    mb.add(nh.tube(pts, radii, sides=16, scale_xy=(1.0, 0.92)), ring_color)
    # head: small rounded capsule, short jointed antennae, eye spots
    hx = bend_x(Y_HEAD)
    mb.add(nh.uv_ellipsoid((hx, Y_HEAD + 0.01, ZC - 0.01), (0.060, 0.065, 0.052), segments=14, rings=8), RING)
    for s in (-1, 1):
        mb.add(nh.uv_ellipsoid((hx + s * 0.045, Y_HEAD - 0.01, ZC + 0.015), (0.012, 0.012, 0.010), 6, 4), EYE)
        b = Vector((hx + s * 0.03, Y_HEAD - 0.045, ZC + 0.005))
        apts = [b, b + Vector((s * 0.03, -0.05, 0.02)), b + Vector((s * 0.06, -0.10, 0.02)),
                b + Vector((s * 0.08, -0.15, 0.0))]
        mb.add(ec.jointed_leg(apts, 0.010, 0.004, sides=5), LEG)
    # one pair of short legs per ring, plus one on the head's collum
    for i in range(NSEG + 1):
        t = max(0.0, (i - 0.5) / NSEG)
        y = Y0 + (i - 0.5) * seg if i else Y0 - 0.02
        r = radius(t)
        x0 = bend_x(y)
        for s in (-1, 1):
            r0 = Vector((x0 + s * r * 0.55, y, ZC - r * 0.75))
            knee = Vector((x0 + s * (r + 0.035), y - 0.005, ZC - r * 0.35))
            foot = Vector((x0 + s * (r + 0.06), y + 0.01, 0.0))
            mb.add(ec.jointed_leg([r0, knee, foot], 0.011, 0.004, sides=5),
                   lambda co, n: nh.lerp(LEG, LEG_TIP, nh.smoothstep(0.05, 0.0, co.z)))
    obj = mb.to_object(NAME, roughness=0.5)
    vs = obj.data.vertices
    ys = [v.co.y for v in vs]
    zmin = min(v.co.z for v in vs)
    off = Vector((0.0, -(min(ys) + max(ys)) / 2, -zmin))
    for v in vs:
        v.co += off
    return obj


if __name__ == "__main__":
    nh.run(build, NAME, ground=(0.24, 0.22, 0.14), views=((35, 30), (0, 75), (-90, 10)))
