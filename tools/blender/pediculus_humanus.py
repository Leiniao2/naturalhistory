"""
Procedural Pediculus humanus (human louse) clinging and walking, for map colonies.

A flat, wingless insect 2-4 mm long: a small, cone-shaped head with short five-segmented
antennae and tiny eyes, a compact thorax, and a broad, flat, oval abdomen with scalloped,
lobed edges and a dark spot (spiracle plate) on each lobe; translucent greyish-tan, with the
reddish-brown gut (a blood meal) showing in the middle; three pairs of short, stout legs,
each ending in one big curved claw for gripping hairs.
Faces -Y, pivot on the ground (feet at z = 0).

Usage:
  blender --background --python tools/blender/pediculus_humanus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/HumanLouse.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_jur_kit as kit  # noqa: E402
import nh_b3_insects_living_kit as ik  # noqa: E402
import nh_b4_hemimetabola_kit as hk  # noqa: E402
from mathutils import Vector  # noqa: E402

TAN = (0.74, 0.66, 0.52)
GREY = (0.60, 0.56, 0.48)
GUT = (0.45, 0.14, 0.08)
SPOT = (0.22, 0.15, 0.10)
LEG = (0.66, 0.56, 0.40)
CLAW = (0.25, 0.16, 0.08)
BASE = 0.055   # flat louse: body low between the short legs (photos: Male human head louse, YPM IZ 093603)
HIP = BASE + 0.0


def abdo_col(co, n):
    c = nh.lerp(TAN, GREY, 0.3)
    if (co.x / 0.12) ** 2 + ((co.y - 0.12) / 0.16) ** 2 < 1.0 and n.z > 0.0:
        c = nh.lerp(c, GUT, 0.75)
    c = nh.lerp(c, ik.darker(c, 0.6), max(0.0, -n.z) * 0.5)
    return nh.lerp(c, (1, 1, 1), max(0.0, n.dot(ik.LIGHT_DIR)) ** 10 * 0.5)


def build():
    mb = nh.MeshBuilder()
    # broad flat oval abdomen of lobed segments
    for k in range(7):
        t = k / 6
        y = -0.02 + 0.40 * t
        w = 0.20 * math.sin(math.pi * (0.25 + 0.7 * t)) + 0.02
        mb.add(nh.uv_ellipsoid((0, y, BASE + 0.04), (w, 0.072, 0.034), 18, 8), abdo_col)
        for s in (-1, 1):
            mb.add(nh.uv_ellipsoid((s * (w - 0.012), y, BASE + 0.045), (0.016, 0.016, 0.01), 6, 4), SPOT)
    # compact thorax, cone-shaped head
    mb.add(nh.uv_ellipsoid((0, -0.11, BASE + 0.05), (0.11, 0.08, 0.045), 14, 8), ik.shade(TAN, 0.4))
    mb.add(ik.body([(0, -0.32, BASE + 0.05, 0.0, 0.0), (0, -0.31, BASE + 0.05, 0.03, 0.025),
                    (0, -0.25, BASE + 0.055, 0.06, 0.035), (0, -0.18, BASE + 0.055, 0.065, 0.04),
                    (0, -0.16, BASE + 0.055, 0.0, 0.0)], sides=12, steps=4), ik.shade(TAN, 0.4))
    for s in (-1, 1):
        ik.compound_eye(mb, (s * 0.06, -0.22, BASE + 0.06), (0.012, 0.012, 0.012), SPOT)
        ik.antenna(mb, [(s * 0.045, -0.27, BASE + 0.06), (s * 0.09, -0.32, BASE + 0.07), (s * 0.12, -0.36, BASE + 0.06)],
                   0.013, 0.01, LEG, segs=5)
    # short stout legs with one big curved claw each
    feet = []
    for s in (-1, 1):
        for pair, (hy, fy) in enumerate(((-0.15, -0.24), (-0.10, -0.03), (-0.06, 0.24))):
            hip = Vector((s * 0.08, hy, HIP))
            # short stout legs: femur out sideways, thick tibia down to a big claw
            knee = Vector((s * 0.17, (hy * 2 + fy) / 3, BASE + 0.06))
            ankle = Vector((s * 0.21, fy * 0.85, 0.035))
            mb.add(kit.limb([hip, knee], [0.042, 0.036], sides=8), ik.shade(LEG, 0.35))
            mb.add(kit.limb([knee, ankle], [0.036, 0.03], sides=8), ik.shade(LEG, 0.35))
            mb.add(nh.uv_ellipsoid(tuple(knee), (0.036, 0.036, 0.036), 6, 4), ik.darker(LEG, 0.8))
            claw = [ankle, ankle + Vector((s * 0.045, 0.0, 0.025)), ankle + Vector((s * 0.06, 0.0, -0.02)),
                    ankle + Vector((s * 0.02, 0.0, -0.035))]
            mb.add(nh.tube(claw, [0.02, 0.016, 0.01, 0.003], sides=6), ik.shade(CLAW, 0.4))
            feet.append((pair, ankle + Vector((s * 0.02, 0.0, -0.035))))
    return ik.ground_finish(mb, "HumanLouse", HIP, roughness=0.4, feet=feet)


if __name__ == "__main__":
    nh.run(build, "HumanLouse", **ik.GROUND_VIEWS)
