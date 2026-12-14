"""
Procedural Hermodice carunculata (the bearded fireworm, a living amphinomid bristle worm
of Atlantic and Mediterranean reefs and rocky shores, usually 15-30 cm long) for map
colonies (Swim).

A long, flattened, many-segmented worm, greenish-brown to orange with a pale midline;
along each side sit dense tufts of white, glassy, venomous bristles that break off in the
skin of anything that touches them, and on top of each segment a bushy, branched,
bright red gill. On the head a fleshy, wrinkled lobe (the caruncle) and a few short
antennae. Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/hermodice_carunculata.py -- [--render out.png]

Output: Assets/Resources/Models/Species/HermodiceCarunculata.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_b3_annelids_worm as aw  # noqa: E402
from mathutils import Vector  # noqa: E402

NAME = "HermodiceCarunculata"
BODY = (0.46, 0.46, 0.28)
BODY_B = (0.70, 0.44, 0.26)
MID = (0.84, 0.76, 0.62)
BELLY = (0.80, 0.60, 0.48)
PARA = (0.66, 0.44, 0.30)
BRISTLE = (0.98, 0.98, 0.95)
GILL = (0.90, 0.20, 0.14)
CARUNCLE = (0.88, 0.40, 0.30)
SEG = 42


def color(t, s, up):
    c = nh.lerp(BODY, BODY_B, 0.5 + 0.5 * math.sin(t * 7)) if s % 2 else nh.lerp(BODY, BODY_B, 0.3)
    c = nh.lerp(c, MID, nh.smoothstep(0.93, 0.99, up))
    return nh.lerp(BELLY, c, nh.smoothstep(-0.5, 0.2, up))


def build():
    mb = nh.MeshBuilder()
    ctrl = [(0, -0.62, 0), (0, -0.35, 0), (0, -0.05, 0), (0, 0.25, 0), (0, 0.5, 0), (0, 0.64, 0)]  # straight at rest: the map's wriggle bends it (mapUndulate)
    body = aw.worm_body(mb, ctrl, lambda t: 0.05 * (1 - 0.5 * t ** 2) * (0.75 + 0.25 * min(1, t * 10)),
                        SEG, color, flat=(1.0, 0.55), pinch=0.12)
    aw.parapodia(mb, body, PARA, BRISTLE, t0=0.03, t1=0.99, length=0.7, chaetae=7, chaeta_len=1.6,
                 biramous=True, spread=90, chaeta_r=0.07)
    aw.gills(mb, body, GILL, 0.03, 0.97, length=0.75, filaments=4, r_frac=0.13)
    hp, (fwd, side, up), r = body.at(0.0)
    mb.add(nh.uv_ellipsoid(hp - fwd * 0.02, (0.04, 0.04, 0.026), 10, 6), BODY)
    # caruncle: a wrinkled lobe on top of the head running back over the first segments
    for k in range(4):
        q = hp + fwd * (0.01 + 0.02 * k) + up * 0.028
        mb.add(nh.uv_ellipsoid(q, (0.014, 0.014, 0.012), 8, 5), CARUNCLE)
    for x in (-1, 0, 1):
        b = hp - fwd * 0.04 + side * x * 0.018 + up * 0.012
        mb.add(nh.tube([b, b - fwd * 0.04 + up * 0.01 + side * x * 0.015], [0.005, 0.0], sides=4), MID)
    for sg in (-1, 1):
        mb.add(nh.uv_ellipsoid(hp - fwd * 0.035 + side * sg * 0.018 + up * 0.016, (0.005,) * 3, 6, 4),
               (0.05, 0.03, 0.03))
    return aw.centre(mb.to_object(NAME, roughness=0.4))


if __name__ == "__main__":
    aw.export(build, NAME)
