"""
Procedural Yijenplatycnemis huangi (mid-Cretaceous Burmese amber "dancing" damselfly, male) in
flight, for map swarms.

A slender damselfly: a wide head with the eyes far apart on its sides, a short thorax, a very
long thin abdomen with pale rings, and two pairs of near-identical narrow, stalked, clear wings
with a dark wing spot (pterostigma) near each tip. The male's shins are swollen into big
flag-like pods hanging below the body: the front ones with two thick dark stripes, the hind
ones longest, pale with a dark eye-spot - probably waved in a courtship display.
Faces -Y, pivot at the body centre (flier).

Usage:
  blender --background --python tools/blender/yijenplatycnemis_huangi.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Yijenplatycnemis.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_b3_insects_living_kit as ik  # noqa: E402
import nh_b4_hemimetabola_kit as hk  # noqa: E402
from mathutils import Vector, Matrix  # noqa: E402

DARK = (0.12, 0.10, 0.08)
RING = (0.75, 0.62, 0.38)
THORAX = (0.40, 0.30, 0.16)
WING = (0.78, 0.80, 0.78)        # clear, see-through (nh_model.WING_ALPHA)
STIG = (0.15, 0.10, 0.06)
VEIN = (0.25, 0.22, 0.18)
POD = (0.92, 0.90, 0.82)
STRIPE = (0.10, 0.08, 0.06)
EYE = (0.30, 0.22, 0.10)


def stigma(u, v):
    return 0.84 < u < 0.91 and v < 0.26  # on the membrane grid's faces and corners (nu=32, nv=8)


# a damselfly's net: fewer long veins than a dragonfly's, mostly simple four-sided cells
VENATION = dict(preset="odonata", n_long=7, cross=0.052, depth=1, open_cells=3.0, samples=40)


def wing_col(u, v):
    if stigma(u, v):
        return STIG
    return nh.lerp(WING, (0.70, 0.72, 0.70), u * 0.3)


def petiolate_chord(width, offset=0.3, petiole=0.14, root=0.10, tip_round=0.25):
    """A zygopteran wing: a thin stalk (petiole) for the first `petiole` of the span, then a
    quick widening to a narrow, parallel-sided blade with a rounded tip."""
    def chord(u):
        w = width * (root + (1 - root) * nh.smoothstep(petiole, petiole + 0.16, u))
        if u > 1 - tip_round:
            t = (u - (1 - tip_round)) / tip_round
            w *= math.sqrt(max(0.0, 1 - t * t))
        w = max(w, width * 0.02)
        return (-w * offset, w * (1 - offset))
    return chord


def pod(mb, top, bottom, width, col_fn):
    """A flat, leaf-like swollen shin hanging from `top` to `bottom`, broad side facing sideways."""
    a, b = Vector(top), Vector(bottom)
    pts = []
    n = 10
    L = (b - a).length
    for i in range(n + 1):                        # outline in (y=along, x=across) of the panel
        t = i / n
        pts.append((width * math.sin(math.pi * t) ** 0.8, t * L, 0))
    for i in range(n - 1, 0, -1):
        t = i / n
        pts.append((-width * 0.35 * math.sin(math.pi * t), t * L, 0))
    bm = nh.flat_panel(pts, 0.012)
    d = (b - a).normalized()
    # panel's y -> along the shin, its x -> along global y (flag faces sideways), z -> global x
    rot = Vector((0, 1, 0)).rotation_difference(d).to_matrix().to_4x4()
    nh.transform(bm, Matrix.Translation(a) @ rot @ Matrix.Rotation(math.radians(90), 4, "Y"))
    mb.add(bm, col_fn, smooth=False)


def build():
    mb = nh.MeshBuilder()
    col = hk.seg_col(DARK, RING, 0.0, 0.62, 9, edge_frac=0.2, gloss=0.5)
    # long thin abdomen
    mb.add(ik.body([(0, -0.02, -0.01, 0.0, 0.0), (0, -0.01, -0.01, 0.022, 0.022), (0, 0.10, -0.015, 0.014, 0.015),
                    (0, 0.50, -0.03, 0.013, 0.014), (0, 0.62, -0.035, 0.016, 0.016), (0, 0.66, -0.035, 0.0, 0.0)],
                   sides=10, steps=10), col)
    # thorax and wide head
    mb.add(nh.uv_ellipsoid((0, -0.07, 0.0), (0.04, 0.07, 0.045), 12, 8), ik.shade(THORAX, 0.4))
    mb.add(nh.uv_ellipsoid((0, -0.155, 0.01), (0.06, 0.025, 0.025), 12, 8), ik.shade(THORAX, 0.3))
    for s in (-1, 1):
        ik.compound_eye(mb, (s * 0.065, -0.155, 0.015), (0.028, 0.026, 0.028), EYE, (0.8, 0.7, 0.4))
        # appendages at the tail tip
        mb.add(nh.tube([(s * 0.005, 0.65, -0.035), (s * 0.015, 0.69, -0.035)], [0.005, 0.002], sides=4), DARK)
        # legs hanging below, the shins swollen into flags
        for k, (y, ln) in enumerate(((-0.11, 0.08), (-0.07, 0.09), (-0.03, 0.14))):
            hip = Vector((s * 0.025, y, -0.035))
            knee = hip + Vector((s * 0.04, -0.01, -0.04))
            foot = knee + Vector((s * 0.01, 0.03 + 0.01 * k, -ln))
            mb.add(nh.tube([hip, knee], [0.006, 0.005], sides=5), DARK)
            mb.add(nh.tube([foot, foot + Vector((0, 0.02, -0.015))], [0.003, 0.002], sides=4), DARK)
            if k == 0:
                def fn(co, n, top=knee, ln=ln):
                    t = (top.z - co.z) / ln
                    return STRIPE if 0.25 < t < 0.4 or 0.6 < t < 0.75 else POD
            elif k == 2:
                def fn(co, n, top=knee, ln=ln):
                    t = (top.z - co.z) / ln
                    return STRIPE if 0.45 < t < 0.7 and abs(co.y - top.y - 0.04) < 0.02 else POD
            else:
                def fn(co, n):
                    return POD
            pod(mb, knee, foot, 0.05 if k == 2 else 0.035, fn)
    stalk = dict(offset=0.3, tip_round=0.25, root=0.12)
    ik.place_wing(mb, lambda: ik.wing(0.50, petiolate_chord(0.085), wing_col, nu=32, nv=8, clear=True, solid=stigma,
                                      venation=VENATION, seed=111, vein_col=VEIN, vein_w=0.0015), hinge=(0.03, -0.10, 0.04), sweep=-4, lift=6)
    ik.place_wing(mb, lambda: ik.wing(0.48, petiolate_chord(0.085), wing_col, nu=32, nv=8, clear=True, solid=stigma,
                                      venation=VENATION, seed=112, vein_col=VEIN, vein_w=0.0015), hinge=(0.03, -0.05, 0.04), sweep=10, lift=4)
    return ik.flier_finish(mb, "Yijenplatycnemis", roughness=0.4)


if __name__ == "__main__":
    nh.run(build, "Yijenplatycnemis", **ik.FLIER_VIEWS)
