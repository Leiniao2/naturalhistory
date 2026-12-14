"""
Procedural Pneumodesmus newmani (millipede from the Cowie Formation near Stonehaven,
Scotland; age debated: late Wenlock about 430 Ma (Wellman et al. 2023) or Pridoli-
Lochkovian about 414 Ma (Suarez et al. 2017; Brookfield et al.)) for map colonies
(Ground style). Known from a 1 cm fragment of six segments whose cuticle shows spiracles,
the oldest evidence of air breathing by an animal.

Built after the type fragment and the MUSE (Trento) life reconstruction: a cylindrical
millipede (length about 8x width) of tall domed rings, each with a transverse bar and
rows of roughly hexagonal bosses, small paranota (keels) set high on the sides, two pairs
of long slender legs per ring (diplosegments), a small head with short antennae.
Blackish with reddish bosses and legs (after the reconstruction; colour inferred).

Own geometry (the old nh_arthropleura build gave a hollow, flat tent with wide flanges).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/pneumodesmus_newmani.py -- [--render out.png]

Output: Assets/Resources/Models/Species/PneumodesmusNewmani.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
from mathutils import Vector  # noqa: E402

NAME = "PneumodesmusNewmani"
RING = (0.16, 0.13, 0.12)
MARGIN = (0.30, 0.20, 0.17)
UNDER = (0.36, 0.26, 0.22)
BOSS = (0.62, 0.22, 0.14)
LEG = (0.70, 0.26, 0.16)
LEG_TIP = (0.40, 0.14, 0.10)
EYE = (0.05, 0.04, 0.03)

NSEG = 18
Y_HEAD, Y0, Y1 = -0.70, -0.62, 0.62
R = 0.088
ZC = 0.135


def radius(t):
    """Half-width along the trunk: slightly narrower in front, a swollen last ring."""
    return R * (0.88 + 0.12 * min(1.0, t * 2.5)) * (1 - 0.35 * max(0.0, t - 0.85) / 0.15)


def bend_x(y):
    return 0.04 * math.sin(y * 3.0)


def build():
    mb = nh.MeshBuilder()
    seg = (Y1 - Y0) / NSEG
    pts, radii = [], []
    sub = 4
    for i in range(NSEG * sub + 1):
        u = i / (NSEG * sub)
        y = Y0 + (Y1 - Y0) * u
        f = (i % sub) / sub
        groove = 1 - 0.10 * math.exp(-((min(f, 1 - f)) / 0.12) ** 2)
        pts.append((bend_x(y), y, ZC))
        radii.append(radius(u) * groove)
    # anal segment: a short narrow cone behind the swollen last ring
    for k, (dy, rr) in enumerate(((0.02, 0.050), (0.04, 0.034), (0.055, 0.0))):
        pts.append((bend_x(Y1 + dy), Y1 + dy, ZC - 0.005))
        radii.append(rr)
    radii[0] = radius(0.0) * 0.8

    def ring_color(co, n):
        u = ((co.y - Y0) / seg) % 1.0
        c = nh.lerp(RING, MARGIN, 0.7 * nh.smoothstep(0.75, 0.95, u))
        return nh.lerp(c, UNDER, nh.smoothstep(0.1, -0.6, n.z))
    mb.add(nh.tube(pts, radii, sides=16, scale_xy=(1.0, 1.0)), ring_color)
    # head: small rounded capsule, short jointed antennae, eye spots
    hx = bend_x(Y_HEAD)
    mb.add(nh.uv_ellipsoid((hx, Y_HEAD + 0.02, ZC - 0.03), (0.078, 0.060, 0.058), segments=14, rings=8),
           lambda co, n: nh.lerp(RING, BOSS, 0.35 * nh.smoothstep(0.0, -0.8, n.y)))
    for s in (-1, 1):
        mb.add(nh.uv_ellipsoid((hx + s * 0.045, Y_HEAD - 0.01, ZC + 0.015), (0.012, 0.012, 0.010), 6, 4), EYE)
        b = Vector((hx + s * 0.03, Y_HEAD - 0.045, ZC + 0.005))
        apts = [b, b + Vector((s * 0.03, -0.05, 0.02)), b + Vector((s * 0.06, -0.10, 0.02)),
                b + Vector((s * 0.08, -0.15, 0.0))]
        mb.add(ec.jointed_leg(apts, 0.010, 0.004, sides=5), LEG)
    # each ring: transverse bar, bosses, small high paranota and two pairs of long slender legs
    for i in range(NSEG):
        t = (i + 0.5) / NSEG
        y = Y0 + (i + 0.5) * seg
        r = radius(t)
        x0 = bend_x(y)
        for dy, angs in ((-0.22, (-56, -28, 0, 28, 56)), (0.15, (-42, -14, 14, 42))):
            for a in angs:
                ar = math.radians(a)
                c = (x0 + math.sin(ar) * r * 0.98, y + dy * seg, ZC + math.cos(ar) * r * 0.98)
                mb.add(nh.uv_ellipsoid(c, (0.015, 0.013, 0.010), segments=5, rings=3), BOSS)
        for s in (-1, 1):
            mb.add(nh.uv_ellipsoid((x0 + s * r * 0.92, y, ZC + r * 0.38), (0.030, seg * 0.36, 0.012), segments=8,
                                   rings=4), MARGIN)
            for dy in (-0.22, 0.22):
                yy = y + dy * seg
                r0 = Vector((x0 + s * r * 0.35, yy, ZC - r * 0.9))
                knee = Vector((x0 + s * (r + 0.035), yy - 0.01, ZC - r * 0.35))
                foot = Vector((x0 + s * (r + 0.065), yy + 0.012, 0.0))
                mb.add(ec.jointed_leg([r0, knee, foot], 0.009, 0.003, sides=4),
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
