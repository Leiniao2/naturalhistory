"""
Procedural Nerinea syriaca (Early Cretaceous, Albian, of Syria, Lebanon and the Middle East;
a nerineid sea snail, shell often 10-20 cm long) for the map (Swim style).

A very tall, slender, needle-like turreted shell of a great many low whorls, their sides flat
to slightly hollow, with a raised rounded band along each suture, so the spire looks like a
stack of shallow, ridged rings. Inside, the whorls carried spiral folds (not visible). Nerineids
lived in dense crowds on warm, shallow carbonate sea floors, half dragging, half ploughing
through the sediment. Shown crawling with the long spire trailing behind. Cream shell with
faint brown spiral bands (colour conjectural). Built with nh_b3_gastropods_shell.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/nerinea_syriaca.py -- [--render out.png]

Output: Assets/Resources/Models/Species/NerineaSyriaca.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_b3_gastropods_shell as gs  # noqa: E402

SHELL = (0.88, 0.82, 0.68)
BAND = (0.64, 0.52, 0.38)
RIDGE = (0.95, 0.92, 0.84)
FOOT = (0.62, 0.54, 0.46)
FOOT_DARK = (0.42, 0.36, 0.30)


def ang(a):
    return math.atan2(math.sin(a), math.cos(a))


def orn(u, th, a):
    d = ang(a)
    k = -0.10 * math.exp(-(d / 0.5) ** 2)                  # hollow whorl side
    k += 0.12 * math.exp(-((abs(d) - 1.25) / 0.25) ** 2)   # sutural ridges above and below
    return k


def shell_col(u, th, a, p):
    d = ang(a)
    c = nh.lerp(SHELL, BAND, 0.5 * math.exp(-((d + 0.3) / 0.15) ** 2))
    c = nh.lerp(c, RIDGE, math.exp(-((abs(d) - 1.25) / 0.2) ** 2))
    c = nh.lerp(c, BAND, 0.6 * nh.smoothstep(2.2, 2.9, abs(d)))
    return c


def build():
    mb = nh.MeshBuilder()
    bm, info = gs.coil(turns=22.0, W=1.12, T=8.0, S=0.50, sides=24, steps=26, r_end=0.15,
                       color=shell_col, orn=orn, aperture_col=(0.34, 0.26, 0.20))
    gs.orient(bm, info, at=(0.0, -0.30, 0.12), down=(0.3, 0.2, -1.0), axis=(0.0, 1.0, 0.2))
    mb.add(bm)
    gs.snail_body(mb, length=0.70, width=0.26, y0=-0.05, col=gs.mottle(FOOT, FOOT_DARK, 25, 0.6),
                  tentacles=2, tent_len=0.14, head_r=0.07)
    obj = mb.to_object("NerineaSyriaca", roughness=0.55)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, "NerineaSyriaca", ground=(0.80, 0.76, 0.62), background=(0.05, 0.18, 0.22),
           views=((35, 30), (-90, 8), (90, 10), (0, 85)))
