"""
Procedural brown-hooded (wood) cockroach (Cryptocercus punctulatus) walking, for map
colonies.

A wingless, dark brown woodroach of Appalachian forests, 2-3.8 cm long, that lives
in family groups inside tunnels it chews through rotting logs. It cannot digest wood
on its own: like termites (its closest living relatives) it carries a gut full of
symbiotic protists that break cellulose down for it, and passes them to its young by
feeding them hindgut fluid - which means the whole family lives and feeds together
for years, the female and male both guarding the eggs and nymphs. A plain, flattened
oval body with overlapping plates, short antennae and legs built for digging through
wood rather than running.
Faces -Y, pivot on the ground (feet at z = 0).

Usage:
  blender --background --python tools/blender/cryptocercus_punctulatus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/WoodRoach.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_b3_insects_living_kit as ik  # noqa: E402
from mathutils import Vector  # noqa: E402

DARK = (0.075, 0.045, 0.030)
HOOD = (0.16, 0.10, 0.06)
CHESTNUT = (0.20, 0.11, 0.06)
LEG = (0.14, 0.08, 0.045)
BELLY = 0.026
Y0, Y1 = -0.33, 0.33
EDGES = [0.0, 0.26, 0.355, 0.44] + [0.44 + 0.56 * k / 7 for k in range(1, 8)]


def _seg(t):
    for i in range(len(EDGES) - 1):
        if t <= EDGES[i + 1]:
            return i, (t - EDGES[i]) / (EDGES[i + 1] - EDGES[i])
    return len(EDGES) - 2, 1.0


def _hw(t):
    import math
    if t < 0.13:
        return 0.100 * math.sqrt(max(0.0, 1 - ((0.13 - t) / 0.135) ** 2)) + 0.004
    if t < 0.56:
        return 0.104 + 0.026 * math.sin(math.pi * 0.5 * (t - 0.13) / 0.43)
    return 0.004 + 0.126 * math.sqrt(max(0.0, 1 - ((t - 0.56) / 0.44) ** 1.7))


def _hh(t):
    import math
    if t < 0.26:
        return 0.013 + 0.045 * math.sin(math.pi * 0.5 * min(1.0, t / 0.22)) ** 0.7
    return 0.004 + 0.062 * math.sqrt(max(0.0, 1 - ((t - 0.50) / 0.50) ** 2))


def plates(co, n):
    t = max(0.0, min(1.0, (co.y - Y0) / (Y1 - Y0)))
    i, u = _seg(t)
    c = HOOD if i == 0 else (DARK if i < 3 else nh.lerp(DARK, CHESTNUT, min(1.0, (i - 2) / 6)))
    c = nh.lerp(c, ik.darker(c, 0.5), max(0.0, -n.z) * 0.55)
    return nh.lerp(c, (0.85, 0.72, 0.6), max(0.0, n.dot(ik.LIGHT_DIR)) ** 20 * 0.35)


def build():
    mb = nh.MeshBuilder()
    rows = []
    n = 110
    for k in range(n + 1):
        t = k / n
        i, u = _seg(t)
        step = 1.0 if i == 0 else (0.92 + 0.08 * min(1.0, u / 0.85))
        hw, hh = _hw(t) * (1.0 if i == 0 else 0.97 + 0.03 * step), _hh(t) * step
        if i == 0:
            zc = BELLY + 0.052 - 0.022 * max(0.0, 1 - t / 0.16) ** 2
        else:
            zc = BELLY + max(0.004, _hh(t)) * 0.85
        rows.append((0.0, Y0 + (Y1 - Y0) * t, zc, hw, hh))
    mb.add(ik.body(rows, sides=26, power=2.0, steps=1), plates)
    mb.add(nh.uv_ellipsoid((0, -0.280, BELLY + 0.018), (0.046, 0.040, 0.027), 14, 8), ik.shade(DARK, 0.25))
    for s in (-1, 1):
        ik.compound_eye(mb, (s * 0.036, -0.286, BELLY + 0.023), (0.010, 0.013, 0.013), (0.04, 0.03, 0.02))
        # shorter antennae than a true roach runner's - a sedate log-dweller, not a sprinter
        ik.antenna(mb, [(s * 0.028, -0.325, BELLY + 0.026), (s * 0.08, -0.40, BELLY + 0.06),
                        (s * 0.14, -0.46, BELLY + 0.05)], 0.0055, 0.0025, LEG, segs=16)
    feet = []
    legs = [(-0.16, (0.14, -0.20, 0.054), (0.18, -0.29), 0),
            (-0.02, (0.17, -0.02, 0.058), (0.22, 0.02), 1),
            (0.10, (0.16, 0.16, 0.058), (0.21, 0.29), 2)]
    for s in (-1, 1):
        for y, (kx, ky, kz), (fx, fy), pair in legs:
            hip = Vector((s * 0.048, y, BELLY + 0.011))
            knee = Vector((s * kx, ky, kz))
            ankle = Vector((s * (fx - 0.013), fy - (0.035 if pair == 0 else -0.045 if pair == 2 else 0.0), 0.015))
            foot = Vector((s * fx, fy, 0.0))
            ik.leg(mb, [hip, knee, ankle, foot], [0.023, 0.018, 0.011, 0.0045], LEG, tarsi=4, spines=5,
                   spine_col=(0.09, 0.05, 0.03))
            feet.append((pair, foot))
    for s in (-1, 1):
        mb.add(ik.kit.cone((s * 0.018, Y1 - 0.01, BELLY + 0.011), (s * 0.03, Y1 + 0.018, BELLY + 0.010), 0.007, sides=5),
               CHESTNUT)
    return ik.ground_finish(mb, "WoodRoach", BELLY + 0.011, roughness=0.3, feet=feet)


if __name__ == "__main__":
    nh.run(build, "WoodRoach", **ik.GROUND_VIEWS)
