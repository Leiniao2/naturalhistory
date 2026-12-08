"""
Procedural Pomacea canaliculata (golden apple snail, channeled apple snail; South American
freshwater snail, shell up to about 6-7 cm) for the map (Swim style, fresh water).

A big, globular, thin shell with a low spire, deep channelled sutures and a huge body whorl,
olive to yellow-brown with dark brown spiral bands. The yellowish, dark-flecked body has long
thin tentacles, a horny brown lid (operculum) on the back of the foot, and a long breathing
siphon raised on the left side to take air at the surface. Built with nh_b3_gastropods_shell.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/pomacea_canaliculata.py -- [--render out.png]

Output: Assets/Resources/Models/Species/PomaceaCanaliculata.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_b3_gastropods_shell as gs  # noqa: E402

SHELL = (0.62, 0.55, 0.22)
SHELL_LIGHT = (0.80, 0.70, 0.32)
BAND = (0.30, 0.20, 0.10)
BODY = (0.70, 0.60, 0.30)
BODY_DARK = (0.35, 0.30, 0.18)
OPER = (0.30, 0.18, 0.08)


def shell_col(u, th, a, p):
    s = math.sin(a)
    c = nh.lerp(SHELL, SHELL_LIGHT, 0.5 + 0.5 * math.cos(a))
    for b in (-0.75, -0.35, 0.05, 0.45):
        c = nh.lerp(c, BAND, 0.85 * math.exp(-((s - b) / 0.06) ** 2) * (1 if math.cos(a) > -0.2 else 0))
    if s > 0.88:                       # the deep channel at the suture
        c = nh.lerp(c, (0.25, 0.20, 0.10), 0.6)
    g = 0.5 + 0.5 * math.sin(th * 26)
    return tuple(x * (0.92 + 0.08 * g) for x in c)


def build():
    mb = nh.MeshBuilder()
    bm, info = gs.coil(turns=4.0, W=4.0, T=1.3, S=1.08, sides=30, steps=40, r_end=0.3,
                       color=shell_col, aperture_col=(0.42, 0.30, 0.18))
    gs.orient(bm, info, at=(0.0, 0.05, 0.12), axis=(-1.0, 0.35, 0.7))
    mb.add(bm)
    body = gs.mottle(BODY, BODY_DARK, 28, 0.9)
    gs.snail_body(mb, length=1.05, width=0.40, y0=0.42, col=body, tentacles=2, tent_len=0.42,
                  head_r=0.1, tent_col=BODY)
    mb.add(nh.ellipsoid((0.0, 0.0, 0.10), (0.17, 0.26, 0.09), subdivisions=2), body)   # soft body in the aperture
    # operculum riding on the back of the foot
    mb.add(nh.ellipsoid((0.02, 0.40, 0.14), (0.13, 0.03, 0.10), subdivisions=2), OPER)
    # breathing siphon on the left, raised up
    pts = [Vector((-0.08, -0.42, 0.10)), Vector((-0.16, -0.46, 0.28)), Vector((-0.20, -0.48, 0.48))]
    mb.add(nh.tube([tuple(p) for p in pts], [0.04, 0.03, 0.028], sides=10, cap_end=False), body)
    obj = mb.to_object("PomaceaCanaliculata", roughness=0.45)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, "PomaceaCanaliculata", ground=(0.40, 0.42, 0.30), background=(0.10, 0.22, 0.20),
           views=((35, 30), (-90, 8), (90, 10), (0, 85)))
