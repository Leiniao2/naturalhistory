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
BODY = (0.36, 0.18, 0.14)
BAND = (0.26, 0.14, 0.12)
BELLY = (0.56, 0.36, 0.28)
TAIL = (0.62, 0.48, 0.30)
GILL = (0.82, 0.12, 0.10)
PARA = (0.46, 0.26, 0.20)
CHAETA = (0.86, 0.76, 0.50)
PROB = (0.86, 0.70, 0.56)
SEG = 26
GILL0, GILL1 = 5, 17        # segments with gills
TAIL_T = 0.66


def radius(t):
    trunk = 0.08 * (1.0 - 0.12 * t) * (0.8 + 0.2 * nh.smoothstep(0.0, 0.08, t))
    return trunk + (0.032 - trunk) * nh.smoothstep(TAIL_T - 0.03, TAIL_T + 0.05, t)


def color(t, s, up):
    if t > TAIL_T + 0.04:
        c = TAIL
    else:
        c = nh.lerp(BODY, BAND, 0.5 if s % 2 else 0.0)
    return nh.lerp(BELLY, c, nh.smoothstep(-0.5, 0.2, up))


def build():
    mb = nh.MeshBuilder()
    ctrl = [(0, -0.6, 0), (0, -0.3, 0), (0, 0.05, 0), (0, 0.35, 0), (0, 0.62, 0)]  # straight at rest: the map's wriggle bends it (mapUndulate)
    body = aw.worm_body(mb, ctrl, radius,
                        SEG, color, sides=14, flat=(1.0, 0.92), pinch=0.08, per_seg=4)
    # rings: extra annuli are painted by the segment colours; parapodia + gills on the trunk
    aw.parapodia(mb, body, PARA, CHAETA, t0=0.06, t1=TAIL_T - 0.02, length=0.25, chaetae=3,
                 chaeta_len=0.45, biramous=False, chaeta_r=0.07)
    for s in range(body.segments):
        if not (GILL0 <= s < GILL1):
            continue
        p, (fwd, side, up), r = body.at(body.seg_t(s))
        for sg in (-1, 1):
            root = p + side * sg * r * 0.8 + up * r * 0.45
            for k in range(5):
                a = (k - 2) * 0.5
                d = (side * sg * 0.7 + up * 0.8 + fwd * a * 0.3).normalized()
                q = root + d * r * 0.7
                mb.add(nh.tube([root, q], [r * 0.12, r * 0.05], sides=4), GILL)
                for j in range(2):
                    b = root.lerp(q, 0.5 + 0.4 * j)
                    mb.add(aw.spike(b, b + (d + fwd * (0.6 if j else -0.6)).normalized() * r * 0.35,
                                    r=r * 0.06, sides=3), GILL, smooth=False)
    # head with a pale, knobbly proboscis
    hp, (fwd, side, up), r = body.at(0.0)
    mb.add(nh.uv_ellipsoid(hp - fwd * 0.03, (0.065, 0.06, 0.055), segments=12, rings=8), BODY)
    pc = hp - fwd * 0.09
    mb.add(nh.uv_ellipsoid(pc, (0.045, 0.04, 0.04), segments=10, rings=6), PROB)
    for k in range(10):
        a = k / 10 * math.tau
        o = side * math.cos(a) + up * math.sin(a)
        q = pc + o * 0.035 - fwd * 0.01
        mb.add(nh.uv_ellipsoid(q, (0.009,) * 3, 6, 4), PROB)
    return aw.centre(mb.to_object(NAME, roughness=0.4))


if __name__ == "__main__":
    aw.export(build, NAME)
