"""
Procedural Pleurotomaria anglica (Early Jurassic of England and western Europe; the type species
of the slit snails, shell up to about 8-10 cm across) for the map (Swim style).

A big, top-shaped (trochiform) shell with a broad, gently convex base and about six whorls, each
crossed by spiral cords and beaded with knobs, and wrapped by a smooth slit band (selenizone)
near the middle: the trace of a deep slit cut back from the lip of the aperture, through which
waste water left the mantle, as in the living slit snails that still graze sponges in deep
water. Shown crawling, the slit open at the lip. Cream with orange-red flame stripes like its
living relatives (colour conjectural). Built with nh_b3_gastropods_shell.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/pleurotomaria_anglica.py -- [--render out.png]

Output: Assets/Resources/Models/Species/PleurotomariaAnglica.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_b3_gastropods_shell as gs  # noqa: E402

SHELL = (0.90, 0.82, 0.66)
FLAME = (0.72, 0.34, 0.18)
BAND = (0.80, 0.72, 0.56)
FOOT = (0.72, 0.58, 0.46)
FOOT_DARK = (0.50, 0.38, 0.30)
SB = 0.35          # angle of the slit band round the whorl (0 = outer, + = toward the apex)


def ang(a):
    return math.atan2(math.sin(a), math.cos(a))


def orn(u, th, a):
    d = ang(a)
    k = 0.03 * max(0.0, math.cos(d * 7)) ** 4                               # spiral cords
    if d > SB + 0.15:                                                      # beaded upper cords
        k += 0.05 * max(0.0, math.cos(th * 5)) ** 6
    k -= 0.03 * math.exp(-((d - SB) / 0.10) ** 2)                          # sunk slit band
    if d < -0.6:                                                           # flatter base
        k -= 0.12 * nh.smoothstep(-0.6, -1.6, d)
    return k


def shell_col(u, th, a, p):
    d = ang(a)
    c = SHELL
    fl = 0.5 + 0.5 * math.sin(th * 2.6 + d * 0.8)
    if d > -0.9:
        c = nh.lerp(c, FLAME, 0.85 * nh.smoothstep(0.55, 0.8, fl))
    c = nh.lerp(c, BAND, math.exp(-((d - SB) / 0.09) ** 2))
    if u > 0.975 and abs(d - SB) < 0.08:                                   # the slit itself
        c = (0.15, 0.10, 0.08)
    return c


def build():
    mb = nh.MeshBuilder()
    bm, info = gs.coil(turns=6.5, W=1.8, T=1.9, S=0.68, sides=40, steps=50, r_end=0.30, flat=0.9,
                       color=shell_col, orn=orn, aperture_col=(0.55, 0.50, 0.44))
    gs.orient(bm, info, at=(0.02, -0.02, 0.14), down=(1.0, -0.4, -0.3), axis=(-0.3, 0.35, 1.0))
    mb.add(bm)
    gs.snail_body(mb, length=1.0, width=0.40, y0=0.40, col=gs.mottle(FOOT, FOOT_DARK, 25, 0.6),
                  tentacles=2, tent_len=0.2, head_r=0.09)
    obj = mb.to_object("PleurotomariaAnglica", roughness=0.5)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, "PleurotomariaAnglica", ground=(0.55, 0.52, 0.44), background=(0.05, 0.15, 0.18),
           views=((35, 30), (-90, 8), (90, 10), (0, 85)))
