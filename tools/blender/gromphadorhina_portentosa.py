"""
Procedural Gromphadorhina portentosa (Madagascar hissing cockroach, male) walking, for map
colonies.

One of the largest cockroaches, 5-7.5 cm long and wingless. A flattened oval body of
overlapping glossy plates: a broad, dark chocolate-brown pronotum with two big rounded
"horn" bumps on the male, shielding the head, then thoracic and abdominal segments that
grade from dark brown to chestnut with tan-orange rear edges. Long, thin, curling antennae;
stout, spiny legs. It hisses by forcing air out through breathing pores on its abdomen.
Faces -Y, pivot on the ground (feet at z = 0).

Usage:
  blender --background --python tools/blender/gromphadorhina_portentosa.py -- [--render out.png]

Output: Assets/Resources/Models/Species/HissingCockroach.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_b3_insects_living_kit as ik  # noqa: E402
from mathutils import Vector  # noqa: E402

DARK = (0.12, 0.06, 0.03)
CHESTNUT = (0.36, 0.17, 0.07)
TAN = (0.72, 0.42, 0.16)
LEG = (0.30, 0.15, 0.07)
BASE = 0.05
HIP = BASE + 0.01
Y0, Y1 = -0.14, 0.50


def plates(co, n):
    t = max(0.0, min(1.0, (co.y - Y0) / (Y1 - Y0)))
    seg = (t * 9) % 1.0
    c = nh.lerp(DARK, CHESTNUT, min(1.0, t * 1.4))
    if seg > 0.8 and n.z > -0.2:
        c = TAN                                     # pale rear edge of each plate
    c = nh.lerp(c, ik.darker(c, 0.5), max(0.0, -n.z) * 0.5)
    return nh.lerp(c, (1, 0.9, 0.8), max(0.0, n.dot(ik.LIGHT_DIR)) ** 14 * 0.5)


def build():
    mb = nh.MeshBuilder()
    # segmented body: 9 overlapping plates from the thorax to the tail
    for k in range(9):
        t = k / 8
        y = Y0 + (Y1 - Y0) * t
        w = 0.21 * (1.0 - 0.75 * t ** 2.2) + 0.01
        h = 0.075 * (1.0 - 0.5 * t ** 2)
        mb.add(nh.uv_ellipsoid((0, y, BASE + h * 0.7), (w, 0.06, h), 18, 8), plates)
    # pronotum shield with the male's two bumps
    pro = ik.shade(DARK, 0.7, power=14, hi_col=(0.7, 0.55, 0.45))
    mb.add(nh.uv_ellipsoid((0, -0.22, BASE + 0.05), (0.20, 0.12, 0.065), 20, 10), pro)
    for s in (-1, 1):
        mb.add(nh.uv_ellipsoid((s * 0.06, -0.25, BASE + 0.10), (0.05, 0.05, 0.035), 10, 6), pro)
    # head tucked under the front of the shield
    mb.add(nh.uv_ellipsoid((0, -0.34, BASE + 0.02), (0.06, 0.05, 0.04), 12, 8), ik.shade(DARK, 0.3))
    for s in (-1, 1):
        ik.compound_eye(mb, (s * 0.045, -0.35, BASE + 0.035), (0.014, 0.018, 0.018), (0.04, 0.03, 0.02))
        ik.antenna(mb, [(s * 0.03, -0.38, BASE + 0.04), (s * 0.12, -0.50, BASE + 0.08), (s * 0.24, -0.58, BASE + 0.06),
                        (s * 0.34, -0.56, BASE + 0.03)], 0.007, 0.003, LEG, segs=22)
    feet = []
    legs = [(-0.14, (0.20, -0.20, 0.09), (0.28, -0.30), 0),
            (-0.02, (0.25, 0.00, 0.10), (0.36, 0.06), 1),
            (0.08, (0.24, 0.20, 0.10), (0.30, 0.44), 2)]
    for s in (-1, 1):
        for y, (kx, ky, kz), (fx, fy), pair in legs:
            hip = Vector((s * 0.07, y, HIP))
            knee = Vector((s * kx, ky, BASE + kz))
            ankle = Vector((s * (fx - 0.02), fy - (0.05 if pair == 0 else -0.06 if pair == 2 else 0.0), 0.02))
            foot = Vector((s * fx, fy, 0.0))
            ik.leg(mb, [hip, knee, ankle, foot], [0.024, 0.018, 0.011, 0.005], LEG, tarsi=4, spines=4,
                   spine_col=(0.2, 0.1, 0.05))
            feet.append((pair, foot))
    # short cerci at the tail
    for s in (-1, 1):
        mb.add(ik.kit.cone((s * 0.02, Y1 + 0.03, BASE + 0.03), (s * 0.04, Y1 + 0.07, BASE + 0.03), 0.01, sides=5), CHESTNUT)
    return ik.ground_finish(mb, "HissingCockroach", HIP, roughness=0.35, feet=feet)


if __name__ == "__main__":
    nh.run(build, "HissingCockroach", **ik.GROUND_VIEWS)
