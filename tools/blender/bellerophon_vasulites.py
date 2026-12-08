"""
Procedural Bellerophon vasulites (Middle Devonian of the Eifel, Germany; type species of the
bellerophontids, shell a few cm across) for the map (Swim style).

A globular shell coiled flat in one plane (planispiral) and symmetrical left to right, the
last whorl wrapping round and hiding the earlier ones, so it looks like a rolled-up ball
with a broad, flared mouth. A raised band (the selenizone, traced by a slit in the lip) runs
along the middle of the back. Shown riding on a broad foot, the coiled shell rolled up over
it like a little helmet. Buff-brown shell with darker growth lines (colour conjectural).
Built with nh_b3_gastropods_shell. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/bellerophon_vasulites.py -- [--render out.png]

Output: Assets/Resources/Models/Species/BellerophonVasulites.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_b3_gastropods_shell as gs  # noqa: E402

SHELL = (0.78, 0.66, 0.48)
LINE = (0.50, 0.38, 0.26)
BAND = (0.58, 0.40, 0.24)
FOOT = (0.66, 0.56, 0.48)
FOOT_DARK = (0.46, 0.38, 0.32)


def dorsal(a):
    d = min(a, math.tau - a)
    return math.exp(-(d / 0.14) ** 2)


def shell_col(u, th, a, p):
    c = nh.lerp(SHELL, LINE, 0.45 * nh.smoothstep(0.6, 1.0, 0.5 + 0.5 * math.cos(th * 9)))
    return nh.lerp(c, BAND, 0.8 * dorsal(a))


def orn(u, th, a):
    return 0.06 * dorsal(a) + 0.35 * nh.smoothstep(0.93, 1.0, u)


def build():
    mb = nh.MeshBuilder()
    bm, info = gs.coil(turns=3.0, W=5.0, T=0.0, S=0.95, sides=32, steps=60, r_end=0.3, flat=1.15,
                       color=shell_col, orn=orn, aperture_col=(0.35, 0.26, 0.20))
    gs.orient(bm, info, at=(0.0, -0.10, 0.16), down=(0.0, -0.45, -1.0), axis=(1.0, 0.0, 0.0))
    mb.add(bm)
    gs.snail_body(mb, length=0.95, width=0.42, y0=0.35, col=gs.mottle(FOOT, FOOT_DARK, 25, 0.6),
                  tentacles=2, tent_len=0.17, head_r=0.09)
    obj = mb.to_object("BellerophonVasulites", roughness=0.55)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, "BellerophonVasulites", ground=(0.50, 0.47, 0.40), background=(0.05, 0.15, 0.18),
           views=((35, 30), (-90, 8), (160, 30), (0, 85)))
