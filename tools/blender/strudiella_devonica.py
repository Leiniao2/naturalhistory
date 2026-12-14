"""
Procedural Strudiella devonica (Late Devonian of Strud, Belgium, about 370 million years old),
one of the oldest complete insects, for map colonies (Ground style, mapLegs 3).

A tiny (about 8 mm) wingless, nymph-like insect: a rounded head with short toothed jaws and
long thread-like antennae, three short thoracic segments, six slender legs and a tapering,
ringed abdomen. Drab brown with paler segment edges. Built with nh_b3_insects_fossil_kit.
Faces -Y, pivot on the ground.

Output: Assets/Resources/Models/Species/Strudiella.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_b3_insects_fossil_kit as k  # noqa: E402
from mathutils import Vector  # noqa: E402

BODY = (0.36, 0.27, 0.17)
PALE = (0.55, 0.44, 0.30)
DARK = (0.18, 0.13, 0.08)
LEG = (0.45, 0.35, 0.23)


MM = 0.16    # model units per millimetre (body ~8 mm incl. the apical structure)


def antenna(mb, s, zc):
    """Garrouste et al. 2012: wider scape and pedicel, then a 10-segment flagellum; long (~5.5 mm),
    reaching forward and curving outward (Hoernschemeyer et al. 2013 note it is thicker than the legs)."""
    root = Vector((s * 0.050, -0.60, zc + 0.03))
    pts = [root, root + Vector((s * 0.04, -0.07, 0.03)), root + Vector((s * 0.07, -0.13, 0.05))]
    k.tube_col(mb, pts[:2], [0.020, 0.018], DARK)            # scape
    k.tube_col(mb, pts[1:], [0.016, 0.015], DARK)            # pedicel
    p = pts[-1]
    d = Vector((s * 0.35, -1.0, 0.25)).normalized()
    flag = [p]
    for i in range(10):
        d = (d + Vector((s * 0.10, 0.02, -0.03))).normalized()
        p = p + d * 0.068
        flag.append(p)
    k.tube_col(mb, flag, [0.012 - 0.0007 * i for i in range(11)], DARK, sides=6)
    for q in flag[1:-1]:
        mb.add(nh.ellipsoid(tuple(q), (0.0125,) * 3, 1), DARK)


def build():
    B = 0.075
    w = k.Walker(B, -0.62, 0.58, LEG, DARK)
    zc = B + 0.05
    parts = [
        (nh.ellipsoid((0, -0.52, zc + 0.005), (0.088, 0.10, 0.058), 3), k.shade(BODY)),        # small head
        (nh.ellipsoid((0, -0.43, zc + 0.03), (0.160, 0.140, 0.032), 3), k.shade(PALE)),        # expanded pronotum
        (nh.ellipsoid((0, -0.30, zc + 0.005), (0.200, 0.058, 0.050), 3), k.shade(BODY)),       # mesothorax (widest)
        (nh.ellipsoid((0, -0.20, zc), (0.192, 0.058, 0.048), 3), k.shade(PALE)),               # metathorax
    ] + k.abdomen(-0.15, 0.46, 0.145, 0.02, z=zc - 0.005, n=10, flat=0.42, cols=(k.shade(BODY), k.shade(nh.lerp(BODY, PALE, 0.45))),
                  overlap=1.4) + [
        (nh.ellipsoid((0, 0.52, zc - 0.01), (0.045, 0.065, 0.028), 2), k.shade(PALE)),         # rounded apical structure
    ]
    k.segs(w.mb, parts, voxel=0.007, max_tris=4200)
    # triangular toothed mandibles and short maxillary palps at the front of the head
    for s in (-1, 1):
        k.tube_col(w.mb, [(s * 0.040, -0.59, zc - 0.02), (s * 0.030, -0.635, zc - 0.025), (s * 0.006, -0.645, zc - 0.02)],
                   [0.016, 0.012, 0.0], DARK)
        k.tube_col(w.mb, [(s * 0.060, -0.58, zc - 0.03), (s * 0.085, -0.63, zc - 0.04), (s * 0.090, -0.67, zc - 0.05)],
                   [0.008, 0.007, 0.004], LEG)
        antenna(w.mb, s, zc)
    k.eyes(w.mb, 0.072, -0.54, zc + 0.02, 0.030)                                          # large eyes
    # long, thin femora and tibiae (Garrouste et al. 2012)
    w.leg(0, 0.07, -0.42, 0.24, 0.70, 0.06, 0.40, 0.35, r=0.010, tarsus=0.07)
    w.leg(1, 0.09, -0.30, 0.27, 0.35, 0.06, 0.46, 0.45, r=0.010, tarsus=0.07)
    w.leg(2, 0.09, -0.20, 0.26, 0.15, 0.06, 0.44, 0.55, r=0.011, tarsus=0.07)
    return w.finish("Strudiella")


if __name__ == "__main__":
    nh.run(build, "Strudiella", background=(0.20, 0.24, 0.16), views=((35, 30), (0, 80), (-90, 8)))
