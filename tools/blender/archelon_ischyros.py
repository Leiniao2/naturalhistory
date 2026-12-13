"""
Procedural Archelon ischyros (Late Cretaceous protostegid sea turtle, South Dakota).

The largest turtle known, about 4-4.6 metres long: a broad, low carapace that was not solid
bone but a frame of ribs covered by leathery skin (like today's leatherback), with low
ridges running along it, a big head with a strongly hooked beak, and huge front flippers
spanning some 4 metres. Dark slate-brown shell with paler ridges, grey skin with pale spots,
cream beak and underside. Pivot at the body centre, faces -Y.

Usage:
  blender --background --python tools/blender/archelon_ischyros.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Archelon.fbx
"""

import math
import sys

import bmesh
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_cre_core as cc  # noqa: E402
import nh_cre_tetrapod as tp  # noqa: E402
import nh_cre_marine as mr  # noqa: E402

SHELL = (0.20, 0.20, 0.18)
RIDGE = (0.50, 0.48, 0.42)
SKIN = (0.36, 0.38, 0.38)
BELLY = (0.84, 0.80, 0.70)
BEAK = (0.80, 0.74, 0.58)


def paint(co, n):
    on_shell = co.z > 0.02 and abs(co.x) < 0.42 and -0.48 < co.y < 0.5
    if on_shell and n.z > 0.2:
        c = SHELL
        for rx in (0.0, 0.14, 0.28):
            c = nh.lerp(c, RIDGE, 0.7 * (1 - nh.smoothstep(0.008, 0.025, abs(abs(co.x) - rx))))
        return cc.mottle(c, co, 0.1)
    c = cc.countershade(n, BELLY, SKIN, SKIN)
    c = nh.lerp(c, (0.70, 0.70, 0.66), 0.5 * cc.spots(co, 22.0, 0.15) * nh.smoothstep(0.0, 0.5, n.z))
    return cc.mottle(c, co, 0.08)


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


# fore flipper (right side): long swept ellipse, widest ~1/4 out, the tip swept back
FORE = [  # (x, y_le, z, chord, thickness ratio); span tip-to-tip ~0.95 of the length
    # (4.0 m flipper span on a 4.6 m animal, Wieland 1896 / Wikipedia)
    (0.22, -0.37, -0.01, 0.17, 0.30),
    (0.30, -0.39, -0.01, 0.195, 0.24),
    (0.39, -0.385, -0.005, 0.195, 0.19),
    (0.48, -0.35, 0.0, 0.175, 0.16),
    (0.57, -0.30, 0.0, 0.145, 0.14),
    (0.645, -0.24, 0.0, 0.10, 0.13),
    (0.70, -0.185, 0.0, 0.062, 0.13),
    (0.725, -0.15, 0.0, 0.032, 0.13),
    (0.735, -0.13, 0.0, 0.0, 0.13),
]
# hind flipper: a short, broad rounded paddle trailing back and out
HIND = [
    (0.200, 0.340, -0.02, 0.105, 0.3),
    (0.272, 0.362, -0.025, 0.143, 0.22),
    (0.344, 0.393, -0.03, 0.150, 0.17),
    (0.402, 0.430, -0.03, 0.128, 0.15),
    (0.445, 0.475, -0.03, 0.083, 0.15),
    (0.466, 0.513, -0.03, 0.000, 0.15),
]


def make():
    # big deep head (skull ~1 m of 4.6 m) with a strongly hooked beak
    axis = [(0.62, -0.02, 0.0, 0.0), (0.56, -0.02, 0.03, 0.025), (0.45, -0.01, 0.09, 0.05),
            (0.2, 0.0, 0.18, 0.08), (-0.1, 0.0, 0.18, 0.08), (-0.38, 0.0, 0.10, 0.065),
            (-0.48, 0.005, 0.078, 0.065), (-0.57, 0.02, 0.088, 0.088), (-0.67, 0.025, 0.08, 0.092),
            (-0.77, 0.01, 0.06, 0.075), (-0.84, -0.01, 0.034, 0.05), (-0.87, -0.03, 0.0, 0.0)]
    s = tp.Spec(name="Archelon", axis=axis, paint=paint, pivot="centre",
                eye=(0.07, -0.72, 0.05, 0.015), eye_col=(0.1, 0.08, 0.05),
                disp=cc.scales_disp(0.001, 40.0), voxel=0.012, max_tris=11000)
    # carapace: broad low dome with three keels
    s.blobs.append(((0, 0.03, 0.03), (0.42, 0.50, 0.12), False))
    for rx in (0.0, 0.14, 0.28):
        s.tubes.append(([(rx, -0.40, 0.08), (rx, 0.0, 0.15 - rx * 0.25), (rx, 0.42, 0.06)], [0.018, 0.022, 0.01], rx > 0))
    s.blobs.append(((0, 0.0, -0.03), (0.38, 0.45, 0.07), False))   # plastron
    s.limbs = []   # flippers are aerofoil lofts added in crisp

    def crisp(mb, s):
        # hooked beak
        mb.add(cc.curved_cone((0, -0.80, -0.005), (0, -0.88, -0.035), (0, -0.885, -0.095), 0.035, sides=10), BEAK)
        for sx in (1, -1):
            mb.add(foil_flipper(FORE, sx), paint)
            mb.add(foil_flipper(HIND, sx), paint)
    s.crisp = crisp
    return s


if __name__ == "__main__":
    mr.run(make, "Archelon")
