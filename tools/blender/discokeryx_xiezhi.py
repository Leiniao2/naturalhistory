"""
Procedural Discokeryx xiezhi (early Miocene, ~17-16.9 Ma, Halamagai Formation,
Junggar Basin, NW China), the most extreme headbutting giraffoid known
(Prolibytheriidae), for map colonies.

A sheep-sized (~1.5 m long) okapi-like animal lofted with nh_loft_ungulate.py,
following the skeletal reconstruction (Iofrida 2022, after Wang et al.): a deep
barrel on long slender legs with cloven hooves, a thick, raised neck (its
thickened cervical centra and elaborate head-neck joints), a
broad, thick-roofed skull and, in the middle of the head, a single flat
disc-shaped ossicone covered in keratin (Wang et al. 2022, Science), small
ears held out to the sides below it, and a short tail. Coat inferred: plain
greyish tan with a paler belly. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/discokeryx_xiezhi.py -- [--render out.png]

Output: Assets/Resources/Models/Species/DiscokeryxXiezhi.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_loft_ungulate as lu  # noqa: E402
from mathutils import Vector  # noqa: E402

COAT = (0.56, 0.46, 0.34)
KERATIN = (0.22, 0.20, 0.18)
KERATIN_RIM = (0.40, 0.36, 0.30)


class Discokeryx(lu.Ungulate):
    name = "DiscokeryxXiezhi"
    coat, dark, pale = COAT, (0.36, 0.29, 0.21), (0.82, 0.76, 0.64)
    mane_col, legs_col, muzzle_col = (0.30, 0.24, 0.17), (0.40, 0.32, 0.23), (0.20, 0.16, 0.13)
    ear_tip_col = (0.32, 0.25, 0.18)
    countershade, grain = 0.6, 0.12
    leg_dark_z = (0.45, 0.30)
    dorsal_stripe = 0.0
    muzzle_t = (0.86, 0.97)

    # metres before a small leg warp (okapi-like frame)
    trunk_keys = [
        (-0.76, (1.24, 0.09, 0.10, 0.13, 0.2, 0.2, 2.0)),
        (-0.68, (1.24, 0.15, 0.22, 0.27, 0.30, 0.35, 2.0)),
        (-0.50, (1.25, 0.19, 0.30, 0.33, 0.45, 0.35, 2.2)),   # deep, broad chest
        (-0.28, (1.22, 0.215, 0.29, 0.32, 0.30, 0.25, 2.3)),
        (-0.04, (1.20, 0.225, 0.28, 0.30, 0.20, 0.15, 2.3)),   # barrel
        (0.20, (1.20, 0.215, 0.27, 0.27, 0.20, 0.15, 2.3)),
        (0.40, (1.21, 0.185, 0.24, 0.22, 0.15, 0.10, 2.3)),    # croup ~1.45
        (0.58, (1.20, 0.155, 0.19, 0.25, 0.25, 0.05, 2.1)),
        (0.68, (1.18, 0.08, 0.09, 0.15, 0.3, 0.1, 2.0)),
    ]
    muscles = [((0.07, -0.69, 1.12), (0.07, 0.07, 0.11)),
               ((0.15, 0.46, 1.17), (0.07, 0.18, 0.21))]
    # thick neck, raised (the headbutting column)
    neck_ctrl = [(0, -0.50, 1.32), (0, -0.67, 1.54), (0, -0.80, 1.76), (0, -0.88, 1.91)]   # raised ~50 deg (skeletal drawing)
    neck_keys = [
        (0.0, (0.16, 0.25, 0.26, 0.35, 0.3, 2.1)),
        (0.40, (0.12, 0.17, 0.16, 0.35, 0.35, 2.1)),   # thick (thickened cervical centra)
        (0.75, (0.095, 0.13, 0.10, 0.35, 0.40, 2.1)),
        (1.0, (0.075, 0.10, 0.07, 0.35, 0.45, 2.1)),
    ]
    poll, pitch, head_len = (0, -0.93, 1.95), 50.0, 0.46
    head_keys = [
        (0.00, (0.00, 0.12, 0.08, 0.09, 0.40, 0.3, 2.0, 2.0)),
        (0.12, (-0.01, 0.19, 0.14, 0.18, 0.20, 0.2, 2.3, 3.0)),    # broad, thick-roofed cranium
        (0.28, (-0.03, 0.19, 0.15, 0.21, 0.05, 0.10, 2.4, 3.2)),
        (0.40, (-0.03, 0.16, 0.13, 0.17, 0.0, 0.25, 2.3, 3.0)),
        (0.55, (-0.03, 0.105, 0.10, 0.125, 0.10, 0.30, 2.2, 2.5)),
        (0.72, (-0.03, 0.088, 0.09, 0.105, 0.20, 0.30, 2.2, 2.3)),
        (0.86, (-0.035, 0.092, 0.085, 0.105, 0.25, 0.25, 2.2, 2.3)),
        (0.95, (-0.04, 0.092, 0.08, 0.10, 0.20, 0.25, 2.3, 2.3)),
        (1.00, (-0.045, 0.068, 0.06, 0.075, 0.2, 0.2, 2.0, 2.0)),
    ]
    eye = (0.36, 0.03, 0.020, 0.22, 0.10)
    cheek = (0.30, 0.13, -0.10, (0.03, 0.13, 0.09))
    mouth = (0.80, 1.0, -0.09)
    lips = (0.93, -0.11, (0.06, 0.07, 0.04))
    alar = (0.92, 0.065, 0.03, (0.03, 0.045, 0.035))
    nostril_at = (0.94, 0.02, (0.6, 0.35))
    # very large, broad ears held out to the sides
    ears = dict(t=0.08, s=0.15, u=0.02, length=0.26, width=0.10, depth=0.06, tip=0.35,
                up=(0.95, 0.25, 0.15), fwd=(0.2, -1, 0.3))   # held out sideways, below the disc
    front_x, hind_x = 0.11, 0.115
    front_pts = [(0.85, -0.56, 1.30), (1, -0.68, 1.15), (1, -0.56, 0.92), (1, -0.58, 0.52), (1, -0.585, 0.46),
                 (1, -0.59, 0.17), (1, -0.61, 0.11), (1, -0.635, 0.06)]
    front_rad = [(0.060, 0.100), (0.070, 0.090), (0.060, 0.075), (0.040, 0.048), (0.038, 0.046), (0.028, 0.036),
                 (0.032, 0.038), (0.030, 0.034)]
    hind_pts = [(0.85, 0.40, 1.30), (1, 0.33, 1.02), (1, 0.29, 0.88), (1, 0.55, 0.55), (1, 0.555, 0.48),
                (1, 0.535, 0.17), (1, 0.52, 0.11), (1, 0.495, 0.06)]
    hind_rad = [(0.100, 0.150), (0.090, 0.120), (0.070, 0.090), (0.040, 0.060), (0.034, 0.050), (0.028, 0.036),
                (0.032, 0.038), (0.030, 0.034)]
    shoulder_y, hip_y, pivot_z = -0.62, 0.42, (1.2, 1.2)
    hoof = (0.032, 0.042, 0.07)
    cloven = True
    hoof_col = (0.08, 0.07, 0.06)
    tail_pts = [(0, 0.67, 1.38), (0, 0.72, 1.30), (0, 0.74, 1.20), (0, 0.75, 1.12)]
    tail_rad = [0.035, 0.03, 0.025, 0.01]
    mane = None
    max_tris = 10000
    lower = (0.10, 0.90)   # skeletal reconstruction (Iofrida 2022): long slender legs


    def extra_soft(self, b):
        H = self.head()
        # the bony boss under the disc, fused into the forehead
        b.add(nh.ellipsoid(H.at(0.26, 0, 0.12), (0.07, 0.06, 0.05), subdivisions=3, rotation=H.rot()), COAT)

    def extra_crisp(self, mb, surf):
        H = self.head()
        # the disc: a flat, round, keratin-covered plate on a short stalk, facing up and forward
        c = Vector(H.at(0.26, 0, 0.24))
        n = (H.U * 0.85 - H.F * 0.25).normalized()
        sd = Vector((1, 0, 0))
        fw = n.cross(sd).normalized()
        bm = bmesh.new()
        rings, k = [], 28
        for i, (r, h) in enumerate(((0.001, 0.018), (0.045, 0.016), (0.068, 0.010), (0.075, 0.0), (0.068, -0.010),
                                    (0.045, -0.015), (0.001, -0.016))):
            rings.append([bm.verts.new(c + n * h + (sd * math.cos(a) * r + fw * math.sin(a) * r * 0.92))
                          for a in (j / k * math.tau for j in range(k))])
        for a, b2 in zip(rings, rings[1:]):
            for j in range(k):
                bm.faces.new([a[j], a[(j + 1) % k], b2[(j + 1) % k], b2[j]])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        mb.add(bm, lambda co, nn: nh.lerp(KERATIN, KERATIN_RIM, nh.smoothstep(0.045, 0.072, (Vector(co) - c).length)),
               alpha=nh.HORN_ALPHA)
        top = Vector(H.at(0.26, 0, 0.14))
        mb.add(nh.tube([tuple(top), tuple(c - n * 0.012)], [0.04, 0.042], sides=14), COAT)


if __name__ == "__main__":
    Discokeryx().run()
