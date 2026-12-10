"""
Procedural Titanomyrma gigantea (Germany, early-middle Eocene, ~49-47 Ma) for map colonies:
the largest ant known, its winged queens about 6 cm long with a 15 cm wingspan,
as big as a hummingbird. Built with nh_ant.py.

Shown as a queen on the ground: a big head with strong mandibles, a deep thorax,
a one-node waist and a huge, long gaster, with her four smoky-brown wings folded
flat over the back and reaching past the tip of the gaster: see-through membranes
(nh_model.WING_ALPHA) with an ant's few fine veins (a dark pterostigma, the closed radial
cell, a submarginal and a discoidal cell; laid out with apis_mellifera.vein_parts). No sting is shown.
Dark chestnut-brown, glossy. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/titanomyrma_gigantea.py -- [--render out.png]

Output: Assets/Resources/Models/Species/TitanomyrmaGigantea.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_ant  # noqa: E402
import apis_mellifera as bee  # noqa: E402  (the shared bee/wasp/ant wing veins)
from mathutils import Vector  # noqa: E402

BROWN = (0.26, 0.15, 0.08)
DARK = (0.16, 0.09, 0.05)
LEG = (0.30, 0.18, 0.10)
WING = (0.50, 0.43, 0.34)        # smoky brown, see-through (nh_model.WING_ALPHA)
VEIN = (0.17, 0.11, 0.07)
VEIN_PALE = (0.30, 0.23, 0.16)

# (u, v): u root 0 .. tip 1, v 0 on the costal edge (outer, folded) .. 1 on the inner edge
FORE_VEINS = [
    ([(0.0, 0.0), (0.22, 0.0), (0.44, 0.0)], 1.3),                               # costa
    ([(0.01, 0.07), (0.22, 0.09), (0.42, 0.04)], 1.1),                            # Sc + R
    ([(0.42, 0.015), (0.48, 0.03), (0.53, 0.02)], 2.4),                           # pterostigma
    ([(0.53, 0.02), (0.68, 0.05), (0.79, 0.11)], 0.7),                            # R1
    ([(0.46, 0.09), (0.60, 0.19), (0.72, 0.17), (0.79, 0.11)], 0.75),             # Rs (radial cell)
    ([(0.01, 0.14), (0.15, 0.25), (0.29, 0.36)], 0.9),                            # M + Cu
    ([(0.29, 0.36), (0.36, 0.21), (0.43, 0.075)], 0.85),                          # basal vein
    ([(0.29, 0.36), (0.50, 0.40), (0.70, 0.45)], 0.7),                            # M
    ([(0.70, 0.45), (0.86, 0.52)], 0.35),
    ([(0.59, 0.185), (0.57, 0.30), (0.585, 0.425)], 0.55),                        # rs-m
    ([(0.29, 0.36), (0.45, 0.55), (0.62, 0.66)], 0.7),                            # Cu
    ([(0.62, 0.66), (0.74, 0.74)], 0.3),
    ([(0.45, 0.395), (0.475, 0.535)], 0.5),                                       # m-cu
    ([(0.03, 0.28), (0.17, 0.52), (0.31, 0.72)], 0.6),                            # anal vein
    ([(0.20, 0.30), (0.23, 0.53)], 0.45),                                         # cu-a
]
HIND_VEINS = [
    ([(0.0, 0.02), (0.25, 0.03), (0.45, 0.0)], 1.0),
    ([(0.30, 0.05), (0.52, 0.12), (0.70, 0.16)], 0.55),
    ([(0.01, 0.14), (0.20, 0.30), (0.35, 0.40)], 0.8),
    ([(0.35, 0.40), (0.55, 0.45), (0.70, 0.51)], 0.5),
    ([(0.35, 0.40), (0.48, 0.56), (0.56, 0.66)], 0.45),
    ([(0.33, 0.055), (0.36, 0.22), (0.35, 0.40)], 0.5),
    ([(0.04, 0.30), (0.15, 0.48), (0.25, 0.62)], 0.4),
]

PARAMS = dict(
    base=0.14,
    head_w=0.12, head_l=0.12, head_h=0.085, head_pitch=10.0, head_z=0.085, neck=0.95,
    eye_r=0.034, eye_y=-0.12, mandible=1.15, mandible_teeth=5,
    scape=0.22, funiculus=0.30, fun_segs=11, club_segs=0, ant_r=0.011,
    meso_len=0.40, meso_h=0.17, meso_w=0.95, groove=0.12,
    meso_profile=((0.0, 0.50), (0.12, 0.90), (0.30, 1.00), (0.50, 0.98), (0.65, 0.86),
                  (0.80, 0.78), (0.92, 0.66), (1.0, 0.40)),
    waist="node", pet_h=0.055, pet_w=0.045,
    gaster_l=0.36, gaster_w=0.17, gaster_h=0.14, gaster_tilt=4.0, gaster_bands=5,
    sting=False,
    legs=1.25, knee_rise=0.10, leg_r=0.015,
    head_col=BROWN, meso_col=BROWN, gaster_col=DARK, leg_col=LEG, antenna_col=LEG,
    mandible_col=(0.20, 0.10, 0.05), gloss=0.4,
)


def wings(ant):
    """Fore and hind wings folded flat over the gaster, slightly spread, smoky brown."""
    c, r = ant.meso_point(0.42)
    top = c.z + r
    g_top = ant.gaster_c.z + ant.p["gaster_h"] + 0.012
    tip_y = ant.gaster_c.y + ant.p["gaster_l"] * 1.15
    for sx in (-1, 1):
        for (y0, length, width, spread, dz) in ((c.y, tip_y - c.y, 0.21, 0.06, 0.012),
                                                (c.y + 0.07, (tip_y - c.y) * 0.72, 0.15, 0.16, 0.0)):
            root = Vector((sx * 0.02, y0, top + dz))
            d = Vector((sx * spread, 1.0, 0)).normalized()
            side = Vector((d.y * sx, -d.x * sx, 0)) * sx

            def edge(t, v, root=root, d=d, side=side, length=length, width=width, dz=dz):
                """Point on the wing: v 0 on the curved outer (costal) edge, 1 on the inner one."""
                w = width * math.sin(math.pi * min(1.0, t * 1.08)) ** 0.7 * (0.55 + 0.45 * t)
                off = w + (-width * 0.08 - w) * v
                p = root + d * length * t + side * sx * off
                p.z = top + dz + (g_top - top) * nh.smoothstep(0.0, 0.5, t) - 0.45 * w * (1.0 - v)  # drooping over the sides
                return p

            n = 14
            outline = [tuple(edge(i / n, 0.0)) for i in range(n + 1)]
            outline += [tuple(edge(i / n, 1.0)) for i in range(n - 1, 0, -1)]
            ant.mb.add(nh.flat_panel(outline, 0.006), WING, smooth=False, alpha=nh.WING_ALPHA)
            veins = FORE_VEINS if dz else HIND_VEINS
            for bm, col in bee.vein_parts(lambda u, v, e=edge: e(u * 0.97, v), veins, 31 + sx + 3 * (dz > 0),
                                          0.0024, VEIN, VEIN_PALE, thickness=0.009):
                ant.mb.add(bm, col, smooth=False)


if __name__ == "__main__":
    nh_ant.run(PARAMS, "TitanomyrmaGigantea", extra=wings, roughness=0.5)
