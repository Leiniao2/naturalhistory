"""
Procedural Ischyodus egertoni (Middle-Late Jurassic chimaera, European seas) for the map
(Swim style).

A large ratfish relative, about 1.5 m long: a big blunt head with large eyes and a
beak-like mouth of tooth plates for crushing shellfish, broad wing-like pectoral fins,
a tall first dorsal fin fronted by a long, stout, serrated spine (in living chimaeras the
spine carries venom), a long low second dorsal fin and a body tapering into a long thin
whip tail. Painted silvery brown-grey with dark mottling on the back and a pale belly;
the spine ivory. Built with nh_car_fish (like Echinochimaera). Faces -Y, pivot at the body
centre.

Usage:
  blender --background --python tools/blender/ischyodus_egertoni.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Ischyodus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_car_fish as cf  # noqa: E402
import nh_cre_core as cc  # noqa: E402
from mathutils import Vector  # noqa: E402

SPINE = (0.90, 0.86, 0.74)
PLATE = (0.80, 0.74, 0.60)
FIN = (0.30, 0.28, 0.25)


def bez(p0, c, p1, n=14):
    p0, c, p1 = Vector(p0), Vector(c), Vector(p1)
    return [p0 * (1 - t) ** 2 + c * (2 * t * (1 - t)) + p1 * t * t for t in [k / (n - 1) for k in range(n)]]


def foil(lead, trail, th, hint):
    # aerofoil fin: thick rounded leading edge thinning to the trailing edge, narrow rounded tip
    return cc.membrane(cc.polyline(lead, 14), cc.polyline(trail, 14), nv=7, thickness=th, normal_hint=Vector(hint))


def fins(sp, tree):
    X = (1, 0, 0)
    out = [
        # tall, swept first dorsal behind the spine
        (foil(bez((0, -0.235, 0.1), (0, -0.215, 0.3), (0, -0.17, 0.37)),
              bez((0, -0.1, 0.07), (0, -0.14, 0.2), (0, -0.162, 0.362)), 0.018, X), FIN),
        # long, low second dorsal
        (foil([(0, -0.04, 0.065), (0, 0.0, 0.11), (0, 0.15, 0.1), (0, 0.3, 0.06), (0, 0.38, 0.035)],
              [(0, -0.02, 0.055), (0, 0.05, 0.045), (0, 0.18, 0.027), (0, 0.3, 0.014), (0, 0.385, 0.009)], 0.012, X), FIN),
        # low fin folds along the tapering tail, which ends in a thin whip
        (foil([(0, 0.4, 0.03), (0, 0.5, 0.045), (0, 0.62, 0.022), (0, 0.72, 0.004)],
              [(0, 0.4, 0.009), (0, 0.5, 0.006), (0, 0.62, 0.003), (0, 0.722, 0.001)], 0.008, X), FIN),
        (foil([(0, 0.24, -0.03), (0, 0.36, -0.065), (0, 0.55, -0.045), (0, 0.72, -0.005)],
              [(0, 0.24, -0.014), (0, 0.36, -0.008), (0, 0.55, -0.004), (0, 0.722, -0.001)], 0.01, X), FIN),
    ]
    for sx in (1, -1):
        # big, wing-like swept pectorals (the 'flying' chimaera stroke)
        out.append((foil(bez((sx * 0.07, -0.4, -0.07), (sx * 0.2, -0.36, -0.12), (sx * 0.29, -0.15, -0.25)),
                         bez((sx * 0.065, -0.25, -0.08), (sx * 0.18, -0.2, -0.15), (sx * 0.282, -0.13, -0.245)), 0.02, (0, 0, 1)), FIN))
        # pelvic fins
        out.append((foil(bez((sx * 0.045, -0.04, -0.07), (sx * 0.11, -0.01, -0.09), (sx * 0.15, 0.08, -0.12)),
                         bez((sx * 0.04, 0.05, -0.06), (sx * 0.1, 0.06, -0.085), (sx * 0.145, 0.095, -0.118)), 0.012, (0, 0, 1)), FIN))
    return out


def fin_spine(sp):
    return [nh.tube([(0, -0.24, 0.11), (0, -0.235, 0.27), (0, -0.20, 0.40)], [0.018, 0.013, 0.003], sides=8)]


def details(sp, tree):
    out = []
    # serrations along the back edge of the spine
    for i in range(7):
        t = 0.2 + 0.1 * i
        p = Vector((0, -0.24 + 0.04 * t, 0.11 + 0.29 * t))
        out.append((nh.tube([p, p + Vector((0, 0.018, -0.01))], [0.004, 0.0], sides=4), SPINE))
    # beak-like tooth plates at the front of the mouth
    loc, nrm, _i, _d = tree.ray_cast(Vector((0, -1.0, -0.03)), Vector((0, 1, 0)))
    if loc is not None:
        for sx in (1, -1):
            out.append((nh.ellipsoid(loc + Vector((sx * 0.014, 0.004, -0.004)), (0.012, 0.008, 0.01), subdivisions=2), PLATE))
    return out


SPEC = cf.Spec(
    name="Ischyodus",
    y1=0.75, mid=[(-0.6, 0.0), (0.0, 0.0), (0.75, 0.0)],
    # big rounded head and deep shoulder, then a long tapering body ending in a whip tail
    height=[(-0.6, 0.0), (-0.588, 0.03), (-0.555, 0.06), (-0.49, 0.088), (-0.4, 0.105), (-0.3, 0.109), (-0.15, 0.085),
            (0.0, 0.06), (0.15, 0.037), (0.3, 0.02), (0.45, 0.01), (0.6, 0.004), (0.75, 0.001)],
    width=[(-0.6, 0.0), (-0.588, 0.025), (-0.555, 0.046), (-0.49, 0.06), (-0.4, 0.068), (-0.25, 0.06), (-0.1, 0.043),
           (0.05, 0.027), (0.2, 0.015), (0.35, 0.009), (0.6, 0.003), (0.75, 0.001)],
    fins=[],
    fused_extra=[fin_spine],
    back=(0.36, 0.33, 0.28), flank=(0.60, 0.58, 0.54), belly=(0.90, 0.88, 0.82),
    fin_col=(0.30, 0.28, 0.25), pattern="mottle", pattern_col=(0.20, 0.18, 0.15), pattern_scale=1.0,
    eye=(-0.47, 0.035, 0.034), iris=(0.22, 0.42, 0.38), gills=0,
    extra=[details, fins],
)

if __name__ == "__main__":
    cf.run(SPEC)
