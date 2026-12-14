"""
Procedural Fordilla troyensis (Early Cambrian), the earliest known bivalve, for the map
(Fixed style).

A tiny clam, about 4 mm long and 2.5 mm high: two equal, thin, laterally compressed valves,
suboval and longer than high (H/L ~0.62), the small beaks (umbones) set far forward (about a
quarter of the length from the front) and curled slightly forward, a nearly straight hinge
line along the top, the hind end broad and rounded, and fine concentric growth lines
(Walcott's figure of the type material; Pojeta, Runnegar & Kriz 1973). The valves gape a
little along the bottom, where a pale muscular foot reaches down and forward; the shell
stands on its lower edge as when half dug in. Colours are speculative: a pale horn-brown
shell with darker growth bands.

Usage:
  blender --background --python tools/blender/fordilla_troyensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Fordilla.fbx
Pivot at the base (z = 0), front (beaks) toward -Y.
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Matrix, Vector, noise  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_b3_bivalves_shell as sh  # noqa: E402

NAME = "Fordilla"
SHELL = (0.80, 0.69, 0.52)
SHELL_DARK = (0.50, 0.38, 0.26)
BEAK = (0.90, 0.82, 0.68)
FOOT = (0.92, 0.74, 0.62)

UMBO = (-0.27, 0.27)   # (y, z) of the beak: far forward, at the hinge line
# suboval, H/L 0.62: short narrow front below the beak, near-straight hinge, broad round rear,
# gently convex ventral margin rising toward the front
OUT = sh.outline_from_pts([(-0.50, 0.08), (-0.45, 0.20), (-0.36, 0.28), (-0.24, 0.31), (-0.02, 0.29),
                           (0.22, 0.25), (0.40, 0.17), (0.50, 0.04), (0.48, -0.10), (0.39, -0.21),
                           (0.24, -0.29), (0.02, -0.33), (-0.20, -0.29), (-0.36, -0.21), (-0.45, -0.10)])
INFL = 0.165          # each valve; both together ~0.33 of the length (laterally compressed)


def growth(u, v):
    return sh.conc(u, v, UMBO, 62.0)


def col(p, n):
    u, v = p.y, p.z
    d = sh.dist(u, v, UMBO)
    g = growth(u, v)
    band = 0.5 + 0.5 * math.sin(d * 19.0 + 0.4 * noise.noise(p * 3))
    c = nh.lerp(SHELL, SHELL_DARK, 0.30 * nh.smoothstep(0.55, 1.0, g) + 0.25 * nh.smoothstep(0.6, 1.0, band))
    c = nh.lerp(c, BEAK, 0.6 * nh.smoothstep(0.16, 0.03, d))
    return nh.lerp(c, SHELL_DARK, 0.8 * nh.smoothstep(0.012, 0.004, abs(p.x)))


def build():
    mb = nh.MeshBuilder()
    sh.clam(mb, Matrix.Identity(4), OUT, INFL, col, peak=(-0.14, 0.08), power=0.5,
            n_r=24, n_a=64, inner=False)
    # the foot pushes down and forward out of the ventral gape
    foot = [(0, -0.20, -0.20), (0, -0.30, -0.25), (0, -0.40, -0.28), (0, -0.48, -0.285)]
    mb.add(nh.tube(foot, [0.045, 0.05, 0.04, 0.0], sides=10, scale_xy=(0.7, 1.0)), FOOT)
    obj = mb.to_object(NAME, roughness=0.55)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, NAME, **sh.VIEWS)
