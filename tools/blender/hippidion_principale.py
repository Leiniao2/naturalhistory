"""
Procedural Hippidion principale (Late Pliocene - Late Pleistocene of the South
American pampas), a short-legged, stocky native South American horse, for map
colonies.

A heavy (250-470 kg) one-toed horse lofted with nh_loft_ungulate.py: a deep
barrel on short, robust legs with notably short cannons, a thick neck with an
upright mane, and a very large head whose long, deep nasal notch (free nasal
bones) points to a big, mobile upper lip, shown as a heavy, overhanging
muzzle. Dun coat with a dorsal stripe and darker legs, inferred from living
wild equids. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/hippidion_principale.py -- [--render out.png]

Output: Assets/Resources/Models/Species/HippidionPrincipale.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_loft_ungulate as lu  # noqa: E402


class Hippidion(lu.Ungulate):
    name = "HippidionPrincipale"
    coat, dark, pale = (0.60, 0.45, 0.29), (0.36, 0.26, 0.17), (0.84, 0.77, 0.63)
    mane_col, legs_col, muzzle_col = (0.20, 0.15, 0.10), (0.22, 0.16, 0.11), (0.78, 0.70, 0.58)
    ear_tip_col = (0.22, 0.16, 0.10)
    countershade = 0.65
    leg_dark_z = (0.36, 0.22)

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
    poll, pitch, head_len = (0, -0.99, 1.62), 50.0, 0.70   # a very large head (mounts: ~0.55 of withers)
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
    lips = (0.90, -0.15, (0.07, 0.08, 0.045))
    upper_lip = (0.96, -0.01, (0.09, 0.075, 0.08))   # big mobile upper lip over the long nasal notch
    alar = (0.90, 0.07, 0.03, (0.03, 0.05, 0.035))
    nostril_at = (0.92, 0.02, (0.6, 0.35))
    ears = dict(lu.Ungulate.ears, length=0.19, width=0.075, tip=0.3)
    front_x, hind_x = 0.125, 0.13
    front_pts = [(0.85, -0.515, 1.10), (1, -0.625, 0.95), (1, -0.505, 0.74), (1, -0.525, 0.38), (1, -0.530, 0.33),
                 (1, -0.535, 0.15), (1, -0.555, 0.11), (1, -0.580, 0.06)]
    front_rad = [(0.073, 0.123), (0.090, 0.112), (0.084, 0.101), (0.056, 0.065), (0.054, 0.063), (0.038, 0.052),
                 (0.049, 0.056), (0.041, 0.047)]
    hind_pts = [(0.85, 0.385, 1.12), (1, 0.325, 0.86), (1, 0.285, 0.74), (1, 0.525, 0.42), (1, 0.530, 0.36),
                (1, 0.510, 0.15), (1, 0.495, 0.11), (1, 0.470, 0.06)]
    hind_rad = [(0.134, 0.190), (0.123, 0.157), (0.090, 0.112), (0.054, 0.078), (0.045, 0.067), (0.038, 0.052),
                (0.049, 0.056), (0.041, 0.047)]
    hoof = (0.040, 0.050, 0.075)
    # tail: the dock carries short coat-coloured hair, the long dark hair starts a third of the way down
    tail_pts = [(0, 0.67, 1.12), (0, 0.75, 1.03), (0, 0.79, 0.86), (0, 0.81, 0.62), (0, 0.81, 0.42)]
    tail_rad = [0.04, 0.045, 0.06, 0.06, 0.015]
    mane = (lambda t: (0.08 + 0.07 * math.sin(math.pi * min(1, t * 1.15))) * (1 - 0.5 * t ** 2), 0.075, (0.30, 0.22, 0.14))
    lower = (0.12, 0.72)   # short, robust limbs (Wikipedia: 'short and stocky')
    max_tris = 10000
    shoulder_y, hip_y = -0.575, 0.415


    def extra_soft(self, b):
        H = self.head()
        t, u, r = self.upper_lip
        b.add(nh.ellipsoid(H.at(t, 0, u), tuple(self.head_len * k for k in r), subdivisions=3, rotation=H.rot()),
              self.muzzle_col)


if __name__ == "__main__":
    Hippidion().run()
