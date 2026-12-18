"""
Procedural Megascolides australis (the giant Gippsland earthworm of south-eastern Victoria,
Australia, usually about 1 m long and up to about 3 m) for map colonies (Ground).

A very long, thick earthworm, the whole worm stretched out straight on the ground (the map
bends it into its crawling wave: mapGait Slither): a dark purple head end, a pale
pinkish-grey body finely ringed into hundreds of segments, a raised, paler saddle
(clitellum) about a fifth of the way back, and a blunt, slightly flattened tail. Only the
worm is modelled. Ground style: pivot on the ground (z = 0), faces -Y.

Usage:
  blender --background --python tools/blender/megascolides_australis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/MegascolidesAustralis.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_b3_annelids_worm as aw  # noqa: E402
from mathutils import Vector  # noqa: E402

NAME = "MegascolidesAustralis"
HEAD = (0.30, 0.14, 0.24)
BODY = (0.72, 0.62, 0.56)
BODY_B = (0.60, 0.50, 0.46)
CLIT = (0.86, 0.66, 0.56)
BELLY = (0.84, 0.74, 0.70)
SEG = 110
R = 0.032


def color(t, s, up):
    c = nh.lerp(BODY, BODY_B, 0.6 if s % 2 else 0.0)
    c = nh.lerp(HEAD, c, nh.smoothstep(0.02, 0.28, t))   # dark purplish front quarter (Bartholomew plate)
    if 0.18 < t < 0.27:
        c = CLIT
    return nh.lerp(BELLY, c, nh.smoothstep(-0.6, 0.1, up) * 0.7 + 0.3)


def build():
    mb = nh.MeshBuilder()
    g = R * 0.9
    ctrl = [Vector((0.0, -0.9 + 1.8 * k / 10, g)) for k in range(11)]
    radius = lambda t: (R * (0.55 + 0.45 * nh.smoothstep(0.0, 0.08, t)) * (1.08 if 0.18 < t < 0.27 else 1.0)
                        * (1.0 - 0.3 * nh.smoothstep(0.7, 1.0, t)) * (0.4 + 0.6 * (1.0 - nh.smoothstep(0.985, 1.0, t))))
    body = aw.worm_body(mb, ctrl, radius, SEG, color, sides=10, flat=(1.0, 0.9), pinch=0.1, per_seg=2)
    hp, (fwd, side, up), r = body.at(0.0)
    mb.add(nh.uv_ellipsoid(hp - fwd * r * 0.3, (r * 0.62, r * 0.9, r * 0.56), segments=10, rings=6), HEAD)
    obj = mb.to_object(NAME, roughness=0.3)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, NAME, ground=(0.30, 0.42, 0.22), views=((35, 30), (-90, 10), (10, 70)))
