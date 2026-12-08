"""
Procedural Gerris lacustris (common pond skater, Europe) standing on the water surface, for
map colonies.

A slim water strider about 1 cm long, dark brown-black above with a pale line along the
edge of the body, silvery hairs below. The short front legs, held forward, catch insects
that fall onto the water; the very long, thin middle legs row it across the surface and the
hind legs steer, their water-repellent hairy tips resting in little dimples of the surface
film. Large dark eyes, four-segmented antennae, wings folded flat on the back.
Faces -Y, pivot on the water surface (feet at z = 0).

Usage:
  blender --background --python tools/blender/gerris_lacustris.py -- [--render out.png]

Output: Assets/Resources/Models/Species/PondSkater.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_jur_kit as kit  # noqa: E402
import nh_b3_insects_living_kit as ik  # noqa: E402
from mathutils import Vector  # noqa: E402

DARK = (0.10, 0.08, 0.06)
EDGE = (0.70, 0.62, 0.42)
SILVER = (0.70, 0.72, 0.74)
LEG = (0.14, 0.11, 0.08)
BASE = 0.08


def body_col(co, n):
    if n.z < -0.3:
        return nh.lerp(SILVER, (0.5, 0.52, 0.55), 0.3)
    c = DARK
    if 0.2 > n.z > -0.3 and co.y < 0.2:
        c = EDGE                                      # pale side margin
    return nh.lerp(c, (0.8, 0.8, 0.8), max(0.0, n.dot(ik.LIGHT_DIR)) ** 10 * 0.35)


def build():
    mb = nh.MeshBuilder()
    rows = [(0, -0.30, BASE + 0.03, 0.0, 0.0), (0, -0.29, BASE + 0.03, 0.035, 0.03), (0, -0.24, BASE + 0.035, 0.04, 0.035),
            (0, -0.20, BASE + 0.035, 0.03, 0.03), (0, -0.12, BASE + 0.04, 0.05, 0.035), (0, 0.02, BASE + 0.04, 0.06, 0.04),
            (0, 0.20, BASE + 0.035, 0.05, 0.03), (0, 0.32, BASE + 0.03, 0.03, 0.02), (0, 0.36, BASE + 0.025, 0.0, 0.0)]
    mb.add(ik.body(rows, sides=14), body_col)
    # folded wings as a darker flat plate over the abdomen
    mb.add(nh.uv_ellipsoid((0, 0.12, BASE + 0.07), (0.045, 0.18, 0.008), 12, 6), ik.shade((0.16, 0.13, 0.10), 0.4))
    for s in (-1, 1):
        ik.compound_eye(mb, (s * 0.035, -0.255, BASE + 0.045), (0.02, 0.025, 0.022), (0.08, 0.06, 0.05))
        ik.antenna(mb, [(s * 0.02, -0.29, BASE + 0.05), (s * 0.05, -0.36, BASE + 0.08), (s * 0.08, -0.45, BASE + 0.07)],
                   0.006, 0.005, LEG, segs=4)
        # short raptorial front legs held forward
        hip = Vector((s * 0.03, -0.17, BASE + 0.01))
        knee = Vector((s * 0.09, -0.24, BASE + 0.03))
        ankle = Vector((s * 0.08, -0.34, 0.01))
        ik.leg(mb, [hip, knee, ankle, ankle + Vector((0, -0.03, -0.01))], [0.012, 0.01, 0.008, 0.004], LEG, tarsi=2, claw=False)
        # very long middle legs (oars), splayed forward-out
        hip = Vector((s * 0.05, -0.05, BASE + 0.01))
        knee = Vector((s * 0.36, -0.20, BASE + 0.10))
        ankle = Vector((s * 0.68, -0.30, 0.01))
        foot = Vector((s * 0.85, -0.32, 0.0))
        ik.leg(mb, [hip, knee, ankle, foot], [0.011, 0.009, 0.006, 0.004], LEG, tarsi=2, claw=False)
        # long hind legs trailing back-out
        hip = Vector((s * 0.05, 0.02, BASE + 0.01))
        knee = Vector((s * 0.28, 0.24, BASE + 0.08))
        ankle = Vector((s * 0.46, 0.56, 0.01))
        foot = Vector((s * 0.50, 0.66, 0.0))
        ik.leg(mb, [hip, knee, ankle, foot], [0.010, 0.008, 0.006, 0.004], LEG, tarsi=2, claw=False)
        # dimples in the surface film under the feet
        for f in (Vector((s * 0.80, -0.315, 0.0)), Vector((s * 0.49, 0.64, 0.0)), Vector((s * 0.08, -0.355, 0.0))):
            mb.add(nh.uv_ellipsoid(f, (0.035, 0.035, 0.004), 10, 4), (0.62, 0.74, 0.80))
    return ik.ground_finish(mb, "PondSkater", BASE, roughness=0.4)


if __name__ == "__main__":
    nh.run(build, "PondSkater", **ik.WATER_VIEWS)
