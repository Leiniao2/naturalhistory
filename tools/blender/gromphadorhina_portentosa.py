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

DARK = (0.10, 0.05, 0.03)
CHESTNUT = (0.34, 0.14, 0.05)
TAN = (0.70, 0.36, 0.10)
LEG = (0.22, 0.11, 0.05)
BELLY = 0.028                                      # belly clearance
Y0, Y1 = -0.37, 0.37                               # pronotum front edge .. tail tip
# dorsal plates as fractions of body length: pronotum, meso-, metanotum, 7 abdominal tergites
EDGES = [0.0, 0.25, 0.345, 0.43] + [0.43 + 0.57 * k / 7 for k in range(1, 8)]


def _seg(t):
    """(plate index, position 0..1 inside that plate) at body fraction t."""
    for i in range(len(EDGES) - 1):
        if t <= EDGES[i + 1]:
            return i, (t - EDGES[i]) / (EDGES[i + 1] - EDGES[i])
    return len(EDGES) - 2, 1.0


def _hw(t):
    """Half width: rounded shield front, widest over abdominal segments 2-3, round rear."""
    import math
    if t < 0.12:
        return 0.112 * math.sqrt(max(0.0, 1 - ((0.12 - t) / 0.125) ** 2)) + 0.004
    if t < 0.55:
        return 0.116 + 0.040 * math.sin(math.pi * 0.5 * (t - 0.12) / 0.43)
    return 0.004 + 0.152 * math.sqrt(max(0.0, 1 - ((t - 0.55) / 0.452) ** 1.7))


def _hh(t):
    import math
    if t < 0.25:                                   # pronotum: a low dome, thin at its rim
        return 0.014 + 0.058 * math.sin(math.pi * 0.5 * min(1.0, t / 0.2)) ** 0.7
    return 0.004 + 0.082 * math.sqrt(max(0.0, 1 - ((t - 0.50) / 0.51) ** 2))


def plates(co, n):
    t = max(0.0, min(1.0, (co.y - Y0) / (Y1 - Y0)))
    i, u = _seg(t)
    c = DARK if i < 3 else nh.lerp(nh.lerp(DARK, CHESTNUT, 0.6), CHESTNUT, (i - 3) / 6)
    if i >= 2 and u > 0.62 and n.z > -0.3:
        c = nh.lerp(c, TAN, min(1.0, (u - 0.62) / 0.15) * (0.45 + 0.40 * min(1.0, (i - 2) / 4)))
    c = nh.lerp(c, ik.darker(c, 0.45), max(0.0, -n.z) * 0.6)
    return nh.lerp(c, (1, 0.9, 0.8), max(0.0, n.dot(ik.LIGHT_DIR)) ** 18 * 0.55)


def build():
    mb = nh.MeshBuilder()
    # one lofted, egg-section body; each plate's rear rim overhangs the next one (a step)
    rows = []
    n = 120
    for k in range(n + 1):
        t = k / n
        i, u = _seg(t)
        step = 1.0 if i == 0 else (0.90 + 0.10 * min(1.0, u / 0.85))   # front of plate tucked under
        hw, hh = _hw(t) * (1.0 if i == 0 else 0.97 + 0.03 * step), _hh(t) * step
        if i == 0:
            zc = BELLY + 0.062 - 0.026 * max(0.0, 1 - t / 0.14) ** 2  # shield rim droops over the head
        else:
            zc = BELLY + max(0.004, _hh(t)) * 0.85
        rows.append((0.0, Y0 + (Y1 - Y0) * t, zc, hw, hh))
    mb.add(ik.body(rows, sides=28, power=2.0, steps=1), plates)
    # male pronotal horns: two broad knobs near the front of the shield
    pro = ik.shade(DARK, 0.7, power=16, hi_col=(0.7, 0.55, 0.45))
    for s in (-1, 1):
        mb.add(nh.uv_ellipsoid((s * 0.045, -0.300, BELLY + 0.090), (0.040, 0.060, 0.026), 16, 8), pro)
    # head tucked under the front of the shield, pointing down
    mb.add(nh.uv_ellipsoid((0, -0.315, BELLY + 0.020), (0.050, 0.045, 0.030), 14, 8), ik.shade(DARK, 0.3))
    for s in (-1, 1):
        ik.compound_eye(mb, (s * 0.040, -0.322, BELLY + 0.026), (0.012, 0.016, 0.016), (0.05, 0.035, 0.02))
        ik.antenna(mb, [(s * 0.03, -0.37, BELLY + 0.030), (s * 0.10, -0.47, BELLY + 0.07),
                        (s * 0.20, -0.56, BELLY + 0.06), (s * 0.28, -0.58, BELLY + 0.03)],
                   0.006, 0.0025, LEG, segs=22)
    feet = []
    # short, stout, spiny legs mostly under the body: (hip y, knee, foot, pair)
    legs = [(-0.17, (0.15, -0.22, 0.060), (0.19, -0.33), 0),
            (-0.03, (0.19, -0.02, 0.065), (0.25, 0.02), 1),
            (0.07, (0.18, 0.16, 0.065), (0.23, 0.33), 2)]
    for s in (-1, 1):
        for y, (kx, ky, kz), (fx, fy), pair in legs:
            hip = Vector((s * 0.05, y, BELLY + 0.012))
            knee = Vector((s * kx, ky, kz))
            ankle = Vector((s * (fx - 0.015), fy - (0.04 if pair == 0 else -0.05 if pair == 2 else 0.0), 0.016))
            foot = Vector((s * fx, fy, 0.0))
            ik.leg(mb, [hip, knee, ankle, foot], [0.026, 0.020, 0.012, 0.005], LEG, tarsi=4, spines=6,
                   spine_col=(0.16, 0.08, 0.04))
            feet.append((pair, foot))
    # tiny cerci under the last plate
    for s in (-1, 1):
        mb.add(ik.kit.cone((s * 0.02, Y1 - 0.01, BELLY + 0.012), (s * 0.035, Y1 + 0.02, BELLY + 0.010), 0.008, sides=5), CHESTNUT)
    return ik.ground_finish(mb, "HissingCockroach", BELLY + 0.012, roughness=0.3, feet=feet)


if __name__ == "__main__":
    nh.run(build, "HissingCockroach", **ik.GROUND_VIEWS)
