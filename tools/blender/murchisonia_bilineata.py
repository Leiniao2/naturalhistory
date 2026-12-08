"""
Procedural Murchisonia bilineata (Devonian of Germany, type species of Murchisonia; shell a
few cm tall) for the map (Swim style).

A tall, slender, turreted shell of many whorls, each with a sharp keel round its middle
carrying the slit band (selenizone), a narrow band bordered by two raised spiral threads (the
'two lines' of its name), above and below which the whorl slopes away to deep sutures.
Shown crawling with the spire trailing behind and up. Buff shell, the band picked out darker
(colours conjectural). Built with nh_b3_gastropods_shell. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/murchisonia_bilineata.py -- [--render out.png]

Output: Assets/Resources/Models/Species/MurchisoniaBilineata.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_b3_gastropods_shell as gs  # noqa: E402

SHELL = (0.80, 0.70, 0.54)
BAND = (0.50, 0.38, 0.26)
SUTURE = (0.40, 0.32, 0.24)
FOOT = (0.66, 0.56, 0.48)
FOOT_DARK = (0.46, 0.38, 0.32)


def keel(a):
    d = math.atan2(math.sin(a), math.cos(a))           # -pi..pi, 0 = outer side
    return d


def orn(u, th, a):
    d = keel(a)
    k = 0.30 * max(0.0, 1.0 - abs(d) / 1.1)            # angular keel
    k += 0.05 * (math.exp(-((d - 0.10) / 0.05) ** 2) + math.exp(-((d + 0.10) / 0.05) ** 2))
    return k


def shell_col(u, th, a, p):
    d = keel(a)
    c = SHELL
    if abs(d) < 0.10:
        c = BAND
    c = nh.lerp(c, SUTURE, nh.smoothstep(2.2, 2.9, abs(d)))
    g = 0.5 + 0.5 * math.sin(th * 12)
    return tuple(x * (0.92 + 0.08 * g) for x in c)


def build():
    mb = nh.MeshBuilder()
    bm, info = gs.coil(turns=11.0, W=1.3, T=3.3, S=0.52, sides=28, steps=36, r_end=0.26,
                       color=shell_col, orn=orn, aperture_col=(0.36, 0.28, 0.22))
    gs.orient(bm, info, at=(0.0, -0.15, 0.14), down=(0.3, 0.3, -1.0), axis=(0.0, 1.0, 0.3))
    mb.add(bm)
    gs.snail_body(mb, length=0.90, width=0.30, y0=0.30, col=gs.mottle(FOOT, FOOT_DARK, 25, 0.6),
                  tentacles=2, tent_len=0.16, head_r=0.08)
    obj = mb.to_object("MurchisoniaBilineata", roughness=0.55)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, "MurchisoniaBilineata", ground=(0.50, 0.47, 0.40), background=(0.05, 0.15, 0.18),
           views=((35, 30), (-90, 8), (90, 10), (0, 85)))
