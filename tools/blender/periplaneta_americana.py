"""
Procedural American cockroach (Periplaneta americana) walking, for map colonies.

The largest common cockroach, 3-5 cm long: a flattened, glossy reddish-brown oval
body with a pale yellow margin round the pronotal shield (its clearest field mark),
long thread-like antennae and a pair of long cerci at the tip of the abdomen. Unlike
the wingless Madagascar hissing cockroach, it carries a pair of long leathery
forewings folded flat over the abdomen, reaching almost to its tip (it can make
short, clumsy flights, though it relies on running). One of the fastest-running
insects, it can sprint at over a metre a second on its long, spiny legs.
Faces -Y, pivot on the ground (feet at z = 0).

Usage:
  blender --background --python tools/blender/periplaneta_americana.py -- [--render out.png]

Output: Assets/Resources/Models/Species/AmericanCockroach.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_b3_insects_living_kit as ik  # noqa: E402
from mathutils import Vector  # noqa: E402

RUST = (0.42, 0.17, 0.06)
DARK = (0.22, 0.08, 0.03)
MARGIN = (0.80, 0.62, 0.28)        # the pale yellow halo round the pronotum
LEG = (0.30, 0.13, 0.05)
WING = (0.46, 0.22, 0.08)
BELLY = 0.030
Y0, Y1 = -0.40, 0.40
EDGES = [0.0, 0.22, 0.30, 0.37] + [0.37 + 0.63 * k / 7 for k in range(1, 8)]


def _seg(t):
    for i in range(len(EDGES) - 1):
        if t <= EDGES[i + 1]:
            return i, (t - EDGES[i]) / (EDGES[i + 1] - EDGES[i])
    return len(EDGES) - 2, 1.0


def _hw(t):
    if t < 0.10:
        return 0.098 * math.sqrt(max(0.0, 1 - ((0.10 - t) / 0.105) ** 2)) + 0.004
    if t < 0.50:
        return 0.100 + 0.030 * math.sin(math.pi * 0.5 * (t - 0.10) / 0.40)
    return 0.006 + 0.128 * math.sqrt(max(0.0, 1 - ((t - 0.50) / 0.50) ** 1.8))


def _hh(t):
    if t < 0.22:
        return 0.012 + 0.044 * math.sin(math.pi * 0.5 * min(1.0, t / 0.18)) ** 0.7
    return 0.004 + 0.058 * math.sqrt(max(0.0, 1 - ((t - 0.46) / 0.54) ** 2))


def plates(co, n):
    t = max(0.0, min(1.0, (co.y - Y0) / (Y1 - Y0)))
    i, u = _seg(t)
    c = RUST if i >= 2 else nh.lerp(DARK, RUST, 0.6)
    if i == 0 and u > 0.40 and n.z > -0.2:  # the pale margin round the pronotal shield
        c = nh.lerp(c, MARGIN, min(1.0, (u - 0.40) / 0.40))
    c = nh.lerp(c, ik.darker(c, 0.45), max(0.0, -n.z) * 0.6)
    return nh.lerp(c, (1, 0.85, 0.7), max(0.0, n.dot(ik.LIGHT_DIR)) ** 20 * 0.6)


def build():
    mb = nh.MeshBuilder()
    rows = []
    n = 120
    for k in range(n + 1):
        t = k / n
        i, u = _seg(t)
        step = 1.0 if i == 0 else (0.92 + 0.08 * min(1.0, u / 0.85))
        hw, hh = _hw(t) * (1.0 if i == 0 else 0.97 + 0.03 * step), _hh(t) * step
        if i == 0:
            zc = BELLY + 0.052 - 0.022 * max(0.0, 1 - t / 0.14) ** 2
        else:
            zc = BELLY + max(0.004, _hh(t)) * 0.85
        rows.append((0.0, Y0 + (Y1 - Y0) * t, zc, hw, hh))
    mb.add(ik.body(rows, sides=26, power=2.0, steps=1), plates)
    # head tucked under the front of the shield, pointing down
    mb.add(nh.uv_ellipsoid((0, -0.335, BELLY + 0.016), (0.044, 0.040, 0.026), 14, 8), ik.shade(DARK, 0.3))
    for s in (-1, 1):
        ik.compound_eye(mb, (s * 0.034, -0.342, BELLY + 0.022), (0.011, 0.014, 0.014), (0.05, 0.03, 0.02))
        ik.antenna(mb, [(s * 0.025, -0.39, BELLY + 0.026), (s * 0.09, -0.52, BELLY + 0.08),
                        (s * 0.18, -0.68, BELLY + 0.09), (s * 0.26, -0.80, BELLY + 0.05)],
                   0.0048, 0.002, LEG, segs=26)
    # folded forewings (tegmina), swept back to lie flat along the abdomen, reaching almost to its tip
    def wing_col(u, v):
        return nh.lerp(WING, DARK, 0.25 * max(0.0, math.sin(u * 14.0)) * (v > 0.1))
    ik.place_wing(mb, lambda: ik.wing(0.74, ik.ellipse_chord(0.135, offset=0.08, tip_round=0.3, root=0.6),
                                      wing_col, nu=20, nv=6, thickness=0.006),
                  hinge=(0.045, -0.26, BELLY + 0.060), sweep=84, lift=4, pitch=0, both=True)
    feet = []
    legs = [(-0.20, (0.15, -0.25, 0.052), (0.20, -0.37), 0),
            (-0.04, (0.19, -0.03, 0.056), (0.26, 0.03), 1),
            (0.10, (0.18, 0.19, 0.056), (0.24, 0.38), 2)]
    for s in (-1, 1):
        for y, (kx, ky, kz), (fx, fy), pair in legs:
            hip = Vector((s * 0.045, y, BELLY + 0.010))
            knee = Vector((s * kx, ky, kz))
            ankle = Vector((s * (fx - 0.015), fy - (0.05 if pair == 0 else -0.06 if pair == 2 else 0.0), 0.014))
            foot = Vector((s * fx, fy, 0.0))
            ik.leg(mb, [hip, knee, ankle, foot], [0.022, 0.017, 0.010, 0.004], LEG, tarsi=4, spines=5,
                   spine_col=(0.16, 0.07, 0.03))
            feet.append((pair, foot))
    for s in (-1, 1):  # long cerci
        pts = [Vector((s * 0.015, Y1 - 0.02, BELLY + 0.012)), Vector((s * 0.05, Y1 + 0.06, BELLY + 0.014)),
               Vector((s * 0.09, Y1 + 0.13, BELLY + 0.010))]
        mb.add(nh.tube(pts, [0.009, 0.006, 0.0], sides=5), DARK)
    return ik.ground_finish(mb, "AmericanCockroach", BELLY + 0.010, roughness=0.3, feet=feet)


if __name__ == "__main__":
    nh.run(build, "AmericanCockroach", **ik.GROUND_VIEWS)
