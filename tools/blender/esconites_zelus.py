"""
Procedural Esconites zelus (a Carboniferous jaw worm from the Mazon Creek beds of Illinois,
a few centimetres long, one of the few fossil eunicidan worms preserved with its body and
its whole jaw apparatus) for map colonies (Swim).

A slim, rounded worm of about thirty segments with small parapodia and bristle tufts, a
rounded head with three short antennae and a set of dark, hooked, toothed jaws pushed out
of the mouth. Tan-pink with darker segment bands. Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/esconites_zelus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/EsconitesZelus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_b3_annelids_worm as aw  # noqa: E402

NAME = "EsconitesZelus"
BODY = (0.74, 0.52, 0.40)
BAND = (0.56, 0.36, 0.28)
BELLY = (0.88, 0.72, 0.60)
PARA = (0.78, 0.56, 0.44)
CHAETA = (0.92, 0.84, 0.64)
JAW = (0.14, 0.09, 0.06)
SEG = 32


def color(t, s, up):
    c = nh.lerp(BODY, BAND, 0.55 if s % 3 == 0 else 0.0)
    return nh.lerp(BELLY, c, nh.smoothstep(-0.5, 0.2, up))


def build():
    mb = nh.MeshBuilder()
    ctrl = [(0, -0.55, 0.02), (-0.08, -0.3, 0), (0.06, 0.0, 0), (-0.05, 0.3, 0), (0.02, 0.56, 0)]
    body = aw.worm_body(mb, ctrl, lambda t: 0.045 * (1 - 0.6 * t ** 2), SEG, color, flat=(1.0, 0.85))
    aw.parapodia(mb, body, PARA, CHAETA, t0=0.04, t1=0.99, length=0.6, chaetae=4, chaeta_len=1.3,
                 biramous=False, spread=50, chaeta_r=0.1)
    aw.eunicid_head(mb, body, BODY, JAW, ant_col=BELLY, antennae=3, ant_len=1.3, jaw_len=1.6,
                    jaw_open=0.35, jaw_r=0.3)
    return aw.centre(mb.to_object(NAME, roughness=0.45))


if __name__ == "__main__":
    aw.export(build, NAME)
