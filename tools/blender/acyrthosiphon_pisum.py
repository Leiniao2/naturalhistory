"""
Procedural Acyrthosiphon pisum (pea aphid, wingless summer female) on its legs, for map colonies.

A soft, pear-shaped, pale-green bug 3-4 mm long: a small head with red eyes and very long
thin antennae swept back, a plump abdomen with two long pale tubes (siphunculi) sticking up and
back from the rear, a short tail (cauda), long slender pale legs with dark joints, and the
sucking beak folded under the head.
Faces -Y, pivot on the ground (feet at z = 0).

Usage:
  blender --background --python tools/blender/acyrthosiphon_pisum.py -- [--render out.png]

Output: Assets/Resources/Models/Species/PeaAphid.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_b3_insects_living_kit as ik  # noqa: E402
import nh_b4_hemimetabola_kit as hk  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

GREEN = (0.53, 0.77, 0.34)
GREEN_D = (0.30, 0.52, 0.18)
PALE = (0.72, 0.82, 0.55)
DARKTIP = (0.15, 0.13, 0.08)
EYE = (0.65, 0.08, 0.06)
BASE = 0.10
HIP = BASE + 0.03


def body_col(co, n):
    c = nh.lerp(GREEN, GREEN_D, max(0.0, -n.z) * 0.6)
    c = nh.lerp(c, PALE, 0.25 * max(0.0, noise.noise(Vector(co) * 18)))
    if -0.10 < co.y < 0.30 and ((co.y + 0.10) * 22.0) % 1.0 < 0.14:
        c = nh.lerp(c, GREEN_D, 0.35)                 # faint lines between the abdominal segments
    return nh.lerp(c, (0.95, 1.0, 0.85), max(0.0, n.dot(ik.LIGHT_DIR)) ** 8 * 0.55)


def build():
    mb = nh.MeshBuilder()
    # small head + thorax, plump pear-shaped abdomen
    mb.add(ik.body([(0, -0.30, BASE + 0.06, 0.0, 0.0), (0, -0.29, BASE + 0.06, 0.045, 0.042),
                    (0, -0.24, BASE + 0.065, 0.058, 0.052), (0, -0.16, BASE + 0.075, 0.08, 0.068),
                    (0, -0.04, BASE + 0.095, 0.125, 0.105), (0, 0.10, BASE + 0.10, 0.14, 0.115),
                    (0, 0.22, BASE + 0.09, 0.11, 0.095), (0, 0.31, BASE + 0.07, 0.05, 0.05),
                    (0, 0.34, BASE + 0.065, 0.0, 0.0)], sides=18, steps=6), body_col)
    # cauda: a long pale finger under the siphunculi
    mb.add(nh.tube([(0, 0.30, BASE + 0.065), (0, 0.36, BASE + 0.06), (0, 0.41, BASE + 0.065)], [0.022, 0.015, 0.0],
                   sides=8), ik.shade(GREEN, 0.3))
    for s in (-1, 1):
        ik.compound_eye(mb, (s * 0.045, -0.27, BASE + 0.08), (0.018, 0.02, 0.02), EYE, (0.95, 0.5, 0.4))
        # very long antennae swept back over the body
        ik.antenna(mb, [(s * 0.02, -0.30, BASE + 0.09), (s * 0.08, -0.36, BASE + 0.20), (s * 0.18, -0.26, BASE + 0.28),
                        (s * 0.30, -0.05, BASE + 0.30), (s * 0.36, 0.12, BASE + 0.26)], 0.008, 0.004, PALE, segs=18)
        # siphunculi: two long tubes pointing up and back, dark tipped
        # long, slender, pale, pointing back and a little up and out, only the very tip dark
        root = Vector((s * 0.075, 0.17, BASE + 0.15))
        mid = Vector((s * 0.12, 0.33, BASE + 0.20))
        tip = Vector((s * 0.13, 0.37, BASE + 0.21))
        mb.add(nh.tube([root, root.lerp(mid, 0.5), mid], [0.016, 0.011, 0.009], sides=8), ik.shade(PALE, 0.3))
        mb.add(nh.tube([mid, tip], [0.009, 0.010], sides=8), DARKTIP)
    # beak folded under the head
    mb.add(nh.tube([(0, -0.27, BASE + 0.03), (0, -0.20, BASE - 0.01), (0, -0.12, BASE - 0.015)], [0.012, 0.01, 0.006], sides=6), GREEN_D)
    feet = hk.six_legs(mb, [
        ((0.05, -0.18), (0.17, -0.24, BASE + 0.13), (0.27, -0.33, 0.05), (0.29, -0.40), 0),
        ((0.06, -0.08), (0.24, -0.06, BASE + 0.15), (0.37, -0.02, 0.05), (0.41, 0.0), 1),
        ((0.06, 0.02), (0.24, 0.20, BASE + 0.18), (0.33, 0.40, 0.05), (0.35, 0.49), 2),
    ], HIP, PALE, radii=(0.011, 0.009, 0.006, 0.004), tarsi=2, joint=GREEN_D)
    return ik.ground_finish(mb, "PeaAphid", HIP, roughness=0.35, feet=feet)


if __name__ == "__main__":
    nh.run(build, "PeaAphid", **ik.GROUND_VIEWS)
