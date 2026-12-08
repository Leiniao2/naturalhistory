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

BODY = (0.36, 0.27, 0.17)
PALE = (0.55, 0.44, 0.30)
DARK = (0.18, 0.13, 0.08)
LEG = (0.45, 0.35, 0.23)


def build():
    B = 0.085
    w = k.Walker(B, -0.793, 0.544, LEG, DARK)
    zc = B + 0.07
    parts = [
        (nh.ellipsoid((0, -0.34, zc + 0.01), (0.075, 0.07, 0.065), 3), k.shade(BODY)),           # head
        (nh.ellipsoid((0, -0.25, zc), (0.072, 0.05, 0.062), 2), BODY),                           # prothorax
        (nh.ellipsoid((0, -0.17, zc), (0.080, 0.05, 0.066), 2), PALE),                           # mesothorax
        (nh.ellipsoid((0, -0.09, zc), (0.084, 0.05, 0.068), 2), BODY),                           # metathorax
    ] + k.abdomen(-0.05, 0.52, 0.085, 0.02, z=zc, n=9, flat=0.8, cols=(k.shade(BODY), PALE))
    k.segs(w.mb, parts, voxel=0.008, max_tris=3500)
    # jaws: short, stout, toothed mandibles under the head
    for s in (-1, 1):
        k.tube_col(w.mb, [(s * 0.035, -0.39, zc - 0.03), (s * 0.03, -0.43, zc - 0.035), (s * 0.008, -0.44, zc - 0.03)],
                   [0.014, 0.011, 0.0], DARK)
    k.eyes(w.mb, 0.055, -0.36, zc + 0.03, 0.018)
    for s in (-1, 1):
        k.antenna(w.mb, (s * 0.03, -0.40, zc + 0.035), (s * 0.35, -1.0, 0.15), 0.42, 0.007, DARK, curl=0.15,
                  beads=True)
    w.leg(0, 0.05, -0.25, 0.13, 0.85, 0.035, 0.18, 0.55, r=0.010, tarsus=0.06)
    w.leg(1, 0.06, -0.17, 0.16, 0.45, 0.04, 0.24, 0.35, r=0.010, tarsus=0.06)
    w.leg(2, 0.06, -0.09, 0.15, 0.10, 0.04, 0.22, 0.35, r=0.011, tarsus=0.06)
    return w.finish("Strudiella")


if __name__ == "__main__":
    nh.run(build, "Strudiella", background=(0.20, 0.24, 0.16), views=((35, 30), (0, 80), (-90, 8)))
