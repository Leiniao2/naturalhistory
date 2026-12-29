"""
Procedural Prolibytherium magnieri (late early Miocene, Burdigalian ~16.9-16
Ma; Libya, Egypt, Pakistan), a giraffoid of the family Prolibytheriidae with
the most extreme ossicones of any ruminant, for map colonies.

An okapi- or deer-like browser about 1.8 m long, lofted with
nh_loft_ungulate.py on the okapi's body plan (legs a little shorter, neck
moderate). Males carry a pair of huge, flat, leaf-shaped ossicones up to ~35 cm
across, flaring out sideways over the eyes like a pair of wings; females
(--female, ProlibytheriumMagnieriFemale) have slender, forked, horn-like
ossicones instead. Cloven hooves, a short tail. Coat inferred: warm brown with
a paler belly and darker legs. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/prolibytherium_magnieri.py -- [--female] [--render out.png]

Output: Assets/Resources/Models/Species/ProlibytheriumMagnieri.fbx (male) or ...Female.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_loft_ungulate as lu  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

FEMALE = "--female" in sys.argv
COAT = (0.55, 0.40, 0.25)
GREY = (0.52, 0.49, 0.45)     # grey head and ossicones (restoration)
OSS_RIM = (0.36, 0.33, 0.30)
WHITE = (0.90, 0.88, 0.84)
TAN = (0.74, 0.57, 0.33)


class Prolibytherium(lu.Ungulate):
    name = "ProlibytheriumMagnieriFemale" if FEMALE else "ProlibytheriumMagnieri"
    coat, dark, pale = COAT, (0.33, 0.23, 0.14), (0.84, 0.76, 0.62)
    mane_col, legs_col, muzzle_col = (0.08, 0.07, 0.06), TAN, (0.12, 0.10, 0.09)
    ear_tip_col = (0.28, 0.19, 0.12)
    countershade, grain = 0.6, 0.10
    leg_dark_z = None
    dorsal_stripe = 0.2
    muzzle_t = None

    # metres before the leg warp (okapi-like frame, legs shortened to a deer / okapi build)
    trunk_keys = [
        (-0.76, (1.24, 0.09, 0.10, 0.13, 0.2, 0.2, 2.0)),
        (-0.68, (1.24, 0.15, 0.22, 0.27, 0.30, 0.35, 2.0)),
        (-0.50, (1.25, 0.175, 0.31, 0.32, 0.50, 0.40, 2.1)),   # withers a little above the croup
        (-0.28, (1.21, 0.195, 0.29, 0.31, 0.35, 0.30, 2.2)),
        (-0.04, (1.18, 0.205, 0.26, 0.28, 0.25, 0.20, 2.2)),
        (0.20, (1.18, 0.195, 0.25, 0.25, 0.20, 0.15, 2.2)),
        (0.40, (1.21, 0.185, 0.24, 0.22, 0.15, 0.10, 2.3)),    # croup ~1.45
        (0.58, (1.20, 0.155, 0.19, 0.25, 0.25, 0.05, 2.1)),
        (0.68, (1.18, 0.08, 0.09, 0.15, 0.3, 0.1, 2.0)),
    ]
    muscles = [((0.07, -0.69, 1.12), (0.07, 0.07, 0.11)),
               ((0.15, 0.46, 1.17), (0.07, 0.18, 0.21))]
    neck_ctrl = [(0, -0.50, 1.32), (0, -0.66, 1.47), (0, -0.80, 1.62), (0, -0.89, 1.72)]   # shorter, thicker neck (restoration)
    neck_keys = [
        (0.0, (0.14, 0.24, 0.24, 0.35, 0.3, 2.0)),
        (0.40, (0.12, 0.19, 0.18, 0.40, 0.35, 2.0)),
        (0.75, (0.085, 0.135, 0.10, 0.40, 0.45, 2.0)),
        (1.0, (0.05, 0.075, 0.05, 0.4, 0.5, 2.0)),
    ]
    poll, pitch, head_len = (0, -0.94, 1.76), 55.0, 0.42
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
    ears = dict(t=0.05, s=0.09, u=0.05, length=0.28, width=0.11, depth=0.07, tip=0.3,
                up=(0.75, 0.45, 0.45), fwd=(0.25, -1, 0.15))   # under and behind the ossicones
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
    tail_pts = [(0, 0.67, 1.38), (0, 0.73, 1.26), (0, 0.76, 1.08), (0, 0.77, 0.94), (0, 0.77, 0.84)]   # long, black-tufted
    tail_rad = [0.028, 0.022, 0.018, 0.04, 0.01]
    mane = None
    max_tris = 10000
    lower = (0.22, 0.90)


    def pattern(self, p, n, c):
        t, sd, u = self.head_coords(p)
        if -0.1 < t < 1.1 and abs(sd) < 0.35 and -0.5 < u < 0.3:   # grey head, white cheeks, dark muzzle
            c = nh.lerp(GREY, WHITE, 0.8 * nh.smoothstep(-0.02, -0.10, u) * nh.smoothstep(0.15, 0.3, t) * nh.smoothstep(0.75, 0.6, t))
            return nh.lerp(c, (0.12, 0.10, 0.09), nh.smoothstep(0.82, 0.95, t))
        if p.z < 0.62:   # tan lower legs
            c = nh.lerp(c, TAN, nh.smoothstep(0.62, 0.48, p.z))
        if -0.40 < p.y < 0.36 and 0.75 < p.z < 1.22:   # big white belly / lower-flank patch
            c = nh.lerp(c, WHITE, nh.smoothstep(1.22, 1.12, p.z) * nh.smoothstep(0.36, 0.24, abs(p.y + 0.02)))
        if p.y > 0.45 and 0.75 < p.z < 1.25:   # pale stripes over the rump
            c = nh.lerp(c, WHITE, 0.6 * nh.smoothstep(0.3, 0.7, math.sin((p.z - 0.75) * 55.0)) * nh.smoothstep(0.45, 0.55, p.y))
        return c

    def extra_crisp(self, mb, surf):
        H = self.head()
        for sx in (-1, 1):
            o = Vector(H.at(0.22, sx * 0.10, 0.10))
            q, nq = surf.near(o)
            base = q - Vector(nq) * 0.01
            if FEMALE:
                # slender ossicones rising in a V, with a small forward fork near the tip (restoration)
                d = (Vector((sx * 0.45, 0, 0)) + Vector((0, 0.1, 0.9))).normalized()
                lu.ossicone(mb, base, d, 0.15, 0.017, 0.007, GREY, bend=(0, -0.2, 0))
                fork = base + d * 0.11
                lu.ossicone(mb, fork, (d + Vector((0, -0.9, -0.2))).normalized(), 0.045, 0.008, 0.003, GREY)
                continue
            # male: a huge flat pointed leaf rising up and out in a V, its broad face turned sideways
            # (Commons life restoration; ~35 cm across the pair)
            along = (Vector((sx * 0.42, 0.12, 0.9))).normalized()
            wdir = Vector((0, -1, 0)) - along * Vector((0, -1, 0)).dot(along)
            wdir.normalize()
            nrm = along.cross(wdir).normalized()
            stalk = base + along * 0.02
            mb.add(nh.tube([tuple(base - along * 0.01), tuple(stalk)], [0.028, 0.026], sides=12), GREY)
            L, frames, rings = 0.27, [], []
            for k in range(23):
                t = k / 22
                w = 0.014 + 0.085 * math.sin(math.pi * min(1.0, t ** 0.8)) ** 0.9 * (1 - t ** 3) + 0.002 * (1 - t)
                th = 0.008 * (1 - 0.7 * t) + 0.0015
                c = stalk + along * (L * t) + wdir * (0.015 - 0.05 * t * t) + Vector((sx * 0.06 * t * t, 0, 0))   # tips flare out
                frames.append((c, wdir, nrm))
                rings.append(lu.section(w, th, th, 0.0, 0.0, 2.0, 20))
            mb.add(lu.loft(frames, rings),
                   lambda co, n, c0=stalk: nh.lerp(GREY, OSS_RIM, nh.smoothstep(0.12, 0.27, (Vector(co) - c0).length)),
                   alpha=nh.IVORY_ALPHA)

if __name__ == "__main__":
    Prolibytherium().run()
