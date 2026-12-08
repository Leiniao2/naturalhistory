"""
Procedural Schistocerca gregaria (desert locust, gregarious phase) in flight, for map swarms.

A large grasshopper, 6-8 cm long. Swarming adults turn bright yellow when mature: a long
cylindrical yellow body, a saddle-shaped pronotum, a blunt head with big brown eyes and short
thread-like antennae. In flight the long narrow forewings (tegmina), brownish and speckled
with dark spots, are held out ahead of the broad, clear, fan-shaped hindwings that do most
of the work; the big jumping hind legs trail folded under the abdomen.
Faces -Y, pivot at the body centre (flier).

Usage:
  blender --background --python tools/blender/schistocerca_gregaria.py -- [--render out.png]

Output: Assets/Resources/Models/Species/DesertLocust.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_jur_kit as kit  # noqa: E402
import nh_b3_insects_living_kit as ik  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

YELLOW = (0.86, 0.70, 0.16)
YELLOW_DARK = (0.62, 0.45, 0.10)
BROWN = (0.40, 0.28, 0.12)
TEGMEN = (0.62, 0.50, 0.30)
SPOT = (0.22, 0.14, 0.06)
HIND = (0.86, 0.86, 0.78)
VEIN = (0.35, 0.28, 0.16)
EYE = (0.30, 0.18, 0.08)


def body_col(co, n):
    c = nh.lerp(YELLOW, YELLOW_DARK, max(0.0, -n.z) * 0.6)
    if co.y > 0.05 and (co.y * 30) % 1.0 < 0.15:
        c = nh.lerp(c, BROWN, 0.5)                 # segment margins
    return nh.lerp(c, (1, 1, 0.9), max(0.0, n.dot(ik.LIGHT_DIR)) ** 10 * 0.4)


def tegmen_col(u, v):
    c = nh.lerp(TEGMEN, (0.78, 0.66, 0.42), v * 0.5)
    f = noise.noise(Vector((u * 14, v * 6, 1.7)))
    if f > 0.3 and u > 0.15:
        c = SPOT
    return c


def hind_col(u, v):
    return nh.lerp(HIND, (0.70, 0.72, 0.62), u * 0.4)


def build():
    mb = nh.MeshBuilder()
    # body: head, thorax, long abdomen
    mb.add(ik.body([(0, -0.40, 0.0, 0.0, 0.0), (0, -0.39, 0.0, 0.045, 0.055), (0, -0.33, 0.01, 0.065, 0.075),
                    (0, -0.22, 0.01, 0.075, 0.08), (0, -0.08, 0.0, 0.07, 0.07), (0, 0.10, -0.01, 0.055, 0.055),
                    (0, 0.30, -0.02, 0.042, 0.042), (0, 0.42, -0.025, 0.02, 0.02), (0, 0.44, -0.025, 0.0, 0.0)],
                   sides=16, power=2.0), body_col)
    # pronotum saddle
    mb.add(ik.body([(0, -0.30, 0.02, 0.0, 0.0), (0, -0.29, 0.02, 0.078, 0.085), (0, -0.20, 0.025, 0.085, 0.09),
                    (0, -0.15, 0.03, 0.0, 0.0)], sides=16, power=2.4), body_col)
    for s in (-1, 1):
        ik.compound_eye(mb, (s * 0.05, -0.36, 0.03), (0.022, 0.03, 0.035), EYE, (0.75, 0.55, 0.35))
        ik.antenna(mb, [(s * 0.02, -0.40, 0.04), (s * 0.05, -0.47, 0.07), (s * 0.09, -0.53, 0.08)], 0.006, 0.004, BROWN, segs=10)
        # big jumping hind legs folded along the abdomen
        hip = Vector((s * 0.05, -0.06, -0.05))
        knee = Vector((s * 0.08, 0.26, 0.0))
        ankle = Vector((s * 0.07, 0.0, -0.09))
        mb.add(kit.limb([hip, hip.lerp(knee, 0.4) + Vector((s * 0.01, 0, -0.01)), knee], [0.03, 0.035, 0.012], sides=8),
               ik.shade(YELLOW, 0.3))
        mb.add(nh.tube([knee, ankle], [0.01, 0.008], sides=6), ik.shade((0.75, 0.40, 0.12), 0.2))
        mb.add(nh.tube([ankle, ankle + Vector((0, 0.06, -0.01))], [0.007, 0.005], sides=5), BROWN)
        # front and middle legs tucked up
        for y, d in ((-0.25, -0.06), (-0.16, 0.02)):
            h = Vector((s * 0.04, y, -0.05))
            k = h + Vector((s * 0.06, d, -0.03))
            a = k + Vector((s * 0.01, 0.06, -0.04))
            ik.leg(mb, [h, k, a, a + Vector((0, 0.04, -0.01))], [0.01, 0.009, 0.007, 0.004], YELLOW_DARK, tarsi=2, claw=False)
    # hindwings: broad clear fans
    ik.place_wing(mb, lambda: ik.wing(0.62, ik.ellipse_chord(0.36, offset=0.15, tip_round=0.4, root=0.35, skew=0.2),
                                      hind_col, nu=14, nv=7, veins=[[(0, 0.1 + 0.12 * k), (1.0 - 0.06 * k, 0.1 + 0.16 * k)] for k in range(6)],
                                      vein_col=VEIN, vein_w=0.0025),
                  hinge=(0.05, -0.12, 0.05), sweep=12, lift=8)
    # forewings: long narrow speckled tegmina, held ahead
    ik.place_wing(mb, lambda: ik.wing(0.66, ik.ellipse_chord(0.11, offset=0.4, tip_round=0.3, root=0.6),
                                      tegmen_col, nu=14, nv=4, veins=[[(0, 0.3), (1, 0.3)], [(0, 0.6), (0.95, 0.6)]],
                                      vein_col=VEIN, vein_w=0.003),
                  hinge=(0.05, -0.20, 0.06), sweep=-6, lift=10)
    return ik.flier_finish(mb, "DesertLocust", roughness=0.5)


if __name__ == "__main__":
    nh.run(build, "DesertLocust", **ik.FLIER_VIEWS)
