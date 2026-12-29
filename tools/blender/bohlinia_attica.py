"""
Procedural Bohlinia attica (late Miocene, ~9-7 Ma, Pikermi in Greece, Turkey),
a giraffine as tall as the living giraffe, for map colonies.

Lofted from measured cross-sections with nh_loft_ungulate.py, at giraffe
proportions (Bohlinia is known from limbs and neck vertebrae that are as long
as, or longer than, the giraffe's): a short body sloping steeply from high
withers (~3 m) to the croup, very long slim legs with long cannons, a ~2 m neck
with a short stiff mane, a long tapering head with big lateral eyes, large
ears and a pair of long, simple, skin-covered ossicones swept back with dark
hairy tips, cloven hooves and a long tail with a dark tuft. The coat is
inferred from the giraffe: chestnut patches separated by a pale network,
paler legs. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/bohlinia_attica.py -- [--render out.png]

Output: Assets/Resources/Models/Species/BohliniaAttica.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_loft_ungulate as lu  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

PALE = (0.88, 0.80, 0.64)
PATCH = (0.56, 0.33, 0.17)
DARK = (0.22, 0.14, 0.09)


class Bohlinia(lu.Ungulate):
    name = "BohliniaAttica"
    coat, dark, pale = PATCH, (0.40, 0.24, 0.13), PALE
    mane_col, legs_col, muzzle_col = (0.30, 0.18, 0.10), PALE, (0.30, 0.22, 0.17)
    ear_tip_col = (0.30, 0.20, 0.13)
    countershade, grain = 0.25, 0.05
    leg_dark_z = None
    dorsal_stripe = 0.0
    muzzle_t = (0.86, 0.98)

    # metres: withers 3.0, croup ~2.6, elbow ~1.85 (giraffe proportions)
    trunk_keys = [
        (-1.00, (2.46, 0.16, 0.18, 0.22, 0.2, 0.2, 2.0)),
        (-0.90, (2.48, 0.26, 0.33, 0.40, 0.30, 0.35, 2.0)),
        (-0.70, (2.50, 0.30, 0.50, 0.48, 0.55, 0.40, 2.1)),   # high withers over a deep, narrow chest
        (-0.40, (2.40, 0.32, 0.42, 0.45, 0.40, 0.30, 2.2)),
        (-0.05, (2.30, 0.33, 0.36, 0.42, 0.30, 0.20, 2.2)),
        (0.25, (2.28, 0.31, 0.33, 0.36, 0.20, 0.15, 2.2)),
        (0.50, (2.30, 0.29, 0.30, 0.30, 0.15, 0.10, 2.3)),    # croup ~2.6
        (0.72, (2.28, 0.24, 0.24, 0.34, 0.25, 0.05, 2.1)),
        (0.85, (2.25, 0.12, 0.12, 0.20, 0.3, 0.1, 2.0)),
    ]
    muscles = [((0.12, -0.92, 2.25), (0.12, 0.12, 0.20)),
               ((0.24, 0.58, 2.28), (0.11, 0.28, 0.34))]
    neck_ctrl = [(0, -0.72, 2.55), (0, -1.15, 3.15), (0, -1.55, 3.80), (0, -1.80, 4.25)]
    neck_keys = [
        (0.0, (0.26, 0.40, 0.42, 0.35, 0.3, 2.0)),
        (0.35, (0.17, 0.23, 0.23, 0.40, 0.35, 2.0)),
        (0.75, (0.12, 0.15, 0.13, 0.40, 0.45, 2.0)),
        (1.0, (0.085, 0.11, 0.08, 0.4, 0.5, 2.0)),
    ]
    poll, pitch, head_len = (0, -1.86, 4.30), 62.0, 0.66
    head_keys = [
        (0.00, (0.00, 0.12, 0.08, 0.09, 0.40, 0.3, 2.0, 2.0)),
        (0.12, (-0.02, 0.15, 0.11, 0.17, 0.20, 0.2, 2.2, 2.6)),
        (0.28, (-0.04, 0.155, 0.13, 0.20, 0.05, 0.10, 2.3, 3.0)),
        (0.40, (-0.04, 0.14, 0.12, 0.16, 0.0, 0.25, 2.3, 3.0)),
        (0.55, (-0.03, 0.10, 0.10, 0.12, 0.10, 0.30, 2.2, 2.5)),
        (0.72, (-0.03, 0.085, 0.09, 0.10, 0.20, 0.30, 2.2, 2.3)),
        (0.86, (-0.035, 0.09, 0.085, 0.10, 0.25, 0.25, 2.2, 2.3)),
        (0.95, (-0.04, 0.09, 0.08, 0.095, 0.20, 0.25, 2.3, 2.3)),
        (1.00, (-0.045, 0.066, 0.06, 0.072, 0.2, 0.2, 2.0, 2.0)),
    ]
    eye = (0.36, 0.05, 0.034, 0.22, 0.10)
    cheek = (0.30, 0.12, -0.10, (0.03, 0.13, 0.08))
    mouth = (0.80, 1.0, -0.09)
    lips = (0.93, -0.11, (0.06, 0.07, 0.04))
    alar = (0.92, 0.062, 0.03, (0.03, 0.045, 0.035))
    nostril_at = (0.94, 0.02, (0.6, 0.35))
    ears = dict(t=0.07, s=0.10, u=0.06, length=0.26, width=0.10, depth=0.06, tip=0.4,
                up=(0.85, 0.25, 0.45), fwd=(0.25, -1, 0.15))
    front_x, hind_x = 0.18, 0.19
    front_pts = [(0.85, -0.75, 2.50), (1, -0.92, 2.25), (1, -0.78, 1.85), (1, -0.80, 1.05), (1, -0.805, 0.95),
                 (1, -0.81, 0.25), (1, -0.84, 0.15), (1, -0.87, 0.08)]
    front_rad = [(0.10, 0.16), (0.11, 0.14), (0.10, 0.12), (0.065, 0.08), (0.06, 0.075), (0.045, 0.058),
                 (0.05, 0.06), (0.048, 0.055)]
    hind_pts = [(0.85, 0.55, 2.35), (1, 0.45, 1.85), (1, 0.40, 1.62), (1, 0.78, 1.00), (1, 0.785, 0.90),
                (1, 0.76, 0.25), (1, 0.74, 0.15), (1, 0.71, 0.08)]
    hind_rad = [(0.16, 0.24), (0.14, 0.19), (0.11, 0.14), (0.065, 0.09), (0.055, 0.08), (0.045, 0.058),
                (0.05, 0.06), (0.048, 0.055)]
    shoulder_y, hip_y, pivot_z = -0.85, 0.55, (2.3, 2.2)
    swings = (7.0, -5.0, -5.0, 6.0)
    hoof = (0.05, 0.068, 0.11)
    cloven = True
    hoof_col = (0.10, 0.08, 0.07)
    tail_pts = [(0, 0.84, 2.42), (0, 0.92, 2.25), (0, 0.96, 1.95), (0, 0.97, 1.62), (0, 0.97, 1.45)]
    tail_rad = [0.045, 0.035, 0.028, 0.05, 0.012]
    mane = (lambda t: 0.06 + 0.02 * (1 - t), 0.05, (0.22, 0.14, 0.09))
    voxel, max_tris = 0.016, 11000

    def pattern(self, p, n, c):
        t, s, u = self.head_coords(p)
        if -0.1 < t < 1.1 and abs(s) < 0.4 and -0.5 < u < 0.4:
            return nh.lerp(nh.lerp(PALE, PATCH, 0.35), self.muzzle_col, nh.smoothstep(0.86, 0.98, t))
        if p.z < 1.0 or (p.y > 0.8 and abs(p.x) < 0.06):   # pale lower legs; tail
            if p.y > 0.8 and p.z < 1.7 and abs(p.x) < 0.06:
                return DARK
            return nh.lerp(PALE, c, 0.15)
        # giraffe-like chestnut patches in a pale network (inferred)
        d = noise.voronoi(Vector(p) * 3.3)[0]
        edge = d[1] - d[0]
        k = nh.smoothstep(0.04, 0.085, edge) * nh.smoothstep(0.85, 1.25, p.z)
        base = nh.lerp(PALE, PATCH, k)
        return lu.shade(p, n, base, (0.40, 0.24, 0.13), PALE, k=0.2, grain=0.04)

    def extra_crisp(self, mb, surf):
        H = self.head()
        for sx in (-1, 1):
            o = Vector(H.at(0.20, sx * 0.08, 0.10))
            q, nq = surf.near(o)
            d = (H.U * 0.1 - H.F * 0.9 + Vector((sx * 0.18, 0, 0))).normalized()   # tilted back
            lu.ossicone(mb, q - Vector(nq) * 0.015, d, 0.26, 0.034, 0.018, nh.lerp(PATCH, PALE, 0.2), knob=0.024,
                        knob_col=DARK, bend=(0, 0.1, 0.1))


if __name__ == "__main__":
    Bohlinia().run()
