"""
Procedural Dolichorhynchops osborni (Late Cretaceous polycotylid plesiosaur, Western Interior Seaway).

A 4.5-metre short-necked plesiosaur built for speed: a long, slender, gharial-like snout full
of needle teeth on a short neck, a compact teardrop body, four long, narrow, wing-like
flippers and a short tail with a small fin. Dark blue-grey above, a pale belly and light
speckles on the back.
Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/dolichorhynchops_osborni.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Dolichorhynchops.fbx
"""

import math
import sys
from pathlib import Path

import bmesh

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_cre_core as cc  # noqa: E402
import nh_cre_tetrapod as tp  # noqa: E402
import nh_cre_marine as mr  # noqa: E402

BACK = (0.18, 0.24, 0.32)
FLANK = (0.36, 0.42, 0.50)
BELLY = (0.90, 0.90, 0.88)


def extra(co, n, c):
    return nh.lerp(c, (0.70, 0.74, 0.78), 0.35 * cc.spots(co, 45.0, 0.08) * nh.smoothstep(0.3, 0.8, n.z))


def _naca(x, th):
    return 5 * th * (0.2969 * math.sqrt(x) - 0.1260 * x - 0.3516 * x * x + 0.2843 * x ** 3 - 0.1036 * x ** 4)


def _catmull(pts, per):
    out = []
    n = len(pts)
    for i in range(n - 1):
        p0, p1, p2, p3 = pts[max(0, i - 1)], pts[i], pts[i + 1], pts[min(n - 1, i + 2)]
        for k in range(per):
            t = k / per
            out.append(tuple(0.5 * ((2 * b) + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t * t
                                    + (-a + 3 * b - 3 * c + d) * t ** 3) for a, b, c, d in zip(p0, p1, p2, p3)))
    out.append(tuple(pts[-1]))
    return out


def foil_flipper(spec, sx, n_chord=10, per=3):
    """Aerofoil-section flipper loft (sea-turtle style). spec rows: (x, y of the leading edge, z,
    chord, thickness ratio); the chord runs back (+Y) and slightly outward. Each section has a
    thick rounded leading edge tapering to a thin trailing edge; the last row (chord 0) closes
    the rounded tip."""
    rows = _catmull([r for r in spec[:-1]], per) + [spec[-1]]
    xs = [(1 - math.cos(math.pi * i / n_chord)) / 2 for i in range(n_chord + 1)]
    bm = bmesh.new()
    rings = []
    for x, y, z, c, th in rows:
        le = Vector((sx * x, y, z))
        if c < 1e-4:
            rings.append([bm.verts.new(le + Vector((0, 0.01, 0)))])
            continue
        ch = Vector((sx * 0.12, 1.0, 0.0)).normalized() * c
        nrm = Vector((0, 0, 1))
        top = [le + ch * u + nrm * max(_naca(u, th) * c, 0.0015) for u in xs]
        bot = [le + ch * u - nrm * max(_naca(u, th) * c, 0.0015) for u in xs]
        rings.append([bm.verts.new(p) for p in top + list(reversed(bot[1:-1]))])
    for a, b in zip(rings, rings[1:]):
        if len(b) == 1:
            for i in range(len(a)):
                bm.faces.new([a[i], a[(i + 1) % len(a)], b[0]])
        else:
            for i in range(len(a)):
                bm.faces.new([a[i], a[(i + 1) % len(a)], b[(i + 1) % len(b)], b[i]])
    bm.faces.new(list(reversed(rings[0])))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


# long, elliptic, wing-like flippers (polycotylid): root chord ~0.08 of the length, widest a
# third out, the tip swept back; span ~0.36 of the body length each (mounts AMNH 5834, Vienna)
FORE = [  # (x, y_le, z, chord, thickness ratio)
    (0.09, -0.17, -0.05, 0.115, 0.28),
    (0.17, -0.178, -0.06, 0.125, 0.22),
    (0.26, -0.163, -0.07, 0.12, 0.18),
    (0.345, -0.13, -0.075, 0.10, 0.15),
    (0.42, -0.085, -0.08, 0.078, 0.13),
    (0.485, -0.035, -0.08, 0.055, 0.13),
    (0.53, 0.01, -0.08, 0.033, 0.13),
    (0.553, 0.04, -0.08, 0.015, 0.13),
    (0.56, 0.052, -0.08, 0.0, 0.13),
]
HIND = [(x * 1.02, y + 0.33, z + 0.005, c * 1.05, t) for x, y, z, c, t in FORE]


def make():
    axis = [(0.62, 0.0, 0.0, 0.0), (0.56, 0.0, 0.015, 0.02), (0.44, 0.0, 0.05, 0.05),
            (0.25, 0.0, 0.12, 0.09), (0.05, 0.0, 0.15, 0.11), (-0.15, 0.0, 0.13, 0.10),
            (-0.30, 0.01, 0.08, 0.07), (-0.40, 0.02, 0.055, 0.05), (-0.48, 0.025, 0.045, 0.042),
            (-0.55, 0.02, 0.03, 0.028), (-0.63, 0.012, 0.017, 0.017), (-0.72, 0.005, 0.011, 0.011),
            (-0.755, 0.004, 0.0, 0.0)]
    jaw = [(-0.52, -0.012, 0.03, 0.012), (-0.61, -0.008, 0.015, 0.007), (-0.71, -0.003, 0.009, 0.005),
           (-0.745, -0.002, 0.0, 0.0)]
    s = tp.Spec(name="Dolichorhynchops", axis=axis, paint=mr.fish_paint(BACK, FLANK, BELLY, extra=extra, mottle=0.06),
                jaw=jaw, hinge=(-0.51, 0.0), jaw_open=10, pivot="centre",
                eye=(0.035, -0.53, 0.04, 0.012), eye_col=(0.8, 0.6, 0.2),
                disp=cc.scales_disp(0.001, 50.0), voxel=0.008, max_tris=11000)
    s.limbs = []   # flippers are aerofoil lofts added in crisp

    def crisp(mb, s):
        mr.fin(mb, [(0, 0.52, 0.01), (0, 0.62, 0.0)], [(0, 0.58, 0.07), (0, 0.66, 0.0)], BACK)
        up = [(sx * 0.012, -0.57 - 0.017 * k, -0.005) for k in range(10) for sx in (1, -1)]
        cc.teeth_row(mb, up, 0.014, 0.0025, down=True)
        lo = [(sx * 0.010, -0.578 - 0.017 * k, -0.006) for k in range(9) for sx in (1, -1)]
        cc.teeth_row(mb, lo, 0.012, 0.0025, down=False, rot=s._jaw_rot)
        paint = mr.fish_paint(BACK, FLANK, BELLY, extra=extra, mottle=0.06)
        for sx in (1, -1):
            mb.add(foil_flipper(FORE, sx), paint)
            mb.add(foil_flipper(HIND, sx), paint)
    s.crisp = crisp
    return s


if __name__ == "__main__":
    mr.run(make, "Dolichorhynchops")
