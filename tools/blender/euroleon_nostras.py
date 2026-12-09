"""
Procedural Euroleon nostras (European antlion) as its larva, the 'doodlebug', for the map. A
plump, pear-shaped, bristly grub about 1-1.5 cm long, sandy grey-brown with dark spots, a small
flat square head and a pair of huge sickle-shaped hollow jaws lined with teeth; short legs.
It sits buried at the bottom of a cone-shaped pit in dry sand and walks backwards.
Faces -Y, pivot on the ground (Ground, mapLegs 3).

Usage:
  blender --background --python tools/blender/euroleon_nostras.py -- [--render out.png]

Output: Assets/Resources/Models/Species/EuropeanAntlion.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_jur_kit as kit  # noqa: E402
import nh_b3_insects_living_kit as ik  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

SAND = (0.62, 0.52, 0.38)
SPOT = (0.22, 0.16, 0.10)
JAW = (0.42, 0.25, 0.10)
LEG = (0.50, 0.40, 0.28)
HIP = 0.05


def body_col(co, n):
    c = SAND
    m = noise.noise(Vector(co) * 30.0)
    if m > 0.28 and n.z > -0.2:
        c = SPOT
    elif abs(co.x) < 0.02 and n.z > 0.5 and co.y < 0.1:
        c = SPOT
    c = nh.lerp(c, ik.darker(c, 0.6), max(0.0, -n.z) * 0.4)
    return nh.lerp(c, (1, 0.97, 0.88), max(0.0, n.dot(ik.LIGHT_DIR)) ** 8 * 0.25)


def build():
    mb = nh.MeshBuilder()
    # pear-shaped abdomen, broadest at the back third
    mb.add(ik.body([(0, -0.06, HIP + 0.09, 0.0, 0.0), (0, -0.05, HIP + 0.09, 0.10, 0.07), (0, 0.06, HIP + 0.11, 0.18, 0.11),
                    (0, 0.20, HIP + 0.12, 0.22, 0.12), (0, 0.32, HIP + 0.10, 0.18, 0.10), (0, 0.40, HIP + 0.07, 0.08, 0.06),
                    (0, 0.43, HIP + 0.06, 0.0, 0.0)], sides=22, power=2.0), body_col)
    # narrow thorax and the 'neck'
    mb.add(ik.body([(0, -0.20, HIP + 0.07, 0.0, 0.0), (0, -0.19, HIP + 0.07, 0.06, 0.04), (0, -0.12, HIP + 0.08, 0.09, 0.06),
                    (0, -0.03, HIP + 0.09, 0.10, 0.07), (0, -0.01, HIP + 0.09, 0.0, 0.0)], sides=16), body_col)
    # bristles along the sides
    for s in (-1, 1):
        for k in range(9):
            y = -0.12 + 0.06 * k
            r = 0.09 + 0.12 * math.sin(math.pi * min(1.0, (y + 0.12) / 0.55))
            b = Vector((s * r * 0.95, y, HIP + 0.11))
            mb.add(kit.cone(b, b + Vector((s * 0.05, 0.02, 0.03)), 0.006, sides=4), SPOT, smooth=False)
    # flat square head
    head = ik.shade((0.50, 0.40, 0.26), 0.3)
    mb.add(ik.body([(0, -0.30, HIP + 0.07, 0.0, 0.0), (0, -0.29, HIP + 0.07, 0.07, 0.03), (0, -0.24, HIP + 0.07, 0.08, 0.035),
                    (0, -0.19, HIP + 0.07, 0.06, 0.03), (0, -0.18, HIP + 0.07, 0.0, 0.0)], sides=14, power=3.0),
           lambda co, n: SPOT if abs(co.x) < 0.02 and n.z > 0.5 else head(co, n))
    jaw = ik.shade(JAW, 0.55, power=12, hi_col=(0.9, 0.7, 0.5))
    for s in (-1, 1):
        # huge sickle jaws: forward, then curving inward at the tips
        pts = [Vector((s * 0.05, -0.29, HIP + 0.07)), Vector((s * 0.09, -0.38, HIP + 0.075)),
               Vector((s * 0.09, -0.48, HIP + 0.08)), Vector((s * 0.06, -0.55, HIP + 0.08)), Vector((s * 0.025, -0.58, HIP + 0.08))]
        mb.add(kit.limb(pts, [0.018, 0.016, 0.013, 0.008, 0.003], sides=7), jaw)
        for t in (0.35, 0.55, 0.75):  # inner teeth
            p = kit.catmull([tuple(q) for q in pts], 4)
            q = Vector(p[int(t * (len(p) - 1))])
            mb.add(kit.cone(q, q + Vector((-s * 0.035, -0.005, 0)), 0.007, sides=4), (0.25, 0.14, 0.06), smooth=False)
        # eyes on little bumps
        mb.add(nh.uv_ellipsoid((s * 0.075, -0.27, HIP + 0.09), (0.014, 0.014, 0.012), 6, 4), (0.05, 0.04, 0.03))
        ik.antenna(mb, [(s * 0.04, -0.29, HIP + 0.08), (s * 0.06, -0.34, HIP + 0.10)], 0.004, 0.003, LEG, segs=4)
    feet = []
    legs = [(-0.16, -0.27, 0), (-0.10, -0.06, 1), (-0.04, 0.20, 2)]
    for s in (-1, 1):
        for y, fy, pair in legs:
            h = Vector((s * 0.07, y, HIP + 0.04))
            k = Vector((s * 0.15, (y + fy) * 0.5, HIP + 0.05))
            a = Vector((s * 0.18, fy - 0.01, 0.02))
            f = Vector((s * 0.19, fy, 0.0))
            ik.leg(mb, [h, k, a, f], [0.014, 0.012, 0.009, 0.004], LEG, tarsi=1, claw=True)
            feet.append((pair, f))
    return ik.ground_finish(mb, "EuropeanAntlion", HIP, roughness=0.6, feet=feet)


if __name__ == "__main__":
    nh.run(build, "EuropeanAntlion", ground=(0.80, 0.70, 0.50), views=((35, 25), (0, 80), (-90, 8)))
