"""
Procedural Plagiostoma giganteum (giant file clam, Early Jurassic seas of England and Germany) for
map colonies (Fixed).

A large, lopsided fan-shaped file clam 10-15 cm long: the outline is an oblique oval, cut
nearly straight along the front (the long, flattened anterior slope) and broadly rounded behind,
with the beak near the front end of a short straight hinge drawn out into two small ears. The
broad valves are only gently convex and covered in very fine radiating lines crossed by a few
growth stops. The valves gape slightly along the front, showing a dark mantle edge. Creamy
white with faint buff rays and grey growth bands. Two lie on the blue-grey lime mud of the Lias
sea floor, one tied down by a few byssus threads. Pivot on the sea floor, facing -Y.

Usage:
  blender --background --python tools/blender/plagiostoma_giganteum.py -- [--render out.png]
  (add --quality --detail shell for the LODs and normal map)

Output: Assets/Resources/Models/Species/PlagiostomaGiganteum.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Matrix, Vector, noise  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_b3_bivalves_shell as sh  # noqa: E402

NAME = "PlagiostomaGiganteum"
CREAM = (0.90, 0.86, 0.76)
RAY = (0.74, 0.64, 0.48)
GROWTH = (0.56, 0.54, 0.50)
BEAK = (0.96, 0.94, 0.88)
MANTLE = (0.36, 0.24, 0.18)
BYSSUS = (0.68, 0.56, 0.30)
MUD = ((0.42, 0.44, 0.43), (0.54, 0.55, 0.52))

UMBO = (-0.20, 0.44)
HINGE = (0.0, 0.44)
# oblique oval: a long straight front slope (-u), a broad rounded hind margin (+u)
OUT = sh.outline_from_pts([(-0.20, 0.47), (-0.29, 0.36), (-0.38, 0.12), (-0.45, -0.16), (-0.44, -0.38),
                           (-0.28, -0.54), (0.02, -0.58), (0.30, -0.48), (0.48, -0.26), (0.52, 0.02),
                           (0.38, 0.26), (0.12, 0.42)])
LINES = 13.0     # radial lines per radian of fan angle


def line(u, v):
    return sh.radial(u, v, UMBO, LINES)


def sculpt(u, v, t):
    return 0.006 * line(u, v) * nh.smoothstep(0.2, 0.6, t)


def col(p, n):
    d = sh.dist(p.x, p.y, UMBO)
    c = nh.lerp(CREAM, (0.84, 0.80, 0.70), 0.5 + 0.5 * noise.noise(p * 6))
    c = nh.lerp(c, RAY, 0.45 * nh.smoothstep(0.6, 1.0, line(p.x, p.y)) * nh.smoothstep(0.1, 0.4, d))
    g = math.sin(d * 14)
    c = nh.lerp(c, GROWTH, 0.45 * nh.smoothstep(0.8, 1.0, g) * nh.smoothstep(0.25, 0.5, d))
    return nh.lerp(c, BEAK, nh.smoothstep(0.15, 0.04, d))


def ears(m):
    """The two small ears at the ends of the straight hinge, as thin slabs."""
    front = [(-0.20, 0.47, 0), (-0.33, 0.47, 0), (-0.33, 0.41, 0), (-0.27, 0.36, 0)]
    back = [(0.02, 0.41, 0), (0.0, 0.47, 0), (-0.14, 0.47, 0), (-0.10, 0.42, 0)]
    out = []
    for pts in (list(reversed(front)), list(reversed(back))):
        bm = nh.flat_panel(pts, thickness=0.03)
        nh.transform(bm, m)
        out.append(bm)
    return out


def plagiostoma(mb, m, rnd, gape):
    inv = m.inverted()
    sh.clam(mb, m, OUT, 0.085, col, infl2=0.075, peak=(-0.14, 0.24), power=0.6, sculpt=sculpt,
            kind="lay", gape=gape, hinge=HINGE, n_r=12, n_a=76)
    for bm in ears(m):
        mb.add(bm, lambda co, n, inv=inv: col(inv @ co, n))
    # the dark mantle edge just inside the gape, along the front and lower margin
    pts = []
    for k in range(13):
        a = math.radians(150 + k * 9)
        r = OUT(a) * 0.93
        x, y = r * math.cos(a), r * math.sin(a)
        z = (HINGE[1] - y) * math.sin(gape) * 0.45
        pts.append(m @ Vector((x, y, z)))
    sh.mantle_edge(mb, pts, 0.014 * m.to_scale().x, MANTLE)
    sh.byssus(mb, m @ Vector((-0.30, 0.30, 0.0)), rnd, n=3, reach=0.06, spread=0.10, col=BYSSUS)


def build():
    mb = nh.MeshBuilder()
    rnd = sh.seeded(17)
    sh.mud(mb, 1.0, MUD, seed=12)
    for x, y, yaw, tilt, k, gape in ((-0.08, -0.04, 15, -3, 1.05, 2.5), (0.56, 0.42, -130, 2, 0.55, 1.5)):
        m = (Matrix.Translation((x, y, 0.10 * k)) @ Matrix.Rotation(math.radians(yaw), 4, "Z") @
             Matrix.Rotation(math.radians(tilt), 4, "Y") @ Matrix.Scale(k, 4))
        plagiostoma(mb, m, rnd, math.radians(gape))
    sh.gravel(mb, 0.9, ((0.36, 0.38, 0.37), (0.60, 0.60, 0.56)), rnd, n=10, size=(0.02, 0.04))
    return sh.finish_fixed(mb, NAME, roughness=0.5)


if __name__ == "__main__":
    nh.run(build, NAME, **sh.VIEWS)
