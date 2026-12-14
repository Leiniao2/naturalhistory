"""
Procedural Srokalarva berthei (Late Carboniferous, ~311 Ma): one of the oldest known larvae of an
insect with complete metamorphosis. A slender, caterpillar-like larva (~22 mm), redescribed by Haug et al. 2015 (BMC Evol. Biol.
15: 208): a prognathous head with long filiform antennae, possible stemmata and large
mandibles; three pairs of robust thoracic legs; ten abdominal segments with overlapping
tergites, slender clawless leglets on A1-A8 and a cercus-like pair on A9. Colour unknown:
drawn ochre-olive with brown tergite plates.
Faces -Y, pivot on the ground (Ground, mapLegs 3).

Usage:
  blender --background --python tools/blender/srokalarva_berthei.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Srokalarva.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_jur_kit as kit  # noqa: E402
import nh_b3_insects_living_kit as ik  # noqa: E402
from mathutils import Vector  # noqa: E402

SKIN = (0.60, 0.55, 0.38)
RING = (0.40, 0.35, 0.22)
PLATE = (0.34, 0.25, 0.14)
DORSAL = (0.24, 0.17, 0.09)
HEAD = (0.22, 0.13, 0.07)
LEG = (0.36, 0.26, 0.14)
Y0, Y1 = -0.34, 0.56          # trunk: 3 thoracic + 10 abdominal segments (Haug et al. 2015)
NSEG = 13
HIP = 0.075


def seg_t(y):
    return (y - Y0) / (Y1 - Y0) * NSEG


def body_col(co, n):
    ph = seg_t(co.y) % 1.0
    c = SKIN
    if n.z > -0.1:                                   # sclerotised tergite plate on each segment
        c = nh.lerp(SKIN, PLATE, nh.smoothstep(-0.1, 0.35, n.z) * (1.0 - nh.smoothstep(0.80, 0.92, ph)))
        if abs(co.x) < 0.008:
            c = DORSAL                               # moulting line down the back
    if ph > 0.88 or ph < 0.05:
        c = RING                                     # pale membrane between segments
    elif abs(n.x) > 0.8 and 0.45 < ph < 0.55:
        c = (0.16, 0.12, 0.08)                       # spiracles
    c = nh.lerp(c, ik.darker(c, 0.6), max(0.0, -n.z) * 0.45)
    return nh.lerp(c, (1.0, 1.0, 0.92), max(0.0, n.dot(ik.LIGHT_DIR)) ** 8 * 0.3)


def zc(t):
    """trunk centre-line height: level, the last segments turned slightly up."""
    return HIP + 0.05 + 0.05 * max(0.0, t - 0.82) / 0.18


def build():
    mb = nh.MeshBuilder()
    rows = []
    for i in range(NSEG * 2 + 1):
        t = i / (NSEG * 2)
        y = Y0 + (Y1 - Y0) * t
        # slender: thorax widest (w/L ~0.16), abdomen tapering to a narrow tip
        w = 0.080 - 0.012 * t - 0.036 * max(0.0, t - 0.65) / 0.35
        h = w * 0.95
        ph = (t * NSEG) % 1.0
        bulge = 1.0 + 0.06 * math.sin(math.pi * ph) - 0.04          # each tergite overlaps the next
        rows.append((0, y, zc(t), w * bulge, h * bulge))
    rows = [(0, Y0 - 0.005, zc(0) + 0.005, 0.0, 0.0)] + rows + [(0, Y1 + 0.012, zc(1), 0.0, 0.0)]
    mb.add(ik.body(rows, sides=20, power=2.0, steps=3), body_col)
    # head: prognathous capsule about as tall as the thorax, broadly attached
    hd = ik.shade(HEAD, 0.6, power=12)
    mb.add(nh.uv_ellipsoid((0, -0.395, HIP + 0.05), (0.064, 0.072, 0.060), 16, 10), hd)
    for s in (-1, 1):
        # mandibles and maxillary palps
        mb.add(kit.limb([(s * 0.03, -0.45, HIP + 0.02), (s * 0.03, -0.49, HIP + 0.008), (s * 0.008, -0.50, HIP + 0.004)],
                        [0.013, 0.009, 0.003], sides=6), ik.shade((0.12, 0.07, 0.04), 0.5))
        mb.add(kit.limb([(s * 0.05, -0.44, HIP + 0.01), (s * 0.06, -0.47, HIP - 0.02), (s * 0.06, -0.48, HIP - 0.04)],
                        [0.007, 0.006, 0.004], sides=5), ik.shade(LEG, 0.3))
        # elongate filiform antennae
        ik.antenna(mb, [(s * 0.04, -0.45, HIP + 0.07), (s * 0.07, -0.50, HIP + 0.08), (s * 0.10, -0.56, HIP + 0.06),
                        (s * 0.12, -0.62, HIP + 0.03)], 0.007, 0.003, HEAD, segs=10)
        for k in range(3):  # possible stemmata
            mb.add(nh.uv_ellipsoid((s * 0.055, -0.43 - 0.014 * k, HIP + 0.08 - 0.008 * k), (0.007,) * 3, 6, 4), (0.03, 0.02, 0.02))
    feet = []
    seg = (Y1 - Y0) / NSEG
    # three pairs of robust thoracic legs, longer than the leglets
    for s in (-1, 1):
        for k, y in enumerate((Y0 + seg * 0.5, Y0 + seg * 1.5, Y0 + seg * 2.5)):
            fy = (-0.04, 0.0, 0.04)[k]
            h = Vector((s * 0.05, y, HIP + 0.02))
            kn = Vector((s * 0.12, y + fy * 0.3, HIP + 0.04))
            a = Vector((s * 0.15, y + fy * 0.7, 0.03))
            f = Vector((s * 0.16, y + fy, 0.0))
            ik.leg(mb, [h, kn, a, f], [0.017, 0.015, 0.011, 0.004], LEG, tarsi=2, claw=True)
            feet.append((0, f))
    # slender, clawless leglets on abdominal segments 1-8, sloping back, shrinking rearwards
    for s in (-1, 1):
        for j in range(8):
            y = Y0 + seg * (3.5 + j)
            t = (y - Y0) / (Y1 - Y0)
            ln = 1.0 - 0.04 * j
            h = Vector((s * 0.045, y, zc(t) - 0.035))
            m = Vector((s * 0.095 * ln, y + 0.025, zc(t) * 0.42))
            f = Vector((s * 0.115 * ln, y + 0.065, 0.0))
            mb.add(nh.tube([h, m, f], [0.019, 0.013, 0.004], sides=7), ik.shade(LEG, 0.25))
            feet.append((1 if j < 4 else 2, f))
        # cercus-like pair on the penultimate segment
        y = Y0 + seg * 11.6
        b = Vector((s * 0.025, y, zc(0.9) + 0.01))
        mb.add(nh.tube([b, b + Vector((s * 0.03, 0.05, 0.02)), b + Vector((s * 0.045, 0.10, 0.03))],
                       [0.008, 0.005, 0.0015], sides=5), ik.shade(LEG, 0.25))
    return ik.ground_finish(mb, "Srokalarva", HIP, roughness=0.6, feet=feet)


if __name__ == "__main__":
    nh.run(build, "Srokalarva", **ik.GROUND_VIEWS)
