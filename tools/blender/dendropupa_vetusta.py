"""
Procedural Dendropupa vetusta (Late Carboniferous of Joggins, Nova Scotia; the oldest known
land snail, shell about 1 cm tall) for the map (Ground style).

A tiny, barrel-shaped (pupiform) land snail shell of about seven slowly widening, rounded
whorls with a blunt tip, crossed by fine, close-set raised ribs; found in the hollow stumps of
fallen club-moss trees in the coal-swamp forests. Shown crawling on its foot with two pairs of
tentacles, the upper pair carrying the eyes, as in living land snails (soft parts conjectural).
Pale horn-brown shell (colour conjectural). Built with nh_b3_gastropods_shell.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/dendropupa_vetusta.py -- [--render out.png]

Output: Assets/Resources/Models/Species/DendropupaVetusta.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_b3_gastropods_shell as gs  # noqa: E402

SHELL = (0.70, 0.56, 0.38)
RIB = (0.86, 0.76, 0.58)
SUTURE = (0.36, 0.26, 0.16)
FOOT = (0.52, 0.48, 0.44)
FOOT_DARK = (0.32, 0.29, 0.26)


def ang(a):
    return math.atan2(math.sin(a), math.cos(a))


def orn(u, th, a):
    return 0.06 * max(0.0, math.cos(th * 5.5 + ang(a) * 0.3)) ** 4


def shell_col(u, th, a, p):
    c = nh.lerp(SHELL, RIB, 0.8 * max(0.0, math.cos(th * 5.5 + ang(a) * 0.3)) ** 4)
    return nh.lerp(c, SUTURE, 0.7 * nh.smoothstep(2.3, 3.0, abs(ang(a))))


def build():
    mb = nh.MeshBuilder()
    bm, info = gs.coil(turns=7.0, W=1.16, T=8.5, S=0.82, sides=28, steps=60, r_end=0.13,
                       color=shell_col, orn=orn, aperture_col=(0.30, 0.24, 0.18))
    gs.orient(bm, info, at=(0.0, 0.0, 0.12), down=(0.3, 0.8, -1.0), axis=(0.0, 1.0, 0.8))
    mb.add(bm)
    gs.snail_body(mb, length=0.85, width=0.24, y0=0.22, col=gs.mottle(FOOT, FOOT_DARK, 30, 0.7),
                  tentacles=4, tent_len=0.22, head_r=0.07, tent_col=FOOT_DARK)
    obj = mb.to_object("DendropupaVetusta", roughness=0.55)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, "DendropupaVetusta", ground=(0.30, 0.26, 0.18), background=(0.10, 0.16, 0.12),
           views=((35, 30), (-90, 8), (90, 10), (0, 85)))
