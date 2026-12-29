"""
Procedural okapi (Okapia johnstoni; living, Ituri rainforest, DR Congo) for map
colonies: the giraffe's only living relative.

Lofted from measured cross-sections with nh_loft_ungulate.py: a short body
sloping from high withers (~1.6 m) to a lower croup, long slim legs, a long
neck, a long narrow head with big lateral eyes and very large, broad ears, the
male's two short skin-covered ossicones with bare tips, cloven hooves and a
tufted tail. Coat: velvety chocolate / maroon body, bold white horizontal
stripes on the haunches and the tops of the forelegs, white lower legs with a
dark band at the fetlock and knee, a pale cream face and throat with a dark
chestnut forehead and nose ridge and a dark muzzle. Faces -Y, pivot on the
ground.

Usage:
  blender --background --python tools/blender/okapia_johnstoni.py -- [--render out.png]

Output: Assets/Resources/Models/Species/OkapiaJohnstoni.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_loft_ungulate as lu  # noqa: E402
from mathutils import Vector  # noqa: E402

BODY = (0.21, 0.10, 0.08)
DARK = (0.10, 0.05, 0.04)
WHITE = (0.90, 0.87, 0.80)
FACE = (0.88, 0.85, 0.80)
CHESTNUT = (0.36, 0.17, 0.10)
GREYBROWN = (0.40, 0.32, 0.27)
MUZZLE = (0.10, 0.07, 0.06)


class Okapi(lu.Ungulate):
    name = "OkapiaJohnstoni"
    coat, dark, pale = BODY, DARK, (0.30, 0.16, 0.12)
    mane_col, legs_col, muzzle_col = (0.12, 0.06, 0.04), WHITE, MUZZLE
    ear_tip_col = (0.10, 0.05, 0.03)
    countershade, grain = 0.35, 0.08
    leg_dark_z = None
    dorsal_stripe = 0.0
    muzzle_t = None   # painted in pattern()

    # metres; withers 1.60, croup ~1.45 (the back slopes down to the rear)
    trunk_keys = [
        (-0.76, (1.24, 0.09, 0.10, 0.13, 0.2, 0.2, 2.0)),
        (-0.68, (1.24, 0.15, 0.22, 0.27, 0.30, 0.35, 2.0)),
        (-0.50, (1.25, 0.175, 0.35, 0.32, 0.55, 0.40, 2.1)),   # high withers
        (-0.28, (1.21, 0.195, 0.29, 0.31, 0.35, 0.30, 2.2)),
        (-0.04, (1.18, 0.205, 0.26, 0.28, 0.25, 0.20, 2.2)),
        (0.20, (1.18, 0.195, 0.25, 0.25, 0.20, 0.15, 2.2)),
        (0.40, (1.21, 0.185, 0.24, 0.22, 0.15, 0.10, 2.3)),    # croup ~1.45
        (0.58, (1.20, 0.155, 0.19, 0.25, 0.25, 0.05, 2.1)),
        (0.68, (1.18, 0.08, 0.09, 0.15, 0.3, 0.1, 2.0)),
    ]
    muscles = [((0.07, -0.69, 1.12), (0.07, 0.07, 0.11)),
               ((0.15, 0.46, 1.17), (0.07, 0.18, 0.21))]
    neck_ctrl = [(0, -0.50, 1.32), (0, -0.67, 1.56), (0, -0.79, 1.82), (0, -0.86, 1.99)]
    neck_keys = [
        (0.0, (0.14, 0.24, 0.24, 0.35, 0.3, 2.0)),
        (0.40, (0.105, 0.17, 0.16, 0.40, 0.35, 2.0)),
        (0.75, (0.072, 0.115, 0.085, 0.40, 0.45, 2.0)),
        (1.0, (0.05, 0.075, 0.05, 0.4, 0.5, 2.0)),
    ]
    poll, pitch, head_len = (0, -0.90, 2.03), 47.0, 0.46
    head_keys = [
        (0.00, (0.00, 0.12, 0.08, 0.09, 0.40, 0.3, 2.0, 2.0)),
        (0.12, (-0.02, 0.16, 0.11, 0.18, 0.20, 0.2, 2.2, 2.6)),
        (0.28, (-0.05, 0.165, 0.13, 0.22, 0.05, 0.10, 2.3, 3.0)),
        (0.40, (-0.04, 0.145, 0.12, 0.17, 0.0, 0.25, 2.3, 3.0)),
        (0.55, (-0.03, 0.105, 0.10, 0.125, 0.10, 0.30, 2.2, 2.5)),
        (0.72, (-0.03, 0.088, 0.09, 0.105, 0.20, 0.30, 2.2, 2.3)),
        (0.86, (-0.035, 0.092, 0.085, 0.105, 0.25, 0.25, 2.2, 2.3)),
        (0.95, (-0.04, 0.092, 0.08, 0.10, 0.20, 0.25, 2.3, 2.3)),
        (1.00, (-0.045, 0.068, 0.06, 0.075, 0.2, 0.2, 2.0, 2.0)),
    ]
    eye = (0.34, 0.05, 0.024, 0.22, 0.10)
    cheek = (0.30, 0.13, -0.10, (0.03, 0.13, 0.09))
    mouth = (0.80, 1.0, -0.09)
    lips = (0.93, -0.11, (0.06, 0.07, 0.04))
    alar = (0.92, 0.065, 0.03, (0.03, 0.045, 0.035))
    nostril_at = (0.94, 0.02, (0.6, 0.35))
    # very large, broad ears held out to the sides
    ears = dict(t=0.06, s=0.10, u=0.06, length=0.38, width=0.17, depth=0.08, tip=0.12,
                up=(0.8, 0.45, 0.45), fwd=(0.2, -1, 0.2))   # very broad, round-tipped, held out and back
    front_x, hind_x = 0.11, 0.115
    front_pts = [(0.85, -0.56, 1.30), (1, -0.68, 1.15), (1, -0.56, 0.92), (1, -0.58, 0.52), (1, -0.585, 0.46),
                 (1, -0.59, 0.17), (1, -0.61, 0.11), (1, -0.635, 0.06)]
    front_rad = [(0.06, 0.10), (0.07, 0.09), (0.06, 0.075), (0.04, 0.048), (0.038, 0.046), (0.028, 0.036),
                 (0.032, 0.038), (0.030, 0.034)]
    hind_pts = [(0.85, 0.40, 1.30), (1, 0.33, 1.02), (1, 0.29, 0.88), (1, 0.55, 0.55), (1, 0.555, 0.48),
                (1, 0.535, 0.17), (1, 0.52, 0.11), (1, 0.495, 0.06)]
    hind_rad = [(0.10, 0.15), (0.09, 0.12), (0.07, 0.09), (0.04, 0.06), (0.034, 0.05), (0.028, 0.036),
                (0.032, 0.038), (0.030, 0.034)]
    shoulder_y, hip_y, pivot_z = -0.62, 0.42, (1.2, 1.2)
    hoof = (0.032, 0.042, 0.07)
    cloven = True
    hoof_col = (0.08, 0.07, 0.06)
    tail_pts = [(0, 0.67, 1.38), (0, 0.72, 1.28), (0, 0.75, 1.12), (0, 0.76, 0.98), (0, 0.76, 0.90)]
    tail_rad = [0.03, 0.025, 0.022, 0.035, 0.008]
    mane = None
    max_tris = 12000   # finer, so the haunch stripes stay crisp
    ossicones = True

    def pattern(self, p, n, c):
        t, s, u = self.head_coords(p)
        on_head = -0.1 < t < 1.1 and abs(s) < 0.35 and -0.5 < u < 0.3
        if on_head:
            # white cheeks, jaw and throat; greyish-brown forehead and nose; dark muzzle (museum mount photos)
            upper = nh.smoothstep(0.01, 0.08, u) * nh.smoothstep(0.08, 0.25, t)
            c = nh.lerp(FACE, GREYBROWN, max(upper, nh.smoothstep(0.22, 0.05, t) * 0.6))
            c = nh.lerp(c, MUZZLE, nh.smoothstep(0.78, 0.92, t))
            return c
        # cream throat running down the front of the neck
        if p.y < -0.6 and p.z > 1.72 and n.y < -0.3 and n.z < 0.2:
            c = nh.lerp(c, nh.lerp(FACE, BODY, 0.45), 0.6)
        # white lower legs with a dark band round the fetlock, and dark knees
        if p.z < 0.62:
            w = WHITE
            if 0.13 < p.z < 0.21:
                w = nh.lerp(WHITE, DARK, 0.8)
            front = p.y < 0
            if front and 0.46 < p.z < 0.56:
                w = nh.lerp(WHITE, DARK, 0.7)
            c = nh.lerp(c, w, nh.smoothstep(0.62, 0.52, p.z) if front else nh.smoothstep(0.62, 0.50, p.z))
        # bold white horizontal stripes over the haunches and thighs
        if p.y > 0.22 and 0.55 < p.z < 1.35:
            band = math.sin((p.z - 0.55) * 52.0 + 0.6 * math.sin(p.y * 9.0))
            k = nh.smoothstep(0.22, 0.34, p.y) * nh.smoothstep(1.35, 1.22, p.z)
            c = nh.lerp(c, WHITE, k * nh.smoothstep(0.05, 0.25, band))
        # and on the tops of the forelegs
        if p.y < -0.40 and 0.55 < p.z < 1.0 and abs(p.x) > 0.06:
            band = math.sin((p.z - 0.55) * 50.0)
            c = nh.lerp(c, WHITE, nh.smoothstep(1.0, 0.9, p.z) * nh.smoothstep(0.0, 0.25, band))
        return c

    def extra_crisp(self, mb, surf):
        if not self.ossicones:
            return
        H = self.head()
        for sx in (-1, 1):
            o = Vector(H.at(0.16, sx * 0.085, 0.10))
            q, nq = surf.near(o)
            d = (H.U * 0.1 - H.F * 0.9 + Vector((sx * 0.12, 0, 0))).normalized()   # short, swept back
            lu.ossicone(mb, q - Vector(nq) * 0.01, d, 0.085, 0.02, 0.011, CHESTNUT, knob=0.010, knob_col=(0.25, 0.22, 0.18))


if __name__ == "__main__":
    Okapi().run()
