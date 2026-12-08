"""
Procedural Helix pomatia (Roman snail, Burgundy snail; Europe's largest land snail, shell about
4-5 cm across) for the map (Ground style).

A globular, thick, creamy-brown shell of about 4.5 whorls with faint darker spiral bands and
coarse growth lines, a wide round aperture, and a large pale grey-beige, warty foot with two
long eye stalks (dark eye tips) and two short lower tentacles. Built with nh_b3_gastropods_shell.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/helix_pomatia.py -- [--render out.png]

Output: Assets/Resources/Models/Species/HelixPomatia.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_b3_gastropods_shell as gs  # noqa: E402

SHELL = (0.80, 0.66, 0.46)
BAND = (0.55, 0.40, 0.25)
FOOT = (0.66, 0.60, 0.52)
FOOT_DARK = (0.48, 0.43, 0.37)


def shell_col(u, th, a, p):
    c = SHELL
    # four faint spiral bands
    for b in (0.2, 0.9, 1.6, -0.6):
        c = nh.lerp(c, BAND, 0.5 * math.exp(-((math.sin(a) - math.sin(b)) / 0.12) ** 2) * (1 if math.cos(a) > -0.3 else 0))
    g = 0.5 + 0.5 * math.sin(th * 18)
    c = tuple(x * (0.9 + 0.1 * g) for x in c)
    return nh.lerp(c, (0.92, 0.86, 0.74), 0.3 * (1 - u))


def build():
    mb = nh.MeshBuilder()
    bm, info = gs.coil(turns=4.5, W=3.0, T=1.5, S=0.85, sides=28, steps=40, r_end=0.3,
                       color=shell_col, orn=lambda u, th, a: 0.015 * math.sin(th * 18),
                       aperture_col=(0.30, 0.24, 0.20), columella=False)
    gs.orient(bm, info, at=(0.0, 0.05, 0.12), axis=(-1.0, 0.35, 0.6))
    mb.add(bm)
    gs.snail_body(mb, length=1.15, width=0.38, y0=0.45, col=gs.mottle(FOOT, FOOT_DARK, 30, 0.8),
                  tentacles=4, tent_len=0.32, head_r=0.1, tent_col=FOOT_DARK)
    obj = mb.to_object("HelixPomatia", roughness=0.5)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, "HelixPomatia", ground=(0.42, 0.50, 0.30), views=((35, 30), (-90, 8), (90, 10), (0, 85)))
