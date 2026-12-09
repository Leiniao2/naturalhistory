"""
Procedural Macrotermes bellicosus (fungus-farming termite, major soldier) walking, for map
colonies.

A big termite soldier about 1.5 cm long: a large, hard, oblong orange-brown head carrying a
pair of long, black, sickle-shaped crossing mandibles; short beaded antennae and no eyes; a
small thorax with narrow plates and a soft, plump, pale cream abdomen showing dark gut
contents through its thin skin; short pale legs.
Faces -Y, pivot on the ground (feet at z = 0).

Usage:
  blender --background --python tools/blender/macrotermes_bellicosus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/FungusTermite.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_b3_insects_living_kit as ik  # noqa: E402
import nh_b4_hemimetabola_kit as hk  # noqa: E402
from mathutils import Vector  # noqa: E402

HEAD = (0.72, 0.38, 0.12)
JAW = (0.08, 0.05, 0.03)
CREAM = (0.90, 0.84, 0.70)
GUT = (0.45, 0.36, 0.26)
LEG = (0.85, 0.74, 0.55)
BASE = 0.06
HIP = BASE + 0.02


def abdo_col(co, n):
    c = CREAM
    if abs(co.x) < 0.06 and n.z > 0.3 and 0.05 < co.y < 0.32:
        c = nh.lerp(CREAM, GUT, 0.55)               # dark gut seen through the skin
    if (co.y * 22) % 1.0 < 0.12 and n.z > -0.2:
        c = ik.darker(c, 0.85)
    c = nh.lerp(c, ik.darker(c, 0.6), max(0.0, -n.z) * 0.5)
    return nh.lerp(c, (1, 1, 1), max(0.0, n.dot(ik.LIGHT_DIR)) ** 8 * 0.4)


def build():
    mb = nh.MeshBuilder()
    # plump pale abdomen
    mb.add(ik.body([(0, -0.02, BASE + 0.07, 0.0, 0.0), (0, 0.0, BASE + 0.07, 0.08, 0.06),
                    (0, 0.12, BASE + 0.08, 0.12, 0.08), (0, 0.26, BASE + 0.075, 0.11, 0.075),
                    (0, 0.36, BASE + 0.06, 0.05, 0.045), (0, 0.39, BASE + 0.06, 0.0, 0.0)], sides=16, steps=6), abdo_col)
    # thorax plates
    for y, w in ((-0.15, 0.065), (-0.09, 0.06), (-0.035, 0.07)):
        mb.add(nh.uv_ellipsoid((0, y, BASE + 0.05), (w, 0.035, 0.035), 12, 6), ik.shade(LEG, 0.3))
    # big oblong head
    mb.add(ik.body([(0, -0.44, BASE + 0.07, 0.0, 0.0), (0, -0.43, BASE + 0.07, 0.08, 0.05),
                    (0, -0.38, BASE + 0.075, 0.105, 0.065), (0, -0.25, BASE + 0.075, 0.11, 0.07),
                    (0, -0.19, BASE + 0.065, 0.08, 0.055), (0, -0.17, BASE + 0.06, 0.0, 0.0)], sides=16, steps=4),
           ik.shade(HEAD, 0.55, power=12))
    for s in (-1, 1):
        # long sickle mandibles, crossing at the tips
        pts = [Vector((s * 0.04, -0.43, BASE + 0.06)), Vector((s * 0.05, -0.52, BASE + 0.06)),
               Vector((s * 0.03, -0.60, BASE + 0.06)), Vector((-s * 0.02, -0.64, BASE + 0.06))]
        mb.add(nh.tube(pts, [0.022, 0.016, 0.01, 0.004], sides=8), ik.shade(JAW, 0.5, power=12))
        ik.antenna(mb, [(s * 0.08, -0.42, BASE + 0.08), (s * 0.15, -0.48, BASE + 0.10), (s * 0.20, -0.53, BASE + 0.08)],
                   0.012, 0.01, LEG, segs=9)
    feet = hk.six_legs(mb, [
        ((0.05, -0.16), (0.14, -0.22, BASE + 0.05), (0.18, -0.30, 0.02), (0.19, -0.34), 0),
        ((0.05, -0.09), (0.15, -0.06, BASE + 0.05), (0.19, -0.02, 0.02), (0.21, 0.0), 1),
        ((0.05, -0.03), (0.15, 0.10, BASE + 0.05), (0.18, 0.20, 0.02), (0.19, 0.26), 2),
    ], HIP, LEG, radii=(0.016, 0.013, 0.008, 0.005), tarsi=3)
    return ik.ground_finish(mb, "FungusTermite", HIP, roughness=0.4, feet=feet)


if __name__ == "__main__":
    nh.run(build, "FungusTermite", **ik.GROUND_VIEWS)
