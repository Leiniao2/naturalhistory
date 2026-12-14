"""
Procedural Carbonicola communis (a non-marine bivalve of the Late Carboniferous coal swamps of
Europe) for map colonies (Fixed).

Smooth, elongate oval mussels about 4-5 cm long, the low beaks set well forward and the hind end
long and rounded, dark olive-brown with fine growth lines, living upright in the grey mud of the
rivers and lakes of the coal forests, hind end up with short siphons, one washed out lying on
the mud among fallen pieces of horsetail stem. Pivot on the bed, facing -Y.

Usage:
  blender --background --python tools/blender/carbonicola_communis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/CarbonicolaCommunis.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Matrix, Vector, noise  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_b3_bivalves_shell as sh  # noqa: E402

NAME = "CarbonicolaCommunis"
OLIVE = (0.30, 0.26, 0.14)
DARK = (0.13, 0.11, 0.07)
PALE = (0.56, 0.50, 0.36)
SIPHON = (0.66, 0.54, 0.38)
STEM = (0.34, 0.36, 0.18)
NODE = (0.22, 0.24, 0.12)

# Trueman & Weir / Eagar: subovate-oblong valves, H/L ~0.55, swollen, the low beaks at ~1/4 of the
# length from the short rounded front, an arched dorsal margin, a long rounded hind end and a
# gently convex ventral margin; smooth but for fine concentric growth lines.
# u = length (front -u), v = height (hinge +v).
UMBO = (-0.25, 0.28)
OUT = sh.outline_from_pts([(-0.49, 0.03), (-0.44, 0.17), (-0.33, 0.26), (-0.18, 0.29), (0.05, 0.27),
                           (0.28, 0.20), (0.45, 0.08), (0.50, -0.04), (0.40, -0.16), (0.12, -0.24),
                           (-0.20, -0.24), (-0.40, -0.16)])


def sculpt(u, v, t):
    """Fine concentric growth lines, a few stronger growth halts toward the margin."""
    x = sh.dist(u, v, UMBO) * 26 + 0.2 * noise.noise(Vector((u, v, 0)) * 5)
    fine = 0.0035 * (1.0 - (x - math.floor(x)))
    y = sh.dist(u, v, UMBO) * 6
    halt = 0.006 * nh.smoothstep(0.85, 1.0, y - math.floor(y))
    return (fine + halt) * nh.smoothstep(0.25, 0.6, t)


def col(p, n):
    d = sh.dist(p.y, p.z, UMBO)
    g = 0.5 + 0.5 * math.sin(d * 70 + noise.noise(p * 5))
    c = nh.lerp(OLIVE, DARK, 0.25 * nh.smoothstep(0.8, 1.0, g) + 0.3 * nh.smoothstep(0.3, 0.7, d))
    c = nh.lerp(c, PALE, 0.6 * nh.smoothstep(0.12, 0.03, d))
    return nh.lerp(c, DARK, nh.smoothstep(0.02, 0.008, abs(p.x)))


def shell(mb, m, siphon=True):
    sh.clam(mb, m, OUT, 0.15, col, peak=(-0.20, 0.14), power=0.55, sculpt=sculpt, n_r=13, n_a=44, inner=False)
    if siphon:
        s = m.to_scale().x
        sh.siphons(mb, m @ Vector((0, 0.46, 0.0)), (m.to_3x3() @ Vector((0, 1, 0.2))).normalized(), 0.12 * s,
                   0.035 * s, SIPHON, fringe=False, sides=8)


def stem(mb, a, b, r):
    a, b = Vector(a), Vector(b)
    mb.add(nh.tube([a, b], [r, r], sides=8),
           lambda co, n: nh.lerp(STEM, NODE, nh.smoothstep(0.7, 1.0, 0.5 + 0.5 * math.cos((co - a).length * 40))
                                 + 0.3 * (0.5 + 0.5 * math.cos(math.atan2(co.y, co.x) * 14))))


def build():
    mb = nh.MeshBuilder()
    sh.mud(mb, 0.95, ((0.26, 0.26, 0.24), (0.36, 0.35, 0.32)))
    # upright in the mud, front end down, the swollen hind half and the short siphons out
    for x, y, z, yaw, tilt, k in ((-0.30, -0.10, 0.10, 15, 42, 0.9), (0.18, 0.25, 0.08, -30, 48, 0.8),
                                  (0.36, -0.22, 0.07, 60, 45, 0.75), (-0.25, 0.40, 0.06, 120, 50, 0.7)):
        m = (Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(yaw), 4, "Z") @
             Matrix.Rotation(math.radians(tilt), 4, "X") @ Matrix.Scale(k, 4))
        shell(mb, m)
    m = (Matrix.Translation((-0.05, -0.45, 0.06)) @ Matrix.Rotation(math.radians(-25), 4, "Z") @
         Matrix.Rotation(math.radians(-80), 4, "Y") @ Matrix.Scale(0.65, 4))
    shell(mb, m, siphon=False)
    stem(mb, (-0.75, 0.05, 0.04), (-0.15, 0.70, 0.04), 0.035)
    stem(mb, (0.45, 0.55, 0.03), (0.75, 0.10, 0.03), 0.025)
    return sh.finish_buried(mb, NAME, roughness=0.55)


if __name__ == "__main__":
    nh.run(build, NAME, **sh.VIEWS)
