"""
Procedural Equus ferus przewalskii (Przewalski's horse; living, Mongolia and
China) for map colonies.

The only truly wild horse: stocky (withers ~1.3 m, ~300 kg), short-legged and
deep-bodied, with a big heavy head (deep round jowls, straight to slightly
convex profile), a thick neck, a short stiff upright mane with no forelock,
and a tail whose upper dock has short hair. Yellow-dun coat with a dark dorsal
stripe, a pale belly, the pale "mealy" muzzle and pale eye rings, dark brown
lower legs with faint zebra bars, dark mane and tail. Lofted from measured
cross-sections with nh_loft_ungulate.py. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/equus_przewalskii.py -- [--render out.png]

Output: Assets/Resources/Models/Species/EquusPrzewalskii.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_loft_ungulate as lu  # noqa: E402
from mathutils import Vector  # noqa: E402


class Przewalski(lu.Ungulate):
    name = "EquusPrzewalskii"
    coat, dark, pale = (0.70, 0.54, 0.34), (0.45, 0.33, 0.20), (0.90, 0.85, 0.74)
    mane_col, legs_col, muzzle_col = (0.16, 0.11, 0.07), (0.17, 0.12, 0.08), (0.86, 0.80, 0.69)
    ear_tip_col = (0.22, 0.16, 0.10)
    countershade = 0.65
    leg_dark_z = (0.42, 0.28)

    # metres, withers 1.30 before the leg warp (which lowers the body 0.10: short legs)
    trunk_keys = [
        (-0.725, (1.00, 0.10, 0.11, 0.14, 0.2, 0.2, 2.0)),
        (-0.651, (1.00, 0.17, 0.21, 0.27, 0.30, 0.35, 2.0)),
        (-0.484, (1.00, 0.20, 0.29, 0.33, 0.50, 0.38, 2.1)),   # low withers over a deep chest
        (-0.298, (0.97, 0.23, 0.28, 0.35, 0.30, 0.28, 2.2)),
        (-0.056, (0.95, 0.245, 0.27, 0.35, 0.20, 0.15, 2.3)),  # round barrel, full belly
        (0.186, (0.96, 0.245, 0.28, 0.30, 0.15, 0.12, 2.3)),
        (0.391, (1.01, 0.23, 0.27, 0.25, 0.10, 0.10, 2.3)),    # croup
        (0.577, (1.01, 0.19, 0.21, 0.28, 0.25, 0.05, 2.1)),    # buttock
        (0.688, (1.00, 0.10, 0.11, 0.18, 0.3, 0.1, 2.0)),
    ]
    muscles = [((0.08, -0.675, 0.92), (0.08, 0.075, 0.12)),
               ((0.17, 0.465, 0.97), (0.08, 0.21, 0.23))]
    neck_ctrl = [(0, -0.50, 1.02), (0, -0.72, 1.24), (0, -0.85, 1.50), (0, -0.93, 1.66)]
    neck_keys = [
        (0.0, (0.17, 0.27, 0.27, 0.30, 0.3, 2.0)),
        (0.35, (0.135, 0.25, 0.22, 0.40, 0.35, 2.0)),   # thick, deep, short neck
        (0.70, (0.09, 0.19, 0.10, 0.40, 0.5, 2.0)),
        (1.0, (0.055, 0.10, 0.045, 0.4, 0.5, 2.0)),
    ]
    poll, pitch, head_len = (0, -0.99, 1.68), 54.0, 0.62   # a big heavy head
    head_keys = [
        (0.00, (0.00, 0.112, 0.075, 0.09, 0.40, 0.3, 2.0, 2.0)),
        (0.10, (-0.02, 0.161, 0.11, 0.25, 0.20, 0.2, 2.2, 2.6)),
        (0.25, (-0.09, 0.182, 0.17, 0.36, 0.05, 0.10, 2.4, 3.2)),   # very deep round jowls
        (0.38, (-0.07, 0.163, 0.15, 0.28, 0.0, 0.25, 2.3, 3.4)),   # broad flat forehead
        (0.52, (-0.055, 0.128, 0.13, 0.21, 0.10, 0.30, 2.3, 2.6)),  # slightly convex (Roman) nose
        (0.68, (-0.05, 0.107, 0.12, 0.19, 0.20, 0.30, 2.3, 2.4)),
        (0.82, (-0.05, 0.107, 0.105, 0.18, 0.25, 0.25, 2.3, 2.3)),
        (0.92, (-0.055, 0.118, 0.10, 0.175, 0.20, 0.25, 2.4, 2.3)),
        (1.00, (-0.06, 0.086, 0.07, 0.125, 0.2, 0.2, 2.0, 2.0)),
    ]
    eye = (0.35, 0.05, 0.021, 0.28, 0.12)
    mouth = (0.76, 1.0, -0.12)
    lips = (0.91, -0.16, (0.06, 0.07, 0.04))
    alar = (0.90, 0.07, 0.03, (0.03, 0.05, 0.035))
    nostril_at = (0.92, 0.02, (0.6, 0.35))
    ears = dict(lu.Ungulate.ears, length=0.19, width=0.075, tip=0.3)
    front_x, hind_x = 0.125, 0.13
    front_pts = [(0.85, -0.515, 1.10), (1, -0.625, 0.95), (1, -0.505, 0.74), (1, -0.525, 0.44), (1, -0.530, 0.38),
                 (1, -0.535, 0.16), (1, -0.555, 0.11), (1, -0.580, 0.06)]
    front_rad = [(0.065, 0.11), (0.08, 0.10), (0.075, 0.09), (0.05, 0.058), (0.048, 0.056), (0.034, 0.046),
                 (0.044, 0.05), (0.037, 0.042)]
    hind_pts = [(0.85, 0.385, 1.12), (1, 0.325, 0.86), (1, 0.285, 0.74), (1, 0.525, 0.47), (1, 0.530, 0.40),
                (1, 0.510, 0.16), (1, 0.495, 0.11), (1, 0.470, 0.06)]
    hind_rad = [(0.12, 0.17), (0.11, 0.14), (0.08, 0.10), (0.048, 0.07), (0.04, 0.06), (0.034, 0.046),
                (0.044, 0.05), (0.037, 0.042)]
    hoof = (0.036, 0.045, 0.075)
    # tail: the dock carries short coat-coloured hair, the long dark hair starts a third of the way down
    tail_pts = [(0, 0.67, 1.12), (0, 0.75, 1.03), (0, 0.79, 0.86), (0, 0.81, 0.62), (0, 0.81, 0.42)]
    tail_rad = [0.04, 0.045, 0.06, 0.06, 0.015]
    mane = (lambda t: (0.08 + 0.07 * math.sin(math.pi * min(1, t * 1.15))) * (1 - 0.5 * t ** 2), 0.075, (0.30, 0.22, 0.14))
    lower = (0.07, 0.72)
    max_tris = 10000
    shoulder_y, hip_y = -0.575, 0.415

    def pattern(self, p, n, c):
        # the upper tail dock is coat-coloured
        if p.y > 0.65 and p.z > 0.85 and abs(p.x) < 0.07:
            c = nh.lerp(c, self.coat, nh.smoothstep(0.85, 0.95, p.z))
        # faint zebra barring on the forearms and gaskins / above the dark stockings
        if 0.25 < p.z < 0.55 and abs(p.y) > 0.35:
            band = 0.5 + 0.5 * math.sin(p.z * 70.0)
            c = nh.lerp(c, self.mane_col, 0.35 * nh.smoothstep(0.65, 0.9, band))
        return c


if __name__ == "__main__":
    Przewalski().run()
