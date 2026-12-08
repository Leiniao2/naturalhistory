"""
Procedural Aldanella attleborensis (earliest Cambrian, Terreneuvian; one of the oldest snail-
like molluscs, found in Massachusetts, Newfoundland, Siberia and China; shell only a few mm
across) for the map (Swim style).

A minute, thin, low-spired shell of two to three quickly widening whorls coiled slightly to
the right, its surface crossed by fine, regular growth ribs; often counted among the first
true gastropods. The soft parts are unknown: shown as a simple small foot and head with two
short tentacles, grazing the microbial film. Pale buff shell (colour conjectural).
Built with nh_b3_gastropods_shell. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/aldanella_attleborensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/AldanellaAttleborensis.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_b3_gastropods_shell as gs  # noqa: E402

SHELL = (0.82, 0.74, 0.58)
RIB = (0.50, 0.42, 0.32)
FOOT = (0.70, 0.60, 0.52)
FOOT_DARK = (0.50, 0.42, 0.36)


def shell_col(u, th, a, p):
    rib = 0.5 + 0.5 * math.cos(th * 4)
    return nh.lerp(SHELL, RIB, 0.9 * nh.smoothstep(0.55, 1.0, rib))


def build():
    mb = nh.MeshBuilder()
    bm, info = gs.coil(turns=2.6, W=6.0, T=0.45, S=0.62, sides=24, steps=90, r_end=0.3,
                       color=shell_col, orn=lambda u, th, a: 0.06 * max(0.0, math.cos(th * 4)) ** 4,
                       aperture_col=(0.40, 0.32, 0.26), columella=False)
    gs.orient(bm, info, at=(0.05, -0.02, 0.10), down=(0.8, -0.4, -0.7), axis=(-0.4, 0.3, 1.0))
    mb.add(bm)
    gs.snail_body(mb, length=0.8, width=0.30, y0=0.30, col=gs.mottle(FOOT, FOOT_DARK, 25, 0.6),
                  tentacles=2, tent_len=0.16, head_r=0.08)
    obj = mb.to_object("AldanellaAttleborensis", roughness=0.55)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, "AldanellaAttleborensis", ground=(0.36, 0.34, 0.30), background=(0.05, 0.15, 0.18),
           views=((35, 30), (-90, 8), (90, 10), (0, 85)))
