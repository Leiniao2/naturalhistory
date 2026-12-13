"""
Procedural Pteranodon longiceps (Late Cretaceous pteranodontid pterosaur, Western Interior
Seaway, North America), soaring.

A huge, toothless ocean-going pterosaur with a wingspan of about 6-7 metres: a long, pointed
beak, a tall backward-sweeping crest on the skull of the males, a short body with a stubby
tail, and long narrow wings of skin stretched from the enormous fourth finger to the ankles.
Pale grey-white head and body like a seabird, grey-brown wings with darker tips and trailing
edge, a red crest. Pivot at the body centre, faces -Y, wings spread.

Usage:
  blender --background --python tools/blender/pteranodon_longiceps.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Pteranodon.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh  # noqa: E402
from mathutils import Vector  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_cre_core as cc  # noqa: E402
import nh_cre_flier as fl  # noqa: E402

BODY = (0.86, 0.86, 0.84)
BACK = (0.58, 0.58, 0.58)
WING = (0.46, 0.40, 0.34)
WING_TIP = (0.16, 0.14, 0.13)
CREST = (0.78, 0.20, 0.10)
BEAK = (0.90, 0.78, 0.50)


def body_paint(co, n):
    c = cc.countershade(n, BODY, BODY, BACK)
    if co.y < -0.36:
        t = nh.smoothstep(-0.37, -0.68, co.y)
        c = nh.lerp(c, BEAK, t)
    return cc.mottle(c, co, 0.06)


def wing_col(co, n):
    x = abs(co.x)
    c = nh.lerp(WING, WING_TIP, nh.smoothstep(1.0, 1.55, x))
    if n.z < -0.3:
        c = nh.lerp(c, (0.80, 0.78, 0.74), 0.5)
    return cc.mottle(c, co, 0.08, 5.0)


def make():
    # proportions for a ~6.5 m male (Bennett 2001; Wikipedia): neck about as long as the torso
    # (~0.09 of the span), skull + crest ~0.2 of the span, tail ~3.5 % of the span
    axis = [(0.26, 0.0, 0.0, 0.0), (0.22, 0.0, 0.012, 0.012), (0.14, 0.0, 0.05, 0.045),
            (0.02, 0.0, 0.07, 0.06), (-0.08, 0.01, 0.06, 0.055), (-0.14, 0.03, 0.032, 0.032),
            (-0.22, 0.05, 0.025, 0.025), (-0.30, 0.062, 0.026, 0.028), (-0.345, 0.07, 0.032, 0.044),
            (-0.40, 0.066, 0.025, 0.033), (-0.60, 0.053, 0.013, 0.017), (-0.76, 0.047, 0.006, 0.008),
            (-0.86, 0.045, 0.0, 0.0)]
    f = fl.Flier(name="Pteranodon", axis=axis, paint=body_paint,
                 eye=(0.024, -0.355, 0.085, 0.009), eye_col=(0.05, 0.04, 0.03))
    f.blobs.append(((0.06, -0.06, 0.02), (0.05, 0.05, 0.035), True))      # shoulder muscles
    # long, narrow soaring wing: leading edge forward to the wrist, the wing finger sweeping back
    # to a pointed tip; the membrane runs back to the ankles (broader inner chord)
    lead = [(0.05, -0.06, 0.02), (0.35, -0.11, 0.06), (0.58, -0.07, 0.07), (1.0, 0.01, 0.10),
            (1.35, 0.08, 0.13), (1.6, 0.16, 0.16)]
    trail = [(0.06, 0.22, 0.0), (0.30, 0.24, 0.03), (0.58, 0.19, 0.05), (1.0, 0.14, 0.09),
             (1.35, 0.15, 0.13), (1.6, 0.165, 0.16)]
    wing = fl.Wing(lead, trail, wing_col, thickness=0.014, nv=8, billow=0.015,
                   bone=((0.40, 0.36, 0.32), 0.022))
    # legs trailing behind, the membrane reaching the ankles
    f.tubes.append(([(0.05, 0.10, -0.01), (0.07, 0.20, -0.01), (0.07, 0.30, -0.01)], [0.02, 0.012, 0.008], True))

    def crisp(mb, f):
        # wings added here, not through f.wings: the top sheet is forced to face up (recalc can
        # turn this thin shell inside out) and flat-shaded so the bake displacement (~0.016, more
        # than half the membrane thickness) skips it (as in Quetzalcoatlus / Tropeognathus)
        for sx in (1, -1):
            ld = cc.polyline([(sx * p[0], p[1], p[2]) for p in wing.lead], wing.n)
            tr = cc.polyline([(sx * p[0], p[1], p[2]) for p in wing.trail], wing.n)
            bm = cc.membrane(ld, tr, nv=wing.nv, thickness=wing.thickness, billow=wing.billow)
            bm.normal_update()
            # outward-facing check by signed volume (a plain sum of normal.z is ~0 for a thin
            # two-sided sheet and picks a random sign): negative volume = inside out
            if sum(fc.calc_center_median().dot(fc.normal) * fc.calc_area() for fc in bm.faces) < 0:
                bmesh.ops.reverse_faces(bm, faces=list(bm.faces))
            mb.add(bm, wing.color, smooth=False)
            col, r = wing.bone
            pts = cc.polyline([(sx * p[0], p[1], p[2]) for p in wing.lead], 16)
            radii = [r * (1 - 0.8 * i / 15) for i in range(16)]
            radii[-1] = 0.0
            mb.add(nh.tube(pts, radii, sides=7), col)
        # P. longiceps male crest: long, blade-like, sweeping back and up well behind the skull
        # a long, narrow blade continuing the skull roof backward (skull + crest ~1.6x the neck +
        # torso, Abel 1919 skeleton / Bennett 2001)
        ys = (-0.38, -0.33, -0.27, -0.21, -0.15, -0.09, -0.06)
        lo = (0.098, 0.102, 0.112, 0.124, 0.137, 0.150, 0.157)
        hi = (0.112, 0.140, 0.158, 0.166, 0.168, 0.164, 0.159)
        crest = [((0, y, a), (0, y, b)) for y, a, b in zip(ys, lo, hi)]
        mb.add(cc.ribbon(crest, 0.012, normal_hint=Vector((1, 0, 0))), CREST)
    f.crisp = crisp
    return f


if __name__ == "__main__":
    fl.run(make, "Pteranodon")
