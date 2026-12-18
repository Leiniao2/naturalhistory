"""
Procedural Margaritifera margaritifera (freshwater pearl mussel, clean rivers of Europe and
north-east North America; can live over 100 years) for map colonies (Fixed).

Big, thick, elongate mussels 10-15 cm long, kidney-shaped with a slightly hollowed lower edge,
dull brown-black with eroded beaks, shown whole (no river bed) in their life pose:
front end down, the gaping hind end up with the brown, fringed inhalant opening and the
smooth exhalant opening of the mantle showing. Pivot on the ground (z = 0), facing -Y.

Usage:
  blender --background --python tools/blender/margaritifera_margaritifera.py -- [--render out.png]

Output: Assets/Resources/Models/Species/MargaritiferaMargaritifera.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Matrix, Vector, noise  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_b3_bivalves_shell as sh  # noqa: E402

NAME = "MargaritiferaMargaritifera"
BLACK = (0.07, 0.06, 0.05)
BROWN = (0.26, 0.18, 0.10)
ERODED = (0.72, 0.68, 0.62)
MANTLE = (0.70, 0.50, 0.30)
MANTLE_DARK = (0.24, 0.16, 0.10)

UMBO = (-0.30, 0.22)
OUT = sh.outline_from_pts([(-0.56, 0.02), (-0.48, 0.16), (-0.26, 0.23), (0.15, 0.25), (0.50, 0.19), (0.63, 0.02),
                           (0.52, -0.14), (0.20, -0.13), (-0.05, -0.10), (-0.30, -0.12), (-0.48, -0.10)])


def col(p, n):
    d = sh.dist(p.y, p.z, UMBO)
    g = 0.5 + 0.5 * math.sin(d * 40 + noise.noise(p * 6) * 1.5)
    c = nh.lerp(BROWN, BLACK, 0.5 + 0.4 * nh.smoothstep(0.3, 1.0, g))
    c = nh.lerp(c, ERODED, 0.85 * nh.smoothstep(0.16, 0.05, d))
    return nh.lerp(c, BLACK, nh.smoothstep(0.02, 0.008, abs(p.x)))


def mussel(mb, m):
    sh.clam(mb, m, OUT, 0.12, col, peak=(-0.15, 0.10), power=0.7, gape=math.radians(4), hinge=(0.0, 0.24),
            n_r=9, n_a=32)
    s = m.to_scale().x
    # mantle openings between the gaping valves at the hind end
    for zc, rr, fr in ((0.04, 0.05, True), (0.12, 0.025, False)):
        c = m @ Vector((0.01, 0.60, zc))
        mb.add(nh.ellipsoid(tuple(c), (0.025 * s, rr * s * 0.5, rr * s * 1.2), subdivisions=2), MANTLE_DARK)
        if fr:
            for k in range(12):
                a = k / 12 * math.tau
                q = m @ Vector((0.02, 0.60 + math.cos(a) * rr, zc + math.sin(a) * rr))
                mb.add(nh.ellipsoid(tuple(q), (0.007 * s, 0.011 * s, 0.007 * s), subdivisions=1), MANTLE)


def grounded(mb, part, *args, **kw):
    """Build one shell into its own builder and set its lowest point on the floor (z = 0)."""
    tmp = nh.MeshBuilder()
    part(tmp, *args, **kw)
    z0 = min(v.co.z for v in tmp.bm.verts)
    for v in tmp.bm.verts:
        v.co.z -= z0
    mb.add(tmp.bm)


def finish(mb):
    obj = mb.to_object(NAME, roughness=0.65)
    nh.ground_to_zero(obj)
    vs = obj.data.vertices
    cx = (min(v.co.x for v in vs) + max(v.co.x for v in vs)) / 2
    cy = (min(v.co.y for v in vs) + max(v.co.y for v in vs)) / 2
    for v in vs:
        v.co.x -= cx
        v.co.y -= cy
    return obj


def build():
    mb = nh.MeshBuilder()
    for x, y, yaw, k in ((-0.35, -0.05, 25, 0.95), (0.05, 0.25, -10, 0.85), (0.40, -0.20, 40, 0.9), (0.0, -0.45, 70, 0.7)):
        m = (Matrix.Translation((x, y, -0.10)) @ Matrix.Rotation(math.radians(yaw), 4, "Z") @
             Matrix.Rotation(math.radians(48), 4, "X") @ Matrix.Translation((0, -0.05, 0)) @ Matrix.Scale(k, 4))
        grounded(mb, mussel, m)
    return finish(mb)


if __name__ == "__main__":
    nh.run(build, NAME, **sh.VIEWS)
