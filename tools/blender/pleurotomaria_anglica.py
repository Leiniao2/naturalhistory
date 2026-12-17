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
BAND = (0.70, 0.58, 0.44)
FOOT = (0.72, 0.58, 0.46)
FOOT_DARK = (0.50, 0.38, 0.30)
SB = 0.45          # angle of the slit band round the whorl (0 = outer, + = toward the apex)
FACE = 0.63        # normal of the spire face (rad above horizontal): a line through the apex, so
                   # every whorl is cut by the same cone (apical angle ~72 deg) and the sutures stay flush
BASE = -1.35       # normal of the flat base (pointing down and slightly out)


def ang(a):
    return math.atan2(math.sin(a), math.cos(a))


def clip(d, phi, dist):
    c = math.cos(d - phi)
    return dist / c if c > 1e-3 else 9.0


def orn(u, th, a):
    d = ang(a)
    # trochiform whorl section: the round tube cut by the straight spire face and the flat base,
    # so the whorls join into one smooth cone with shallow sutures and an angular periphery
    m = min(1.0, clip(d, FACE, 0.85), clip(d, BASE, 0.70))
    k = m - 1.0
    k += 0.025 * math.exp(-((d - FACE - 0.1) / 0.35) ** 2)                 # slightly convex whorl face
    k -= 0.05 * nh.smoothstep(FACE - 0.2, FACE - 0.45, d)                  # lower edge tucks under the next whorl
    k += 0.022 * max(0.0, math.cos(d * 9)) ** 4                            # spiral cords
    if d > SB + 0.12 or (-0.2 < d < SB - 0.15):                            # two beaded rows
        k += 0.035 * max(0.0, math.cos(th * 7)) ** 6 * max(0.0, math.cos(d * 9)) ** 2
    k -= 0.03 * math.exp(-((d - SB) / 0.08) ** 2)                          # sunk slit band
    if u > 0.955:                                                          # the open slit in the lip
        k -= 0.35 * nh.smoothstep(0.955, 0.985, u) * math.exp(-((d - SB) / 0.07) ** 4)
    return k


def shell_col(u, th, a, p):
    d = ang(a)
    c = SHELL
    fl = 0.5 + 0.5 * math.sin(th * 2.6 + d * 0.8)
    if d > -0.9:
        c = nh.lerp(c, FLAME, 0.85 * nh.smoothstep(0.55, 0.8, fl))
    c = nh.lerp(c, BAND, 0.9 * math.exp(-((d - SB) / 0.07) ** 4))
    if u > 0.95 and abs(d - SB) < 0.08:                                   # the slit itself
        c = (0.15, 0.10, 0.08)
    return c


def build():
    mb = nh.MeshBuilder()
    bm, info = gs.coil(turns=6.0, W=1.7, T=2.6, S=0.85, sides=36, steps=36, r_end=0.30, flat=1.0,
                       color=shell_col, orn=orn, aperture_col=(0.55, 0.50, 0.44))
    gs.orient(bm, info, at=(0.0, -0.02, 0.12), down=(1.0, -0.3, -0.65), axis=(-0.35, 0.3, 1.0))
    mb.add(bm)
    gs.snail_body(mb, length=1.0, width=0.40, y0=0.40, col=gs.mottle(FOOT, FOOT_DARK, 25, 0.6),
                  tentacles=2, tent_len=0.2, head_r=0.09)
    obj = mb.to_object("PleurotomariaAnglica", roughness=0.5)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, "PleurotomariaAnglica", ground=(0.55, 0.52, 0.44), background=(0.05, 0.15, 0.18),
           views=((35, 30), (-90, 8), (90, 10), (0, 85)))
