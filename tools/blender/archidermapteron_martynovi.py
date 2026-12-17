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
    y0, y1 = -0.835, 1.04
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
        # long, many-segmented, thread-like cerci: about 80% of body length (Wikipedia), longer than the antennae
        root = Vector((s * 0.022, 0.39, zc))
        n = 22
        pts = [root + Vector((s * 0.16 * (j / n) ** 0.9, 0.64 * j / n, 0.03 * (j / n) ** 2)) for j in range(n + 1)]
        w.mb.add(nh.tube(pts, [0.009 * (1 - 0.65 * j / n) for j in range(n)] + [0.0], sides=5), DARK)
        for j, p in enumerate(pts[1:-1], 1):
            w.mb.add(nh.ellipsoid(tuple(p), (0.0085 * (1 - 0.6 * j / n),) * 3, 1), DARK)
        # tips of the folded hind wings showing behind the tegmina (the earwig 'wing package')
        wt = [(0, -0.085, zc + 0.036), (s * 0.045, -0.085, zc + 0.033), (s * 0.03, -0.035, zc + 0.03), (0, -0.04, zc + 0.034)]
        w.mb.add(nh.flat_panel(wt if s > 0 else list(reversed(wt)), thickness=0.005), k.shade((0.72, 0.62, 0.45), 0.5))
        # legs: all three pairs on the thorax, short and splayed as in earwigs (femur out and up,
        # tibia down, three-part tarsus); hind feet stay beside the abdomen base, not trailing back
        for hy, kx, ky, fx, fy, ln in ((-0.27, 0.12, -0.33, 0.17, -0.40, 1.0), (-0.19, 0.14, -0.18, 0.21, -0.16, 1.05),
                                       (-0.12, 0.14, -0.04, 0.22, 0.06, 1.15)):
            hip = Vector((s * 0.045, hy, B + 0.012))
            knee = Vector((s * kx, ky, B + 0.06))
            foot = Vector((s * fx, fy, 0.012))
            mid = hip.lerp(knee, 0.5) + Vector((0, 0, 0.008))
            w.mb.add(nh.tube([hip, mid, knee], [0.012, 0.0135, 0.010], sides=7), k.shade(LEG, 0.3))
            w.mb.add(nh.ellipsoid(tuple(knee), (0.0105,) * 3, 1), DARK)
            w.mb.add(nh.tube([knee, knee.lerp(foot, 0.5), foot], [0.0095, 0.0085, 0.007], sides=6), k.shade(LEG, 0.3))
            d = Vector((foot.x - knee.x, foot.y - knee.y, 0)).normalized()
            p0 = foot
            for t in range(3):
                q = foot + d * 0.022 * (t + 1) * ln
                q.z = 0.004
                w.mb.add(nh.tube([p0, q], [0.0062 - 0.0008 * t, 0.0055 - 0.0008 * t], sides=5), k.shade(LEG, 0.3))
                p0 = q
            for c in (-1, 1):
                w.mb.add(nh.tube([p0, p0 + (d + Vector((-d.y * c, d.x * c, 0)) * 0.5).normalized() * 0.014
                                  + Vector((0, 0, -0.003))], [0.003, 0.0], sides=3), DARK)
    return w.finish("Archidermapteron")


if __name__ == "__main__":
    nh.run(build, "Archidermapteron", background=(0.20, 0.24, 0.16), views=((35, 30), (0, 80), (-90, 8)))
