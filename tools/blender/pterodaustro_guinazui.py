"""
Procedural Pterodaustro guinazui (Early Cretaceous ctenochasmatid pterosaur, Lagarcito
Formation, Argentina).

A flamingo-like filter-feeding pterosaur with a 2.5-metre wingspan: a very long, slender
head whose jaws curve upwards towards the tip, the lower jaw lined with a dense comb of
about a thousand long, fine, bristle-like teeth for sieving water; a long neck, a small
furry body, broad membranous wings and short legs. Pink-tinged pale body and wing
membrane fading to rose at the wingtips, a dusky bill (pink colour conjectural, from its
flamingo-like diet).
Faces -Y, pivot at the body centre (Soar style).

Usage:
  blender --background --python tools/blender/pterodaustro_guinazui.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Pterodaustro.fbx
"""

import sys

import math
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_cre_core as cc  # noqa: E402
import nh_cre_flier as fl  # noqa: E402

BODY = (0.90, 0.60, 0.58)
BELLY = (0.97, 0.90, 0.86)
WING = (0.86, 0.55, 0.52)
WING_TIP = (0.66, 0.26, 0.30)
BILL = (0.56, 0.44, 0.42)
BRISTLE = (0.95, 0.92, 0.85)


def body_paint(co, n):
    c = cc.countershade(n, BELLY, BODY, BODY)
    if co.y < -0.36:
        c = nh.lerp(c, BILL, nh.smoothstep(-0.40, -0.55, co.y))
    return cc.mottle(c, co, 0.06)


def wing_col(co, n):
    c = nh.lerp(WING, WING_TIP, nh.smoothstep(0.7, 1.5, abs(co.x)))
    if n.z < -0.3:
        c = nh.lerp(c, BELLY, 0.4)
    return cc.mottle(c, co, 0.08, 5.0)


def make():
    # tail stub -> body -> long neck -> long, up-curved bill
    axis = [(0.22, 0.0, 0.0, 0.0), (0.18, 0.0, 0.015, 0.015), (0.10, 0.0, 0.055, 0.05),
            (0.0, 0.0, 0.07, 0.06), (-0.08, 0.01, 0.055, 0.05), (-0.16, 0.035, 0.025, 0.025),
            (-0.26, 0.06, 0.022, 0.022), (-0.32, 0.07, 0.026, 0.03), (-0.39, 0.067, 0.016, 0.02),
            (-0.48, 0.069, 0.011, 0.013), (-0.56, 0.079, 0.008, 0.009), (-0.615, 0.10, 0.0, 0.0)]
    f = fl.Flier(name="Pterodaustro", axis=axis, paint=body_paint, eye=(0.022, -0.335, 0.085, 0.008),
                 eye_col=(0.10, 0.06, 0.04), disp=cc.fuzz_disp(0.003, 60.0))
    f.blobs.append(((0.06, -0.05, 0.02), (0.05, 0.05, 0.035), True))
    # pterosaur planform: leading edge forward to the wrist then swept back along the wing
    # finger to a pointed tip; trailing edge concave, the membrane running back to the ankles
    lead = [(0.05, -0.06, 0.02), (0.30, -0.10, 0.05), (0.48, -0.075, 0.06), (0.82, -0.01, 0.08),
            (1.10, 0.05, 0.10), (1.30, 0.11, 0.12)]
    trail = [(0.06, 0.24, 0.0), (0.26, 0.22, 0.02), (0.48, 0.15, 0.04), (0.82, 0.11, 0.07),
             (1.10, 0.11, 0.10), (1.30, 0.115, 0.12)]
    wing = fl.Wing(lead, trail, wing_col, thickness=0.012, nv=8, billow=0.015,
                   bone=((0.70, 0.45, 0.42), 0.02))
    f.wings.append(wing)
    f.tubes.append(([(0.05, 0.10, -0.01), (0.07, 0.20, -0.02), (0.07, 0.27, -0.02)], [0.018, 0.011, 0.007], True))

    def crisp(mb, f):
        # the lower jaw: a long, thin, strongly up-curved rod below the bill
        pts = cc.bezier_pts((0, -0.36, 0.045), (0, -0.53, 0.038), (0, -0.605, 0.092), 12)
        mb.add(nh.tube(pts, [0.013, 0.012, 0.011, 0.01, 0.0095, 0.009, 0.008, 0.007, 0.006, 0.005, 0.003, 0.0],
                       sides=8), BILL)
        # the dense comb of ~1000 pale bristle teeth: a thin fringe sheet hanging from both jaw
        # rami, deepest mid-jaw (bristles ~3 cm), with separate bristles along its lower edge
        for sx in (1, -1):
            pairs = []
            for i, p in enumerate(pts[1:-1]):
                u = i / (len(pts) - 3)
                d = 0.028 * math.sin(math.pi * min(1.0, 0.1 + 0.9 * u)) ** 0.6
                pairs.append((p + Vector((sx * 0.004, 0, -0.004)), p + Vector((sx * 0.006, 0.004, -0.004 - d))))
            mb.add(cc.ribbon(pairs, 0.003, normal_hint=Vector((sx, 0, 0))), BRISTLE)
        for i, p in enumerate(pts[2:-2]):
            for k in range(3):
                q = p + Vector((0, 0.009 * k, 0))
                for sx in (1, -1):
                    mb.add(cc.cone(q + Vector((sx * 0.005, 0, -0.01)), q + Vector((sx * 0.007, 0.003, -0.034)), 0.0015,
                                   sides=3), BRISTLE, smooth=False)
    f.crisp = crisp
    return f


if __name__ == "__main__":
    fl.run(make, "Pterodaustro")
