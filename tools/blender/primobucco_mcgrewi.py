"""
Procedural Primobucco mcgrewi (early Eocene, ~52 Ma, Green River lakes of Wyoming) for map
colonies. Own script: fused body/head/tail and aerofoil wings from nh_flight.make_wing
(the nh_neo_soar flat panels read as slabs).

An early roller (Coraciiformes), a small bird about 15-20 cm long with a stout, slightly
hooked bill, a large head, broad rounded wings and a fairly long square tail, shown in
flight. Pollen in the stomach of one fossil shows it hunted among flowering trees.
Colours (unknown) after living rollers: turquoise-blue wings,
a green-tinged head, buff-lilac breast.
Faces -Y, pivot at the body centre (flier).

Usage:
  blender --background --python tools/blender/primobucco_mcgrewi.py -- [--render out.png]

Output: Assets/Resources/Models/Species/PrimobuccoMcgrewi.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_flight  # noqa: E402
import nh_model as nh  # noqa: E402
from mathutils import Vector  # noqa: E402

NAME = "PrimobuccoMcgrewi"
HEAD = (0.22, 0.58, 0.50)        # green-turquoise head (inferred, after Coracias)
BACK = (0.55, 0.40, 0.30)        # cinnamon-brown mantle
BREAST = (0.62, 0.62, 0.72)      # pale lilac-blue underparts
COVERT = (0.10, 0.52, 0.66)      # turquoise wing coverts
FLIGHT = (0.06, 0.14, 0.32)      # dark blue flight feathers
UNDERWING = (0.18, 0.40, 0.62)
TAIL = (0.10, 0.30, 0.42)
BILL = (0.10, 0.09, 0.08)
EYE = (0.03, 0.02, 0.02)

BODY = (0.055, 0.10, 0.05)       # half extents: width, length, height
HEAD_C = Vector((0.0, -0.14, 0.02))
HEAD_R = 0.045
HALF_SPAN = 0.45                 # wingRoot = 0.055 / 0.45 = 0.12 (species.json)


def body_color(co, n):
    under = nh.smoothstep(0.15, -0.4, n.z)
    col = nh.lerp(BACK, BREAST, under)
    # head and throat
    col = nh.lerp(col, HEAD, nh.smoothstep(-0.07, -0.11, co.y) * (1 - under * 0.4))
    # rump and tail turquoise
    return nh.lerp(col, TAIL, nh.smoothstep(0.08, 0.12, co.y))


def wing_color(t, c, top):
    if not top:
        return nh.lerp(UNDERWING, FLIGHT, nh.smoothstep(0.55, 0.9, max(t, c)) * 0.7)
    coverts = (1 - nh.smoothstep(0.35, 0.55, c)) * (1 - nh.smoothstep(0.45, 0.65, t))
    return nh.lerp(FLIGHT, COVERT, coverts)


def build():
    b = nh.MeshBuilder()
    bw, bl, bh = BODY
    b.add(nh.ellipsoid((0, 0, 0), BODY, subdivisions=4), body_color)
    # short thick neck into a big head (rollers are large-headed)
    b.add(nh.tube([(0, -bl * 0.7, 0.005), tuple(HEAD_C + Vector((0, 0.02, -0.005)))], [bh * 0.85, HEAD_R * 0.9],
                  sides=12), body_color)
    b.add(nh.ellipsoid(tuple(HEAD_C), (HEAD_R * 0.92, HEAD_R * 1.1, HEAD_R * 0.95), subdivisions=4), body_color)
    # stout, slightly hooked bill about 0.8 head length
    root = HEAD_C + Vector((0, -HEAD_R * 0.85, -0.006))
    pts, rr = [], []
    for i in range(6):
        f = i / 5
        pts.append(tuple(root + Vector((0, -0.065 * f, -0.012 * nh.smoothstep(0.65, 1.0, f) - 0.004 * f))))
        rr.append(max(0.017 * (1 - 0.75 * f), 0.003))
    b.add(nh.tube(pts, rr, sides=10, scale_xy=(0.8, 1.0)), BILL)
    # fairly long, square-ended tail, slightly spread (aerofoil-thin)
    fused = b.fuse(voxel=0.004, smooth=3, smooth_factor=0.5, max_tris=5000)
    mb = nh.MeshBuilder()
    mb.add(fused)
    # one thin, slightly fanned, square-ended tail plate (thicker along the midline)
    mb.add(nh.tube([(0, 0.075, 0.004), (0, 0.15, 0.002), (0, 0.235, 0.0)], [0.026, 0.045, 0.056],
                   sides=12, scale_xy=(1.0, 0.13)), TAIL)
    for sx in (-1, 1):
        e = HEAD_C + Vector((sx * HEAD_R * 0.8, -HEAD_R * 0.35, HEAD_R * 0.2))
        mb.add(nh.ellipsoid(tuple(e), (0.008, 0.009, 0.009), subdivisions=2), EYE)
        # broad, rounded wings
        mb.add(*nh_flight.make_wing(sx, HALF_SPAN, wing_color, root_x=0.03, y0=-0.02, z0=0.02,
                                    leading=((0.0, -0.06), (0.4, -0.08), (0.7, -0.07), (0.88, -0.045), (1.0, 0.02)),
                                    chord=((0.0, 0.15), (0.45, 0.16), (0.7, 0.14), (0.88, 0.1), (0.97, 0.05), (1.0, 0.012)),
                                    stations=22,
                                    dihedral=((0.0, 0.0), (0.45, 0.025), (1.0, 0.03)),
                                    thickness=((0.0, 0.035), (0.45, 0.016), (1.0, 0.005))))
    return mb.to_object(NAME, roughness=0.5)


if __name__ == "__main__":
    nh.run(build, NAME, views=((35, 25), (20, 70), (180, -35)))
