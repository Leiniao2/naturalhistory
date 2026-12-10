"""
Procedural Manipulator modificaputis (mid-Cretaceous Burmese amber, about 99 million years old;
a manipulatorid cockroach) for map colonies (Ground style, mapLegs 3).

An odd, slender cockroach: instead of the usual shield hiding the head, a long, narrow pronotum
carries a small, free head on a neck, with big eyes, very long maxillary palps and long
antennae; the legs are extraordinarily long and thin, lifting the body high, and narrow
leathery forewings (tegmina, opaque) lie flat over the abdomen, with darker, irregular veins
(nh_venation "tegmen": forking long veins and a fine uneven net). Amber-brown.
Faces -Y, pivot on the ground.

Output: Assets/Resources/Models/Species/Manipulator.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_b3_insects_fossil_kit as k  # noqa: E402

BODY = (0.42, 0.26, 0.12)
PRON = (0.55, 0.36, 0.17)
TEG = (0.62, 0.44, 0.22)
VEIN = (0.30, 0.18, 0.08)
LEG = (0.66, 0.50, 0.30)
DARK = (0.14, 0.09, 0.05)


def build():
    B = 0.16
    y0, y1 = -0.836, 0.46
    w = k.Walker(B, y0, y1, LEG, DARK)
    zc = B + 0.035
    parts = [
        (nh.ellipsoid((0, -0.47, zc + 0.03), (0.038, 0.040, 0.035), 3), k.shade(BODY, 0.5)),    # small free head
        (nh.tube([(0, -0.44, zc + 0.02), (0, -0.39, zc + 0.01)], [0.016, 0.018], sides=8), BODY),  # neck
        (nh.uv_ellipsoid((0, -0.30, zc + 0.005), (0.042, 0.10, 0.030), 12, 8), k.shade(PRON, 0.5)),  # long narrow pronotum
        (nh.uv_ellipsoid((0, -0.15, zc), (0.050, 0.07, 0.034), 12, 8), BODY),
    ] + k.abdomen(-0.09, 0.30, 0.055, 0.025, z=zc - 0.005, n=7, flat=0.6, cols=(BODY, PRON))
    k.segs(w.mb, parts, voxel=0.006, max_tris=3500)
    k.eyes(w.mb, 0.032, -0.485, zc + 0.04, 0.017)
    wc = k.veined(TEG, VEIN, VEIN)
    for s in (-1, 1):
        teg = [(s * 0.003, -0.20, zc + 0.04), (s * 0.055, -0.18, zc + 0.035), (s * 0.06, 0.20, zc + 0.03),
               (s * 0.03, 0.36, zc + 0.03), (s * 0.003, 0.33, zc + 0.04)]
        th = 0.007 + 0.002 * (s < 0)
        w.mb.add(nh.flat_panel(teg if s > 0 else list(reversed(teg)), thickness=th),
                 lambda co, n: wc(min(1.0, (co.y + 0.2) / 0.56), 0.4 if abs(co.x) > 0.03 else 0.05))
        k.veins_over(w.mb, k.outline_frame([(abs(x), y, z) for x, y, z in teg]),
                     dict(preset="tegmen", n_long=6, cross=0.05), 3 + (s > 0), VEIN, 0.0016, th * 1.6, mirror=s < 0,
                     max_cross=90)
        k.antenna(w.mb, (s * 0.015, -0.50, zc + 0.05), (s * 0.3, -1.0, 0.25), 0.36, 0.005, DARK, curl=0.12)
        # very long maxillary palps, reaching down and forward
        k.tube_col(w.mb, [(s * 0.02, -0.50, zc + 0.0), (s * 0.05, -0.56, zc - 0.03), (s * 0.06, -0.62, zc - 0.06),
                          (s * 0.05, -0.67, zc - 0.07)], [0.007, 0.006, 0.005, 0.002], k.shade(LEG), sides=5)
        k.tube_col(w.mb, [(s * 0.02, 0.30, zc), (s * 0.06, 0.38, zc + 0.02), (s * 0.08, 0.46, zc + 0.03)],
                   [0.008, 0.006, 0.0], DARK, sides=4)   # cerci
    # stilt-like legs
    w.leg(0, 0.03, -0.25, 0.12, 0.65, 0.07, 0.20, 0.35, r=0.008, tarsus=0.06)
    w.leg(1, 0.04, -0.16, 0.18, 0.35, 0.08, 0.30, 0.45, r=0.008, tarsus=0.06)
    w.leg(2, 0.04, -0.11, 0.18, 0.15, 0.09, 0.30, 0.45, r=0.009, tarsus=0.06)
    return w.finish("Manipulator")


if __name__ == "__main__":
    nh.run(build, "Manipulator", background=(0.30, 0.22, 0.10), views=((35, 30), (0, 80), (-90, 8)))
