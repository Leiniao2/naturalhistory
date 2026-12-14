"""
Procedural Striatolamia macrota (Paleocene-Eocene sand tiger shark, worldwide warm seas) for
map colonies. A lamniform shark of about 3 m, a relative of today's sand tiger: a bulky body
with a pointed, conical snout, a jaw bristling with long, slender, finely striated teeth that
stick out even when the mouth is shut, two dorsal fins of similar size set well back, and an
asymmetric tail with a long upper lobe and a short lower one. Grey-brown back with scattered
darker spots, pale belly.
Faces -Y, pivot at the body centre (Swim).

Usage:
  blender --background --python tools/blender/striatolamia_macrota.py -- [--render out.png]

Output: Assets/Resources/Models/Species/StriatolamiaMacrota.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_cre_core as cc  # noqa: E402
import nh_cre_tetrapod as tp  # noqa: E402
import nh_cre_marine as mr  # noqa: E402
import bmesh  # noqa: E402

BACK = (0.32, 0.29, 0.24)
FLANK = (0.50, 0.47, 0.41)
BELLY = (0.90, 0.88, 0.83)
FIN = (0.30, 0.27, 0.23)
SPOT = (0.20, 0.17, 0.14)


def paint(co, n):
    c = nh.lerp(BELLY, FLANK, nh.smoothstep(-0.55, -0.1, n.z))
    c = nh.lerp(c, BACK, nh.smoothstep(0.2, 0.8, n.z))
    if n.z > -0.2 and co.y > -0.55 and cc.spots(co, 30.0, 0.3) > 0.5:
        c = nh.lerp(c, SPOT, 0.75)
    return cc.mottle(c, co, 0.05)


def _bez(a, b, c, u):
    return a * (1 - u) ** 2 + b * 2 * u * (1 - u) + c * u * u


def foil_fin(mb, root_le, root_te, tip, le_bow, te_bow, thick_dir, color, thick=0.13, span_n=12, chord_n=9,
             tip_round=0.5):
    """Swept aerofoil fin (species-local). The leading edge runs root_le -> tip bowed by le_bow, the
    trailing edge root_te -> tip bowed by te_bow (concave for a falcate shark fin). Each spanwise
    section is a NACA-00xx profile (round, thick leading edge, thin trailing edge) whose chord
    narrows to a rounded tip."""
    rl, rt, tp_ = Vector(root_le), Vector(root_te), Vector(tip)
    cl = (rl + tp_) * 0.5 + Vector(le_bow)
    ct = (rt + tp_) * 0.5 + Vector(te_bow)
    td = Vector(thick_dir).normalized()
    bm = bmesh.new()
    rings = []
    xs = [(1 - math.cos(math.pi * k / chord_n)) / 2 for k in range(chord_n + 1)]
    for i in range(span_n + 1):
        s = i / span_n
        le = _bez(rl, cl, tp_, s)
        te = _bez(rt, ct, tp_, s)
        # rounded tip: pull the trailing edge toward the leading edge over the last tip_round of span
        if s > 1 - tip_round:
            f = (s - (1 - tip_round)) / tip_round
            k = 1 - math.sqrt(max(0.0, 1 - f * f))
            te = te.lerp(le, k * 0.85)
        chord = (te - le).length
        if i == span_n:
            chord = max(chord, 1e-4)
        ring = []
        pts = []
        for x in xs:
            yt = 5 * thick * (0.2969 * math.sqrt(x) - 0.126 * x - 0.3516 * x ** 2 + 0.2843 * x ** 3 - 0.1036 * x ** 4)
            pts.append((x, yt * chord))
        for x, h in pts:                                   # upper surface LE -> TE
            ring.append(bm.verts.new(le.lerp(te, x) + td * max(h, 0.0006)))
        for x, h in reversed(pts[1:-1]):                   # lower surface TE -> LE
            ring.append(bm.verts.new(le.lerp(te, x) - td * max(h, 0.0006)))
        rings.append(ring)
    n = len(rings[0])
    for a, b in zip(rings, rings[1:]):
        for k in range(n):
            j = (k + 1) % n
            bm.faces.new([a[k], a[j], b[j], b[k]])
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mb.add(bm, color)


def make():
    # bulky, deep-bellied body with a conical snout
    axis = [(0.80, 0.02, 0.0, 0.0), (0.72, 0.02, 0.02, 0.026), (0.52, 0.01, 0.055, 0.07),
            (0.22, 0.0, 0.12, 0.14), (-0.08, -0.01, 0.15, 0.165), (-0.36, 0.0, 0.13, 0.14),
            (-0.58, 0.01, 0.085, 0.085), (-0.74, 0.02, 0.045, 0.04), (-0.86, 0.03, 0.0, 0.0)]
    jaw = [(-0.50, -0.075, 0.08, 0.022), (-0.62, -0.07, 0.06, 0.018), (-0.71, -0.06, 0.0, 0.0)]
    s = tp.Spec(name="StriatolamiaMacrota", axis=axis, paint=paint, power=2.0, jaw=jaw, hinge=(-0.50, -0.055),
                jaw_open=18, pivot="centre", eye=(0.056, -0.67, 0.035, 0.014), eye_col=(0.03, 0.03, 0.03),
                voxel=0.01, max_tris=10000)

    def crisp(mb, s):
        X, Z = (1, 0, 0), (0, 0, 1)
        # heterocercal tail: long upper lobe continuing the body axis upward, short lower lobe
        foil_fin(mb, (0, 0.6, 0.05), (0, 0.80, 0.0), (0, 1.08, 0.25), (0, -0.02, 0.02), (0, 0.06, -0.06), X, FIN,
                 thick=0.12, tip_round=0.2)
        foil_fin(mb, (0, 0.70, -0.025), (0, 0.80, 0.0), (0, 0.88, -0.15), (0, -0.01, -0.005), (0, 0.02, 0.02), X, FIN,
                 thick=0.12)
        # two dorsals of similar size, the first set well back (sand tiger); anal fin like the 2nd dorsal
        foil_fin(mb, (0, -0.03, 0.12), (0, 0.18, 0.1), (0, 0.15, 0.33), (0, 0.0, 0.0), (0, -0.03, -0.02), X, FIN)
        foil_fin(mb, (0, 0.33, 0.065), (0, 0.5, 0.045), (0, 0.47, 0.24), (0, 0.0, 0.0), (0, -0.025, -0.015), X, FIN)
        foil_fin(mb, (0, 0.35, -0.065), (0, 0.5, -0.045), (0, 0.48, -0.2), (0, 0.0, 0.0), (0, -0.02, 0.01), X, FIN)
        for sx in (1, -1):
            # pectorals: broad, swept back and down, rounded tips
            foil_fin(mb, (sx * 0.1, -0.37, -0.08), (sx * 0.1, -0.15, -0.09), (sx * 0.33, -0.08, -0.22),
                     (sx * -0.01, -0.04, 0.01), (sx * -0.03, 0.01, 0.02), (0, -0.25, 1), FIN, thick=0.12)
            # pelvics
            foil_fin(mb, (sx * 0.07, 0.13, -0.11), (sx * 0.06, 0.27, -0.09), (sx * 0.15, 0.3, -0.19),
                     (0, -0.01, 0), (0, -0.015, 0.01), (0, -0.4, 1), FIN, thick=0.12)
            for k in range(5):
                p = Vector((sx * (0.13 - 0.006 * k), -0.4 - 0.022 * k, 0.0))
                mb.add(nh.ellipsoid(p, (0.003, 0.004, 0.04), subdivisions=1), (0.18, 0.15, 0.12))
        # long, slender, ragged teeth sticking out at odd angles
        up = []
        for k in range(7):
            for sx in (1, -1):
                up.append((sx * 0.065 * (1 - 0.12 * k), -0.6 - 0.017 * k, -0.06))
        cc.teeth_row(mb, up, 0.038, 0.005, down=True)
        lo = [(sx * 0.055 * (1 - 0.12 * k), -0.56 - 0.018 * k, -0.06) for k in range(6) for sx in (1, -1)]
        cc.teeth_row(mb, lo, 0.034, 0.005, down=False, rot=s._jaw_rot)
    s.crisp = crisp
    return s


if __name__ == "__main__":
    mr.run(make, "StriatolamiaMacrota")
