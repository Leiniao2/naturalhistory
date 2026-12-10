"""
Procedural Pinctada margaritifera (black-lip pearl oyster, Indo-Pacific reefs and lagoons; the
oyster of the black pearls of Tahiti) for map colonies (Fixed).

Three large, flat, roundish shells 15-25 cm across with a long straight hinge, shown resting
on the sea floor with their byssus threads trailing (only the animals: in life they hang from
reef rock, which is not modelled): dark grey-green outside, covered in concentric rows of pale,
flaky, overlapping scales (lamellae) that radiate from the beak in pale streaks and stick out
past the margin as a fringe of thin flat spines. The one lying flat gapes, showing the inside:
shimmering silvery mother-of-pearl ringed by a broad black lip, and the dark fringed mantle.
Pivot on the sea floor, facing -Y.

Usage:
  blender --background --python tools/blender/pinctada_margaritifera.py -- [--render out.png]

Output: Assets/Resources/Models/Species/PinctadaMargaritifera.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Matrix, Vector, noise  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_b3_bivalves_shell as sh  # noqa: E402

NAME = "PinctadaMargaritifera"
DARK = (0.12, 0.16, 0.13)
GREEN = (0.24, 0.30, 0.24)
PALE = (0.74, 0.74, 0.62)
LIP = (0.04, 0.04, 0.05)
NACRE = (0.80, 0.82, 0.86)
PINK = (0.86, 0.72, 0.80)
TEAL = (0.62, 0.84, 0.82)
MANTLE = (0.16, 0.14, 0.14)
BYSSUS = (0.50, 0.42, 0.24)

UMBO = (-0.06, 0.43)
HINGE = (0.0, 0.44)
OUT = sh.outline_from_pts([(0.0, 0.44), (-0.30, 0.45), (-0.44, 0.30), (-0.51, 0.02), (-0.44, -0.28),
                           (-0.22, -0.47), (0.05, -0.52), (0.30, -0.43), (0.48, -0.20), (0.52, 0.08),
                           (0.44, 0.34), (0.30, 0.45)])
RAYS = 13.0


def lamella(u, v):
    """Sawtooth 0..1 of the stacked concentric growth scales."""
    x = sh.dist(u, v, UMBO) * 11 + 0.25 * noise.noise(Vector((u, v, 0)) * 5)
    return 1.0 - (x - math.floor(x))


def ray(u, v):
    return sh.radial(u, v, UMBO, RAYS) ** 2


def sculpt(u, v, t):
    return (0.018 * lamella(u, v) * (0.35 + 0.65 * ray(u, v)) * nh.smoothstep(0.15, 0.5, t))


def warp(u, v):
    return 0.012 * (ray(u, v) - 0.4) * nh.smoothstep(0.55, 0.95, sh.dist(u, v, UMBO))


def make_col(m, side):
    rinv = m.inverted().to_3x3()

    def col(p, n):
        u, v = p.x, p.y
        d = sh.dist(u, v, UMBO)
        inner = (rinv @ n).normalized().z * side < 0.0
        if inner:   # inside: black lip round the margin, pearly nacre within
            irid = 0.5 + 0.5 * noise.noise(p * 9)
            c = nh.lerp(nh.lerp(PINK, TEAL, irid), NACRE, 0.55)
            rr = math.hypot(u, v) / OUT(math.atan2(v, u))
            return nh.lerp(c, LIP, nh.smoothstep(0.70, 0.80, rr))
        c = nh.lerp(DARK, GREEN, 0.5 + 0.5 * noise.noise(p * 6))
        c = nh.lerp(c, PALE, 0.8 * nh.smoothstep(0.55, 0.95, lamella(u, v)) * ray(u, v) * nh.smoothstep(0.08, 0.2, d))
        c = nh.lerp(c, PALE, 0.25 * nh.smoothstep(0.85, 1.0, lamella(u, v)))
        return nh.lerp(c, (0.55, 0.52, 0.42), nh.smoothstep(0.1, 0.03, d))
    return col


def oyster(mb, m, gape, rnd):
    k = m.to_scale().x
    sh.clam(mb, m, OUT, 0.045, make_col(m, 1), infl2=0.07, col2=make_col(m, -1), peak=(-0.05, 0.22),
            power=0.6, sculpt=sculpt, kind="lay", gape=gape, hinge=HINGE, warp=warp, n_r=12, n_a=44)
    rot = m.to_3x3()
    # fringe of thin flat growth processes sticking out past the margin of both valves
    for side in (1, -1):
        for j in range(26):
            a = math.radians(190 + j * 6.4)
            R = OUT(a)
            base = Vector((R * math.cos(a) * 0.96, R * math.sin(a) * 0.96, side * 0.01))
            if side > 0 and gape:
                base = (Matrix.Translation((0, HINGE[1], 0)) @ Matrix.Rotation(-gape, 4, "X") @
                        Matrix.Translation((0, -HINGE[1], 0))) @ base
            out = Vector((math.cos(a), math.sin(a), 0.0))
            tip = base + out * rnd.uniform(0.05, 0.08) + Vector((0, 0, side * 0.012))
            mb.add(nh.tube([m @ base, m @ tip], [0.022 * k, 0.003 * k], sides=4, scale_xy=(1.0, 0.25)), PALE)
    if gape:   # dark fringed mantle between the gaping valves
        pts = []
        for q in range(17):
            a = math.radians(200 + q * 8.6)
            R = OUT(a) * 0.88
            y = R * math.sin(a)
            pts.append(m @ Vector((R * math.cos(a), y, (HINGE[1] - y) * math.sin(gape) * 0.45)))
        sh.mantle_edge(mb, pts, 0.018 * k, MANTLE)
    sh.byssus(mb, m @ Vector((-0.1, 0.40, -0.03)), rnd, n=4, reach=0.08, spread=0.12, col=BYSSUS,
              z=(m @ Vector((0, 0.4, -0.1))).z)


def build():
    mb = nh.MeshBuilder()
    rnd = sh.seeded(7)
    # one lying gaping, two leaning on edge beside it; each oyster is dropped so its lowest
    # point rests on the sea floor (z = 0)
    poses = [((Matrix.Translation((0.02, 0.12, 0.38)) @ Matrix.Rotation(math.radians(-15), 4, "Z") @
               Matrix.Rotation(math.radians(8), 4, "X") @ Matrix.Scale(0.8, 4)), math.radians(26)),
             ((Matrix.Translation((-0.30, -0.36, 0.38)) @ Matrix.Rotation(math.radians(20), 4, "Z") @
               Matrix.Rotation(math.radians(-75), 4, "X") @ Matrix.Rotation(math.radians(180), 4, "Z") @
               Matrix.Scale(0.75, 4)), 0.0),
             ((Matrix.Translation((0.48, 0.12, 0.36)) @ Matrix.Rotation(math.radians(-80), 4, "Z") @
               Matrix.Rotation(math.radians(-65), 4, "X") @ Matrix.Rotation(math.radians(180), 4, "Z") @
               Matrix.Scale(0.68, 4)), 0.0)]
    for m, gape in poses:
        part = nh.MeshBuilder()
        oyster(part, m, gape, rnd)
        zmin = min(v.co.z for v in part.bm.verts)
        for v in part.bm.verts:
            v.co.z -= zmin
        mb.add(part.bm)
    return sh.finish_fixed(mb, NAME, roughness=0.35)

if __name__ == "__main__":
    nh.run(build, NAME, **sh.VIEWS)
