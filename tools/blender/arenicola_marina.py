"""
Procedural Arenicola marina (the lugworm, a living bristle worm of sandy and muddy shores
around the North Atlantic, about 20 cm long) for map colonies (Swim).

A fat, soft worm in three parts: a thick, ringed front section with small bristle tufts
and a rounded head with a pale, knobbly proboscis; a middle section with thirteen pairs of
bright red, bushy gills; and a thin, bare, yellowish-brown tail. Dark reddish- to
greenish-brown. It lives in a U-shaped burrow, swallowing sand and leaving coiled casts
on the beach. Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/arenicola_marina.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ArenicolaMarina.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_b3_annelids_worm as aw  # noqa: E402
from mathutils import Vector  # noqa: E402

NAME = "ArenicolaMarina"
BODY = (0.50, 0.24, 0.20)     # reddish-brown trunk (photos: Commons "Arenicola marina.JPG", 2010)
BAND = (0.40, 0.19, 0.16)
BELLY = (0.66, 0.42, 0.34)
TAIL = (0.72, 0.46, 0.32)     # paler orange-pink tail
GILL = (0.55, 0.05, 0.07)     # dark blood-red gill tufts
PARA = (0.46, 0.26, 0.20)
CHAETA = (0.86, 0.76, 0.50)
PROB = (0.86, 0.70, 0.56)
SEG = 26
GILL0, GILL1 = 5, 17        # segments with gills
TAIL_T = 0.64


def radius(t):
    trunk = 0.062 * (1.0 - 0.12 * t) * (0.8 + 0.2 * nh.smoothstep(0.0, 0.08, t))
    return trunk + (0.034 - trunk) * nh.smoothstep(TAIL_T - 0.08, TAIL_T + 0.08, t)


def color(t, s, up):
    c = nh.lerp(BODY, BAND, 0.7 if (t * SEG * 4) % 1.0 < 0.2 else 0.0)   # annuli
    c = nh.lerp(c, TAIL, nh.smoothstep(TAIL_T - 0.06, TAIL_T + 0.1, t))
    return nh.lerp(BELLY, c, nh.smoothstep(-0.5, 0.2, up))


def build():
    mb = nh.MeshBuilder()
    ctrl = [(0, -0.6, 0), (0, -0.3, 0), (0, 0.05, 0), (0, 0.35, 0), (0, 0.62, 0)]  # straight at rest: the map's wriggle bends it (mapUndulate)
    body = aw.worm_body(mb, ctrl, radius,
                        SEG, color, sides=14, flat=(1.0, 0.92), pinch=0.03, per_seg=4)
    # rings: extra annuli are painted by the segment colours; parapodia + gills on the trunk
    aw.parapodia(mb, body, PARA, CHAETA, t0=0.06, t1=TAIL_T - 0.02, length=0.25, chaetae=3,
                 chaeta_len=0.45, biramous=False, chaeta_r=0.07)
    for s in range(body.segments):
        if not (GILL0 <= s < GILL1):
            continue
        p, (fwd, side, up), r = body.at(body.seg_t(s))
        for sg in (-1, 1):
            root = p + side * sg * r * 0.85 + up * r * 0.3
            for k in range(5):
                a = (k - 2) * 0.5
                d = (side * sg * 0.95 + up * 0.45 + fwd * a * 0.4).normalized()
                q = root + d * r * 0.55
                mb.add(nh.tube([root, q], [r * 0.12, r * 0.05], sides=4), GILL)
                for j in range(2):
                    b = root.lerp(q, 0.5 + 0.4 * j)
                    mb.add(aw.spike(b, b + (d + fwd * (0.6 if j else -0.6)).normalized() * r * 0.35,
                                    r=r * 0.06, sides=3), GILL, smooth=False)
    # head with a pale, knobbly proboscis
    hp, (fwd, side, up), r = body.at(0.0)
    mb.add(nh.uv_ellipsoid(hp - fwd * 0.03, (0.052, 0.05, 0.046), segments=12, rings=8), BODY)
    pc = hp - fwd * 0.07     # proboscis mostly retracted: a small pale knobbly tip
    mb.add(nh.uv_ellipsoid(pc, (0.03, 0.025, 0.028), segments=10, rings=6), PROB)
    return aw.centre(mb.to_object(NAME, roughness=0.4))


if __name__ == "__main__":
    aw.export(build, NAME)
