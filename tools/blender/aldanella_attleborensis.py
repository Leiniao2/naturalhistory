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
    rib = 0.5 + 0.5 * math.cos(th * 16)
    return nh.lerp(SHELL, RIB, 0.2 * nh.smoothstep(0.6, 1.0, rib) * u)


def build():
    mb = nh.MeshBuilder()
    # low, almost planispiral dextral shell, ~2.5 whorls expanding ~2.5x per turn, height ~0.35x
    # diameter, faint collabral ribs (Li et al. 2023, Biology 12:261, fig. 2 D1/D3)
    bm, info = gs.coil(turns=2.5, W=2.5, T=0.16, S=0.5, flat=0.8, sides=28, steps=72, r_end=0.36,
                       color=shell_col, orn=lambda u, th, a: 0.012 * u * max(0.0, math.cos(th * 16)) ** 6,
                       aperture_col=(0.40, 0.32, 0.26), columella=False)
    gs.orient(bm, info, at=(-0.16, 0.06, 0.13), down=(0.35, -1.0, -0.15), axis=(-0.08, 0.15, 1.0))
    mb.add(bm)
    gs.snail_body(mb, length=0.8, width=0.30, y0=0.30, col=gs.mottle(FOOT, FOOT_DARK, 25, 0.6),
                  tentacles=2, tent_len=0.16, head_r=0.08)
    obj = mb.to_object("AldanellaAttleborensis", roughness=0.55)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, "AldanellaAttleborensis", ground=(0.36, 0.34, 0.30), background=(0.05, 0.15, 0.18),
           views=((35, 30), (-90, 8), (90, 10), (0, 85)))
