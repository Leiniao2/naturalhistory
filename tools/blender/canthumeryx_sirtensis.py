"""
Procedural Canthumeryx sirtensis (early Miocene, ~18-17 Ma, Gebel Zelten in
Libya, Kenya), one of the earliest giraffoids, for map colonies.

A deer-sized (~1.5 m long) woodland browser lofted with nh_loft_ungulate.py on
the okapi's body plan, but with the neck and legs only modestly elongated, a
nearly level back, a long narrow head with big lateral eyes and medium ears,
and a pair of small, flattened, skin-covered supra-orbital bumps projecting to
the sides (the precursors of ossicones), cloven hooves and a short tail.
Coat inferred: plain brown with a paler belly and a darker back. Faces -Y,
pivot on the ground.

Usage:
  blender --background --python tools/blender/canthumeryx_sirtensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/CanthumeryxSirtensis.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_loft_ungulate as lu  # noqa: E402
from mathutils import Vector  # noqa: E402

COAT = (0.50, 0.37, 0.24)


class Canthumeryx(lu.Ungulate):
    name = "CanthumeryxSirtensis"
    coat, dark, pale = COAT, (0.30, 0.21, 0.13), (0.82, 0.74, 0.60)
    mane_col, legs_col, muzzle_col = (0.22, 0.15, 0.10), (0.36, 0.26, 0.17), (0.18, 0.13, 0.10)
    ear_tip_col = (0.25, 0.17, 0.11)
    countershade, grain = 0.6, 0.10
    leg_dark_z = (0.55, 0.40)
    dorsal_stripe = 0.25
    muzzle_t = (0.86, 0.97)

    # metres before the leg warp (okapi-like frame; the warp shortens the legs to deer proportions)
    trunk_keys = [
        (-0.76, (1.24, 0.078, 0.10, 0.13, 0.2, 0.2, 2.0)),
        (-0.68, (1.24, 0.131, 0.22, 0.27, 0.30, 0.35, 2.0)),
        (-0.50, (1.25, 0.152, 0.29, 0.32, 0.50, 0.40, 2.1)),   # withers barely above the croup
        (-0.28, (1.21, 0.170, 0.29, 0.31, 0.35, 0.30, 2.2)),
        (-0.04, (1.18, 0.178, 0.26, 0.28, 0.25, 0.20, 2.2)),
        (0.20, (1.18, 0.170, 0.25, 0.25, 0.20, 0.15, 2.2)),
        (0.40, (1.21, 0.161, 0.24, 0.22, 0.15, 0.10, 2.3)),    # croup ~1.45
        (0.58, (1.20, 0.135, 0.19, 0.25, 0.25, 0.05, 2.1)),
        (0.68, (1.18, 0.070, 0.09, 0.15, 0.3, 0.1, 2.0)),
    ]
    muscles = [((0.06, -0.69, 1.12), (0.06, 0.065, 0.10)),
               ((0.125, 0.46, 1.17), (0.06, 0.17, 0.20))]
    neck_ctrl = [(0, -0.50, 1.30), (0, -0.68, 1.48), (0, -0.82, 1.66), (0, -0.90, 1.79)]   # modest neck
    neck_keys = [
        (0.0, (0.14, 0.24, 0.24, 0.35, 0.3, 2.0)),
        (0.40, (0.09, 0.15, 0.13, 0.40, 0.35, 2.0)),
        (0.75, (0.065, 0.10, 0.075, 0.40, 0.45, 2.0)),
        (1.0, (0.05, 0.075, 0.05, 0.4, 0.5, 2.0)),
    ]
    poll, pitch, head_len = (0, -0.94, 1.83), 52.0, 0.37
    head_keys = [
        (0.00, (0.00, 0.12, 0.08, 0.09, 0.40, 0.3, 2.0, 2.0)),
        (0.12, (-0.02, 0.15, 0.10, 0.15, 0.20, 0.2, 2.2, 2.6)),
        (0.28, (-0.04, 0.155, 0.12, 0.17, 0.05, 0.10, 2.3, 3.0)),   # slimmer, deer-like jowl
        (0.40, (-0.04, 0.145, 0.12, 0.17, 0.0, 0.25, 2.3, 3.0)),
        (0.55, (-0.03, 0.105, 0.10, 0.125, 0.10, 0.30, 2.2, 2.5)),
        (0.72, (-0.03, 0.088, 0.09, 0.105, 0.20, 0.30, 2.2, 2.3)),
        (0.86, (-0.035, 0.092, 0.085, 0.105, 0.25, 0.25, 2.2, 2.3)),
        (0.95, (-0.04, 0.092, 0.08, 0.10, 0.20, 0.25, 2.3, 2.3)),
        (1.00, (-0.045, 0.068, 0.06, 0.075, 0.2, 0.2, 2.0, 2.0)),
    ]
    eye = (0.34, 0.05, 0.022, 0.24, 0.10)
    cheek = (0.30, 0.13, -0.10, (0.03, 0.13, 0.09))
    mouth = (0.80, 1.0, -0.09)
    lips = (0.93, -0.11, (0.06, 0.07, 0.04))
    alar = (0.92, 0.065, 0.03, (0.03, 0.045, 0.035))
    nostril_at = (0.94, 0.02, (0.6, 0.35))
    # very large, broad ears held out to the sides
    ears = dict(t=0.06, s=0.10, u=0.07, length=0.30, width=0.12, depth=0.07, tip=0.35,
                up=(0.7, 0.2, 0.7), fwd=(0.25, -1, 0.15))
    front_x, hind_x = 0.095, 0.10
    front_pts = [(0.85, -0.56, 1.30), (1, -0.68, 1.15), (1, -0.56, 0.92), (1, -0.58, 0.52), (1, -0.585, 0.46),
                 (1, -0.59, 0.17), (1, -0.61, 0.11), (1, -0.635, 0.06)]
    front_rad = [(0.05, 0.09), (0.06, 0.085), (0.06, 0.075), (0.04, 0.048), (0.038, 0.046), (0.028, 0.036),
                 (0.032, 0.038), (0.030, 0.034)]
    hind_pts = [(0.85, 0.40, 1.30), (1, 0.33, 1.02), (1, 0.29, 0.88), (1, 0.55, 0.55), (1, 0.555, 0.48),
                (1, 0.535, 0.17), (1, 0.52, 0.11), (1, 0.495, 0.06)]
    hind_rad = [(0.085, 0.14), (0.08, 0.11), (0.07, 0.09), (0.04, 0.06), (0.034, 0.05), (0.028, 0.036),
                (0.032, 0.038), (0.030, 0.034)]
    shoulder_y, hip_y, pivot_z = -0.62, 0.42, (1.2, 1.2)
    hoof = (0.032, 0.042, 0.07)
    cloven = True
    hoof_col = (0.10, 0.08, 0.07)
    tail_pts = [(0, 0.67, 1.38), (0, 0.72, 1.28), (0, 0.75, 1.12), (0, 0.76, 0.98), (0, 0.76, 0.90)]
    tail_rad = [0.03, 0.025, 0.022, 0.035, 0.008]
    mane = None
    max_tris = 10000
    lower = (0.20, 0.90)


    def extra_crisp(self, mb, surf):
        H = self.head()
        for sx in (-1, 1):   # small flattened supra-orbital bumps, pointing out to the sides
            o = Vector(H.at(0.24, sx * 0.11, 0.08))
            q, nq = surf.near(o)
            d = (Vector((sx * 0.6, 0, 0)) + H.U * 0.7 - H.F * 0.3).normalized()
            lu.ossicone(mb, q - Vector(nq) * 0.01, d, 0.032, 0.022, 0.015, COAT, flat=0.55)


if __name__ == "__main__":
    Canthumeryx().run()
