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

BODY = (0.36, 0.40, 0.20)
TEG = (0.46, 0.48, 0.24)
SPOT = (0.20, 0.16, 0.08)
LEG = (0.48, 0.48, 0.26)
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
        (nh.uv_ellipsoid((0, -0.13, zc), (0.045, 0.07, 0.038), 12, 8), BODY),
    ] + k.abdomen(-0.07, 0.40, 0.050, 0.020, z=zc, n=8, flat=0.7, cols=(BODY, TEG))
    k.segs(w.mb, parts, voxel=0.006, max_tris=3500)
    for s in (-1, 1):
        w.mb.add(nh.ellipsoid((s * 0.05, -0.44, zc + 0.12), (0.024, 0.024, 0.026), 2), k.shade(EYE, 0.6, 6))
        k.antenna(w.mb, (s * 0.012, -0.46, zc + 0.14), (s * 0.3, -1.0, 0.35), 0.33, 0.004, DARK, curl=0.1)
        # tegmina with dark spots
        teg = [(s * 0.003, -0.18, zc + 0.045), (s * 0.05, -0.16, zc + 0.04), (s * 0.055, 0.25, zc + 0.03),
               (s * 0.02, 0.40, zc + 0.03), (s * 0.003, 0.37, zc + 0.045)]

        def tcol(co, n):
            m = max(k.gauss(abs(co.x), co.y, 0.03, 0.05, 0.015, 0.03), k.gauss(abs(co.x), co.y, 0.035, 0.22, 0.015, 0.03))
            return nh.lerp(TEG, SPOT, min(1.0, m * 1.3))
        w.mb.add(nh.flat_panel(teg if s > 0 else list(reversed(teg)), thickness=0.007 + 0.002 * (s < 0)), tcol)
        # raptorial forelegs, raised and folded: coxa forward, femur up, tibia folded back, with spines
        cox = Vector((s * 0.02, -0.33, zc + 0.03))
        kn = Vector((s * 0.045, -0.45, zc + 0.03))
        fem = Vector((s * 0.05, -0.50, zc + 0.12))
        tib = Vector((s * 0.045, -0.44, zc + 0.05))
        w.mb.add(nh.tube([cox, kn], [0.014, 0.012], sides=6), k.shade(LEG))
        w.mb.add(nh.tube([kn, fem], [0.016, 0.012], sides=6), k.shade(LEG))
        w.mb.add(nh.tube([fem, tib], [0.010, 0.004], sides=5), k.shade(LEG))
        for j in range(4):
            p = kn.lerp(fem, 0.2 + 0.2 * j)
            k.tube_col(w.mb, [p, p + Vector((0, 0.02, -0.004))], [0.004, 0.0], DARK, sides=3)
        k.tube_col(w.mb, [(s * 0.012, -0.40, zc + 0.07), (s * 0.03, -0.46, zc + 0.04), (s * 0.03, -0.49, zc + 0.03)],
                   [0.004, 0.003, 0.0], DARK, sides=3)  # palps
    w.leg(1, 0.035, -0.14, 0.14, 0.25, 0.06, 0.22, 0.20, r=0.008, spines=3, tarsus=0.05)
    w.leg(2, 0.035, -0.09, 0.14, 0.10, 0.06, 0.22, 0.45, r=0.009, tarsus=0.05)
    return w.finish("Santanmantis")


if __name__ == "__main__":
    nh.run(build, "Santanmantis", background=(0.30, 0.26, 0.16), views=((35, 30), (0, 80), (-90, 8)))
