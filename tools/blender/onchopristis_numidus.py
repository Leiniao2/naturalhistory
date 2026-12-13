"""
Procedural Onchopristis numidus (mid-Cretaceous sclerorhynchid ray, Kem Kem beds / Bahariya,
North Africa).

A giant sawfish-like ray: a long, flat, blade-like rostrum (about a quarter of the length)
studded along each edge with widely spaced, barbed, harpoon-shaped teeth; a flattened,
shark-like body with broad triangular pectoral fins merging into the head, small pelvic
fins, two dorsal fins and a long tail with a low, asymmetric caudal fin. Brownish-olive
above, cream below (colours conjectural).
Swim style: faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/onchopristis_numidus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Onchopristis.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_cre_core as cc  # noqa: E402
import nh_cre_tetrapod as tp  # noqa: E402
import nh_cre_marine as mr  # noqa: E402

BACK = (0.36, 0.32, 0.22)
FLANK = (0.50, 0.45, 0.33)
BELLY = (0.90, 0.86, 0.76)
FIN = (0.30, 0.27, 0.19)
SAW = (0.42, 0.38, 0.28)
TOOTH = (0.92, 0.88, 0.76)


def make():
    # Pristis / Sclerorhynchus body plan: a flattened head and trunk (hw > hh) that stays thick
    # back to the pelvics, a robust shark-like tail, and a flat blade-like rostrum ~30% of the
    # total length (rostrum : TL = 1 : 3.27, Villalobos-Segura et al. 2021), widest at the base.
    axis = [(0.96, 0.05, 0.0, 0.0), (0.90, 0.035, 0.014, 0.016), (0.80, 0.02, 0.026, 0.028),
            (0.62, 0.01, 0.040, 0.040), (0.40, 0.005, 0.060, 0.054), (0.18, 0.0, 0.088, 0.066),
            (-0.05, 0.0, 0.112, 0.072), (-0.22, 0.0, 0.118, 0.062), (-0.34, -0.005, 0.105, 0.042),
            (-0.40, -0.01, 0.080, 0.024), (-0.45, -0.012, 0.055, 0.013), (-0.55, -0.012, 0.044, 0.010),
            (-0.75, -0.012, 0.030, 0.008), (-0.92, -0.012, 0.016, 0.006), (-0.965, -0.012, 0.0, 0.0)]
    s = tp.Spec(name="Onchopristis", axis=axis, paint=mr.fish_paint(BACK, FLANK, BELLY, mottle=0.1), power=2.0,
                sides=26, pivot="centre", eye=(0.050, -0.33, 0.035, 0.012), eye_col=(0.75, 0.65, 0.30),
                voxel=0.007, max_tris=11000)
    s.blobs.append(((0.045, 0.80, 0.02), (0.018, 0.10, 0.008), True))   # caudal peduncle keels

    def crisp(mb, s):
        # fins as swept aerofoils: convex leading edge, concave trailing edge, rounded tip
        # (cc.membrane is thick at the leading edge, thin at the trailing edge)
        def foil(lead, trail, col, th, hint, n=14, nv=6):
            mb.add(cc.membrane(cc.polyline(lead, n), cc.polyline(trail, n), nv=nv, thickness=th,
                               normal_hint=Vector(hint)), col)
        for sx in (1, -1):
            # broad, rounded-triangular pectorals from the gill region, swept back (Pristis)
            foil([(sx * 0.075, -0.40, -0.015), (sx * 0.13, -0.31, -0.025), (sx * 0.22, -0.17, -0.04),
                  (sx * 0.265, -0.06, -0.05), (sx * 0.27, -0.01, -0.05)],
                 [(sx * 0.10, -0.04, -0.03), (sx * 0.15, -0.035, -0.035), (sx * 0.21, -0.025, -0.045),
                  (sx * 0.25, -0.015, -0.05), (sx * 0.268, -0.005, -0.05)], FIN, 0.026, (0, 0, 1))
            # pelvic fins, smaller rounded triangles
            foil([(sx * 0.075, 0.12, -0.04), (sx * 0.12, 0.17, -0.05), (sx * 0.155, 0.25, -0.06),
                  (sx * 0.16, 0.28, -0.06)],
                 [(sx * 0.06, 0.30, -0.04), (sx * 0.10, 0.30, -0.05), (sx * 0.14, 0.295, -0.058),
                  (sx * 0.158, 0.287, -0.06)], FIN, 0.018, (0, 0, 1))
        # two tall, falcate dorsal fins: the first over the pelvics, the second on the tail
        foil([(0, 0.06, 0.06), (0, 0.10, 0.13), (0, 0.15, 0.19), (0, 0.20, 0.215)],
             [(0, 0.24, 0.05), (0, 0.225, 0.11), (0, 0.215, 0.17), (0, 0.21, 0.212)], FIN, 0.020, (1, 0, 0))
        foil([(0, 0.50, 0.045), (0, 0.53, 0.10), (0, 0.57, 0.15), (0, 0.61, 0.17)],
             [(0, 0.65, 0.035), (0, 0.635, 0.08), (0, 0.625, 0.13), (0, 0.62, 0.168)], FIN, 0.018, (1, 0, 0))
        # caudal fin: a large upper lobe and a small lower lobe (sawfish/guitarfish)
        foil([(0, 0.82, 0.04), (0, 0.88, 0.08), (0, 0.95, 0.13), (0, 1.02, 0.17)],
             [(0, 0.965, 0.04), (0, 0.985, 0.08), (0, 1.00, 0.12), (0, 1.025, 0.165)], FIN, 0.020, (1, 0, 0))
        foil([(0, 0.86, 0.0), (0, 0.90, -0.035), (0, 0.94, -0.065)],
             [(0, 0.95, 0.03), (0, 0.95, -0.02), (0, 0.948, -0.062)], FIN, 0.016, (1, 0, 0), n=10, nv=5)
        # widely spaced barbed rostral teeth (O. numidus: one barb each, up to ~7 cm), set flat
        # along both edges, pointing out and slightly back, smaller toward the tip
        for k in range(12):
            t = k / 11
            y = -0.46 - 0.455 * t
            hw = 0.050 - 0.033 * t
            ln = 0.040 - 0.016 * t
            for sx in (1, -1):
                p = Vector((sx * (hw - 0.004), y, -0.012))
                mb.add(cc.curved_cone(p, p + Vector((sx * ln * 0.6, -0.002, 0)),
                                      p + Vector((sx * ln, ln * 0.35, 0)), 0.0065 - 0.002 * t, sides=6), TOOTH)
                # the single rear barb
                q = p + Vector((sx * ln * 0.55, 0.002, 0))
                mb.add(cc.cone(q, q + Vector((sx * 0.004, 0.009, 0)), 0.0025, sides=4), TOOTH)
        # nostrils and mouth underneath; spiracles behind the eyes
        for sx in (1, -1):
            mb.add(nh.ellipsoid((sx * 0.035, -0.39, -0.024), (0.010, 0.006, 0.003), subdivisions=1), (0.1, 0.08, 0.06))
            mb.add(nh.ellipsoid((sx * 0.055, -0.29, 0.038), (0.010, 0.007, 0.003), subdivisions=1), (0.12, 0.10, 0.07))
        mb.add(nh.ellipsoid((0, -0.33, -0.046), (0.045, 0.006, 0.003), subdivisions=1), (0.12, 0.09, 0.07))
    s.crisp = crisp
    return s


if __name__ == "__main__":
    mr.run(make, "Onchopristis")
