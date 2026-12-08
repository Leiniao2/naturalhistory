"""
Procedural Archidermapteron martynovi (Late Jurassic of Karatau, Kazakhstan; one of the oldest
earwigs, an archidermapteran) for map colonies (Ground style, mapLegs 3).

A long, flattened earwig with a flat head, long beaded antennae, a square pronotum, short
leathery forewings covering only the base of the abdomen, a long, segmented, glossy abdomen
and, instead of the pincers of living earwigs, a pair of long, many-segmented, thread-like
cerci almost as long as the body, used as feelers. Dark chestnut with paler legs.
Faces -Y, pivot on the ground.

Output: Assets/Resources/Models/Species/Archidermapteron.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_b3_insects_fossil_kit as k  # noqa: E402

BODY = (0.30, 0.15, 0.08)
RING = (0.20, 0.10, 0.05)
TEG = (0.45, 0.28, 0.14)
LEG = (0.62, 0.46, 0.28)
DARK = (0.12, 0.07, 0.04)


def build():
    B = 0.05
    y0, y1 = -0.835, 0.92
    w = k.Walker(B, y0, y1, LEG, DARK)
    zc = B + 0.035
    parts = [
        (nh.ellipsoid((0, -0.36, zc), (0.055, 0.05, 0.032), 3), k.shade(BODY, 0.5)),            # flat head
        (nh.uv_ellipsoid((0, -0.27, zc + 0.002), (0.060, 0.045, 0.034), 12, 8), k.shade(BODY, 0.5)),  # pronotum
        (nh.uv_ellipsoid((0, -0.17, zc), (0.065, 0.07, 0.036), 12, 8), BODY),                    # pterothorax
    ] + k.abdomen(-0.10, 0.40, 0.068, 0.040, z=zc, n=9, flat=0.55, cols=(k.shade(BODY, 0.5), k.shade(RING, 0.5)))
    k.segs(w.mb, parts, voxel=0.006, max_tris=3500)
    k.eyes(w.mb, 0.045, -0.375, zc + 0.008, 0.014)
    # short tegmina over the thorax, meeting on the midline
    for s in (-1, 1):
        teg = [(0, -0.235, zc + 0.04), (s * 0.068, -0.225, zc + 0.032), (s * 0.068, -0.08, zc + 0.03), (0, -0.075, zc + 0.04)]
        w.mb.add(nh.flat_panel(teg if s > 0 else list(reversed(teg)), thickness=0.008), k.shade(TEG, 0.4))
        k.antenna(w.mb, (s * 0.02, -0.40, zc + 0.01), (s * 0.35, -1.0, 0.05), 0.46, 0.006, DARK, curl=0.08, beads=True)
        # long, beaded, thread-like cerci
        root = Vector((s * 0.02, 0.39, zc))
        pts = [root + Vector((s * 0.12 * (j / 10) ** 0.8, 0.53 * j / 10, 0.01 * j / 10)) for j in range(11)]
        w.mb.add(nh.tube(pts, [0.010 * (1 - 0.6 * j / 10) for j in range(10)] + [0.0], sides=4), DARK)
        for p in pts[1:-1]:
            w.mb.add(nh.ellipsoid(tuple(p), (0.009,) * 3, 1), DARK)
    w.leg(0, 0.04, -0.26, 0.11, 0.70, 0.03, 0.15, 0.55, r=0.009, tarsus=0.05)
    w.leg(1, 0.05, -0.17, 0.14, 0.25, 0.03, 0.21, 0.30, r=0.009, tarsus=0.05)
    w.leg(2, 0.05, -0.10, 0.14, 0.06, 0.03, 0.20, 0.12, r=0.010, tarsus=0.05)
    return w.finish("Archidermapteron")


if __name__ == "__main__":
    nh.run(build, "Archidermapteron", background=(0.20, 0.24, 0.16), views=((35, 30), (0, 80), (-90, 8)))
