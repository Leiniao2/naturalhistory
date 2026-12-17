"""
Procedural Santanmantis axelrodi (Early Cretaceous Crato Formation of Brazil, about 115 million
years old; an early praying mantis) for map colonies (Ground style, mapLegs 3).

A small, primitive mantis: a triangular head with big bulging eyes and long antennae on a
short, unexpanded prothorax; spiny raptorial forelegs held raised and folded in front, and
spiny middle legs that probably also helped grab prey; leathery green-brown forewings with
dark spots lying over the abdomen. Faces -Y, pivot on the ground.

Output: Assets/Resources/Models/Species/Santanmantis.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_b3_insects_fossil_kit as k  # noqa: E402

BODY = (0.50, 0.44, 0.35)          # greyish brown, after the Wikipedia life restoration
TEG = (0.42, 0.29, 0.19)           # brown forewings with pale patches (fossil MB.I.2068)
SPOT = (0.78, 0.70, 0.56)
LEG = (0.52, 0.46, 0.36)
DARK = (0.14, 0.12, 0.06)
EYE = (0.48, 0.40, 0.22)


def build():
    B = 0.10
    y0, y1 = -0.76, 0.42
    w = k.Walker(B, y0, y1, LEG, DARK)
    zc = B + 0.04
    parts = [
        (nh.ellipsoid((0, -0.43, zc + 0.10), (0.050, 0.035, 0.045), 3,
                      deform=lambda n: 1.0 - 0.25 * max(0.0, -n.z)), k.shade(BODY)),          # triangular head
        (nh.tube([(0, -0.39, zc + 0.07), (0, -0.30, zc + 0.03), (0, -0.21, zc + 0.005)], [0.020, 0.024, 0.030],
                 sides=10), k.shade(BODY)),                                                # prothorax
        (nh.uv_ellipsoid((0, -0.29, zc + 0.05), (0.052, 0.085, 0.02), 14, 6), k.shade(BODY)),  # short pronotal shield
        (nh.uv_ellipsoid((0, -0.13, zc), (0.045, 0.07, 0.038), 12, 8), BODY),
    ] + k.abdomen(-0.07, 0.40, 0.050, 0.020, z=zc, n=8, flat=0.7, cols=(BODY, TEG))
    k.segs(w.mb, parts, voxel=0.006, max_tris=3500)
    for s in (-1, 1):
        w.mb.add(nh.ellipsoid((s * 0.05, -0.44, zc + 0.12), (0.024, 0.024, 0.026), 2), k.shade(EYE, 0.6, 6))
        k.antenna(w.mb, (s * 0.012, -0.46, zc + 0.14), (s * 0.35, -1.0, 0.18), 0.52, 0.004, DARK, curl=0.25)
        # tegmina with dark spots
        # held roof-wise over the abdomen: inner edges meet along the back, outer edges lower
        # forewings reach ~27% of the body length past the abdomen tip (Wikipedia life restoration)
        teg = [(s * 0.003, -0.20, zc + 0.055), (s * 0.066, -0.17, zc + 0.025), (s * 0.08, 0.22, zc + 0.008),
               (s * 0.066, 0.50, zc + 0.01), (s * 0.025, 0.63, zc + 0.03), (s * 0.003, 0.60, zc + 0.05)]

        # leathery tegmen as a gridded membrane (so the spots and venation show), spotted dark
        # with pale patches (the fossil shows brown wings with pale spots), raised veins
        tabs = [(abs(x), y, z) for x, y, z in teg]
        pos = k.outline_frame(tabs)
        spots = ((0.22, 0.45), (0.58, 0.55), (0.80, 0.30))

        def tcol(u, v):
            m = max(k.gauss(u, v, a, b, 0.07, 0.2) for a, b in spots)
            c = nh.lerp(nh.lerp(BODY, TEG, min(1.0, u * 5)), SPOT, min(1.0, m * 1.2))
            return nh.lerp(c, DARK, 0.5) if v < 0.06 else c
        th = 0.006 + 0.002 * (s < 0)
        bm = k.membrane(pos, 16, 6, tcol, th, clear=False)
        if s < 0:
            k.mirror_x(bm)
        w.mb.add(bm, None, smooth=True)
        k.veins_over(w.mb, pos, dict(preset="tegmen", n_long=5, cross=0.04), 5 + (s > 0), DARK, 0.0014, th * 1.6,
                     mirror=s < 0, max_cross=60)
        # raptorial forelegs, raised and folded: coxa forward, femur up, tibia folded back, with spines
        cox = Vector((s * 0.02, -0.33, zc + 0.03))
        kn = Vector((s * 0.045, -0.45, zc + 0.03))
        fem = Vector((s * 0.05, -0.50, zc + 0.12))
        tib = Vector((s * 0.045, -0.44, zc + 0.05))
        w.mb.add(nh.tube([cox, kn], [0.016, 0.014], sides=7), k.shade(LEG))
        w.mb.add(nh.tube([kn, kn.lerp(fem, 0.45), fem], [0.016, 0.022, 0.012], sides=7, scale_xy=(0.7, 1.0)), k.shade(LEG))  # stout raptorial femur
        w.mb.add(nh.tube([fem, tib], [0.011, 0.005], sides=6), k.shade(LEG))
        for j in range(4):
            p = kn.lerp(fem, 0.2 + 0.2 * j)
            k.tube_col(w.mb, [p, p + Vector((0, 0.026, -0.006))], [0.005, 0.0], DARK, sides=3)
        k.tube_col(w.mb, [(s * 0.012, -0.40, zc + 0.07), (s * 0.03, -0.46, zc + 0.04), (s * 0.03, -0.49, zc + 0.03)],
                   [0.004, 0.003, 0.0], DARK, sides=3)  # palps
    w.leg(1, 0.035, -0.14, 0.14, 0.25, 0.06, 0.22, 0.20, r=0.008, spines=3, tarsus=0.05)
    w.leg(2, 0.035, -0.09, 0.14, 0.10, 0.06, 0.22, 0.45, r=0.009, tarsus=0.05)
    return w.finish("Santanmantis")


if __name__ == "__main__":
    nh.run(build, "Santanmantis", background=(0.30, 0.26, 0.16), views=((35, 30), (0, 80), (-90, 8)))
