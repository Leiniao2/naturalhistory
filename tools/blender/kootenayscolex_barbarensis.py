"""
Procedural Kootenayscolex barbarensis (a Cambrian bristle worm from the Marble Canyon
Burgess Shale site, about 2-3 cm long) for map colonies (Swim).

A slender, pale, many-segmented polychaete (about 25 segments) with two-branched
parapodia carrying fans of long bristles and short finger-like cirri. Its head carries a
median antenna and a pair of long palps, and, unusually, bristles on the head itself (a
clue that the head appendages of annelids evolved from parapodia). Pinkish with a red
blood vessel line along the back. Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/kootenayscolex_barbarensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/KootenayscolexBarbarensis.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_b3_annelids_worm as aw  # noqa: E402
from mathutils import Vector  # noqa: E402

NAME = "KootenayscolexBarbarensis"
BODY = (0.88, 0.64, 0.58)
BAND = (0.74, 0.46, 0.42)
VESSEL = (0.72, 0.18, 0.16)
BELLY = (0.94, 0.80, 0.74)
PARA = (0.86, 0.58, 0.50)
CIRRUS = (0.92, 0.70, 0.62)
CHAETA = (0.96, 0.92, 0.80)
SEG = 26             # up to ~25 segments (Nanglu & Caron 2018)


def color(t, s, up):
    c = nh.lerp(BODY, BAND, 0.4 if s % 2 else 0.0)
    c = nh.lerp(c, VESSEL, nh.smoothstep(0.95, 0.995, up) * 0.8)
    return nh.lerp(BELLY, c, nh.smoothstep(-0.5, 0.2, up))


def build():
    mb = nh.MeshBuilder()
    ctrl = [(0, -0.6, 0), (0, -0.35, 0), (0, -0.05, 0), (0, 0.25, 0), (0, 0.5, 0), (0, 0.62, 0)]  # straight at rest: the map's wriggle bends it (mapUndulate)
    body = aw.worm_body(mb, ctrl, lambda t: 0.045 * (1 - 0.55 * t ** 2) * (0.8 + 0.2 * min(1, t * 10)),
                        SEG, color, flat=(1.0, 0.7))
    aw.parapodia(mb, body, PARA, CHAETA, t0=0.03, t1=0.99, length=1.1, chaetae=5, chaeta_len=3.0,
                 biramous=True, cirrus_col=CIRRUS, spread=45, chaeta_r=0.09)
    hp, (fwd, side, up), r = body.at(0.0)
    head = hp - fwd * 0.025
    mb.add(nh.uv_ellipsoid(head, (0.03, 0.035, 0.022), segments=10, rings=6), BODY)
    # median antenna
    b = head + up * 0.015
    mb.add(nh.tube([b, b - fwd * 0.04 + up * 0.03, b - fwd * 0.08 + up * 0.035], [0.005, 0.004, 0.0], sides=4), CIRRUS)
    for sg in (-1, 1):
        # a pair of long, thick, curling sensory palps (~0.4 of the body length in the
        # Dufault/ROM reconstruction), sweeping forward, out and down
        b = head - fwd * 0.02 + side * sg * 0.015 - up * 0.008
        pts, rad = [], []
        for k in range(11):
            u = k / 10
            ang = math.radians(20 + 70 * u ** 1.4)
            d = -fwd * math.cos(ang) * 0.42 * u + side * sg * (0.05 * u + 0.12 * math.sin(ang) * u ** 2)
            pts.append(b + d + up * (0.03 * math.sin(math.pi * u) - 0.05 * u ** 2))
            rad.append(0.012 * (1 - 0.7 * u))
        rad[-1] = 0.0
        mb.add(nh.tube(pts, rad, sides=6), CIRRUS)
        # head bristles
        for k in range(4):
            a = math.radians(-20 + 15 * k)
            root = head + side * sg * 0.03
            d = (side * sg * math.cos(a) - fwd * (0.6 + math.sin(a)) + up * 0.2).normalized()
            mb.add(aw.spike(root, root + d * 0.08, r=0.003, sides=3), CHAETA, smooth=False)
        # (no eyes: none are preserved, Nanglu & Caron 2018)
    return aw.centre(mb.to_object(NAME, roughness=0.45))


if __name__ == "__main__":
    aw.export(build, NAME)
