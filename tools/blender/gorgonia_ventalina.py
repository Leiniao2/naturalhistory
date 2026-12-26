"""
Procedural purple sea fan (Gorgonia ventalina) for the map, Fixed style.

A soft coral growing as a single, flat, branching fan in the XZ plane (facing -Y, at right
angles to the current): a short trunk forks again and again into thinner branches, meshing
into a lacy, roughly oval fan, purple throughout with paler branch tips. Hundreds of individual
polyps are too small to model and are only suggested by the fine branch tips.
Pivot at the base (z = 0).

Usage:
  blender --background --python tools/blender/gorgonia_ventalina.py -- [--render out.png]

Output: Assets/Resources/Models/Species/PurpleSeaFan.fbx
"""

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import nh_model as nh  # noqa: E402
from mathutils import Vector  # noqa: E402

SEED = 19
PURPLE = (0.42, 0.22, 0.46)
PURPLE_DARK = (0.30, 0.14, 0.34)
TIP = (0.66, 0.42, 0.68)


def branch(mb, rng, base, direction, length, r0, depth, max_depth):
    tip = base + direction * length
    mid = base.lerp(tip, 0.5) + Vector((rng.uniform(-0.01, 0.01), 0.0, 0.0))
    r1 = r0 * 0.68
    bm = nh.tube([base, mid, tip], [r0, (r0 + r1) * 0.5, r1], sides=5)
    tcol = nh.lerp(PURPLE, TIP, depth / max_depth)
    mb.add(bm, nh.lerp(PURPLE_DARK, tcol, 0.7))
    if depth >= max_depth:
        mb.add(nh.ellipsoid(tuple(tip), (r1 * 1.3, r1 * 1.3, r1 * 1.3), subdivisions=1), TIP)
        return
    n_children = 2 if depth < max_depth - 1 else rng.choice([1, 2])
    base_angle = math.atan2(direction.z, direction.x)
    for i in range(n_children):
        spread = math.radians(rng.uniform(16, 34)) * (1 if i == 0 else -1)
        a = base_angle + spread + rng.uniform(-0.05, 0.05)
        nd = Vector((math.cos(a), 0.0, math.sin(a))).normalized()
        nlen = length * rng.uniform(0.62, 0.78)
        branch(mb, rng, tip, nd, nlen, r1 * 0.92, depth + 1, max_depth)


def build():
    rng = random.Random(SEED)
    mb = nh.MeshBuilder()
    trunk_base = Vector((0.0, 0.0, 0.0))
    mb.add(nh.ellipsoid((0.0, 0.0, 0.0), (0.05, 0.035, 0.03), subdivisions=2), PURPLE_DARK)
    n_main = 7
    for i in range(n_main):
        a = math.pi / 2 + (i - n_main // 2) * math.radians(11) + rng.uniform(-0.02, 0.02)
        d = Vector((math.cos(a), 0.0, math.sin(a))).normalized()
        branch(mb, rng, trunk_base + Vector((0, 0, 0.02)), d, 0.30 + rng.uniform(-0.02, 0.02),
               0.016, 1, 5)
    obj = mb.to_object("PurpleSeaFan", roughness=0.55)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, "PurpleSeaFan", ground=(0.65, 0.62, 0.50), background=(0.03, 0.18, 0.24),
           views=((0, 15), (90, 10), (-90, 10)))
