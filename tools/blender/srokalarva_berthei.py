"""
Procedural Srokalarva berthei (Late Carboniferous, ~311 Ma): one of the oldest known larvae of an
insect with complete metamorphosis. A soft, caterpillar-like grub: a small dark head with chewing
mouthparts and short antennae, three pairs of short jointed legs behind it and stubby leg-like
appendages under each abdominal segment. Drawn as a pale olive grub with darker segment rings.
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

SKIN = (0.62, 0.60, 0.40)
RING = (0.36, 0.33, 0.20)
DORSAL = (0.30, 0.26, 0.16)
HEAD = (0.22, 0.13, 0.07)
LEG = (0.30, 0.20, 0.10)
Y0, Y1 = -0.36, 0.50
NSEG = 12
HIP = 0.045


def body_col(co, n):
    t = (co.y - Y0) / (Y1 - Y0)
    ph = (t * NSEG) % 1.0
    c = SKIN
    if ph < 0.22 or ph > 0.94:
        c = RING                                     # dark fold between segments
    elif co.z > 0.16 and abs(co.x) < 0.03:
        c = DORSAL                                   # dark line down the back
    elif abs(n.x) > 0.75 and 0.45 < ph < 0.6:
        c = (0.18, 0.15, 0.10)                       # breathing pores along the sides
    c = nh.lerp(c, ik.darker(c, 0.6), max(0.0, -n.z) * 0.45)
    return nh.lerp(c, (1.0, 1.0, 0.92), max(0.0, n.dot(ik.LIGHT_DIR)) ** 8 * 0.3)


def build():
    mb = nh.MeshBuilder()
    rows = []
    for i in range(NSEG + 1):
        t = i / NSEG
        y = Y0 + (Y1 - Y0) * t
        w = 0.085 + 0.02 * math.sin(math.pi * min(1.0, t * 1.2)) - (0.05 * max(0.0, t - 0.8) / 0.2)
        h = w * 0.95
        bulge = 1.0 + 0.16 * math.cos(t * NSEG * 2 * math.pi)  # soft segment bulges
        rows.append((0, y, HIP + h, w * bulge, h * bulge))
    rows = [(0, Y0 - 0.01, HIP + 0.10, 0.0, 0.0)] + rows + [(0, Y1 + 0.02, HIP + 0.06, 0.0, 0.0)]
    mb.add(ik.body(rows, sides=20, power=2.0, steps=4), body_col)
    # head: small, rounded, dark and glossy, slightly lowered
    hd = ik.shade(HEAD, 0.6, power=12)
    mb.add(nh.uv_ellipsoid((0, -0.42, HIP + 0.085), (0.075, 0.07, 0.07), 14, 10), hd)
    for s in (-1, 1):
        mb.add(kit.limb([(s * 0.025, -0.47, HIP + 0.05), (s * 0.028, -0.495, HIP + 0.035), (s * 0.01, -0.505, HIP + 0.03)],
                        [0.011, 0.008, 0.003], sides=6), ik.shade((0.12, 0.07, 0.04), 0.5))
        ik.antenna(mb, [(s * 0.045, -0.47, HIP + 0.11), (s * 0.07, -0.51, HIP + 0.13), (s * 0.09, -0.54, HIP + 0.13)],
                   0.007, 0.005, HEAD, segs=4)
        for k in range(3):  # stemmata (simple eyes)
            mb.add(nh.uv_ellipsoid((s * 0.06, -0.44 - 0.018 * k, HIP + 0.11 - 0.01 * k), (0.008,) * 3, 6, 4), (0.03, 0.02, 0.02))
    feet = []
    # three pairs of true legs under the thorax (front third)
    for s in (-1, 1):
        for y in (-0.33, -0.27, -0.21):
            h = Vector((s * 0.06, y, HIP + 0.03))
            k = Vector((s * 0.11, y - 0.01, HIP + 0.01))
            a = Vector((s * 0.12, y - 0.02, 0.012))
            f = Vector((s * 0.12, y - 0.035, 0.0))
            ik.leg(mb, [h, k, a, f], [0.016, 0.014, 0.010, 0.005], LEG, tarsi=1, claw=True)
            feet.append((0, f))
    # stubby abdominal leglets (middle and hind thirds)
    for s in (-1, 1):
        for y in (-0.03, 0.05, 0.13, 0.21, 0.29, 0.37):
            pair = 1 if y < 0.2 else 2
            h = Vector((s * 0.06, y, HIP + 0.02))
            f = Vector((s * 0.08, y, 0.0))
            mb.add(nh.tube([h, h.lerp(f, 0.5), f], [0.03, 0.026, 0.02], sides=7), ik.shade(SKIN, 0.2))
            mb.add(nh.uv_ellipsoid(f + Vector((0, 0, 0.004)), (0.018, 0.018, 0.006), 6, 4), RING)
            feet.append((pair, f))
    return ik.ground_finish(mb, "Srokalarva", HIP, roughness=0.6, feet=feet)


if __name__ == "__main__":
    nh.run(build, "Srokalarva", **ik.GROUND_VIEWS)
