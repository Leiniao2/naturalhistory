"""
Procedural Websteroprion armstrongi (a giant Devonian jaw worm, a eunicid-like bristle worm
known from its jaws, which were up to a centimetre long; the whole animal was probably
over a metre long) for map colonies (Swim).

A long, thick, many-segmented worm like today's bobbit worms: a rounded head with a few
short antennae and a pair of big, curved, toothed black jaws thrust out of the mouth, a
body of many segments with short parapodia, bristle tufts and red gill tufts on the front
half, tapering to a slender tail. Iridescent dark bronze-brown above, paler below.
Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/websteroprion_armstrongi.py -- [--render out.png]

Output: Assets/Resources/Models/Species/WebsteroprionArmstrongi.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_b3_annelids_worm as aw  # noqa: E402

NAME = "WebsteroprionArmstrongi"
BODY = (0.36, 0.26, 0.18)
SHEEN = (0.46, 0.40, 0.28)
BELLY = (0.70, 0.56, 0.42)
PARA = (0.50, 0.36, 0.26)
CHAETA = (0.80, 0.72, 0.50)
GILL = (0.72, 0.16, 0.12)
JAW = (0.08, 0.06, 0.05)
SEG = 60


def color(t, s, up):
    c = nh.lerp(BODY, SHEEN, 0.5 if s % 2 else 0.0)
    return nh.lerp(BELLY, c, nh.smoothstep(-0.5, 0.2, up))


def build():
    mb = nh.MeshBuilder()
    ctrl = [(0, -0.75, 0.04), (0.08, -0.5, 0), (-0.1, -0.2, 0), (0.1, 0.12, 0), (-0.08, 0.42, 0), (0.04, 0.7, 0)]
    body = aw.worm_body(mb, ctrl, lambda t: 0.042 * (1 - 0.55 * t ** 1.6), SEG, color, flat=(1.0, 0.8),
                        pinch=0.1)
    aw.parapodia(mb, body, PARA, CHAETA, t0=0.03, t1=0.99, length=0.55, chaetae=3, chaeta_len=0.9,
                 biramous=False, spread=40, chaeta_r=0.1)
    aw.gills(mb, body, GILL, 0.05, 0.55, length=0.9, filaments=2)
    aw.eunicid_head(mb, body, BODY, JAW, ant_col=SHEEN, antennae=3, ant_len=1.2, jaw_len=2.4, jaw_open=0.6, jaw_r=0.42)
    return aw.centre(mb.to_object(NAME, roughness=0.3))


if __name__ == "__main__":
    aw.export(build, NAME)
