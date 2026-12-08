"""
Procedural Aphrodita aculeata (the sea mouse, a living scale worm of muddy sea floors in
the North Atlantic and Mediterranean, about 10-20 cm long) for map colonies (Swim).

A short, broad, oval worm, flat below and domed above, that looks nothing like a worm:
its back is hidden under a thick grey-brown felt of fine bristles (covering its scales),
and along each side runs a fringe of long, stiff bristles that shine iridescent green,
gold and red, with dark spines among them. A small head with a short antenna peeks out
in front; short fleshy legs underneath. Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/aphrodita_aculeata.py -- [--render out.png]

Output: Assets/Resources/Models/Species/AphroditaAculeata.fbx
"""

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_b3_annelids_worm as aw  # noqa: E402
from mathutils import Vector  # noqa: E402

NAME = "AphroditaAculeata"
FELT = (0.52, 0.46, 0.38)
FELT_B = (0.38, 0.33, 0.27)
BELLY = (0.78, 0.62, 0.52)
IRID = [(0.30, 0.78, 0.36), (0.90, 0.72, 0.20), (0.92, 0.34, 0.20), (0.24, 0.62, 0.70)]
SPINE = (0.20, 0.16, 0.12)
HEAD = (0.70, 0.52, 0.42)
SEG = 20
L, W, H = 0.62, 0.32, 0.17


def build():
    rng = random.Random(9)
    mb = nh.MeshBuilder()
    body = nh.uv_ellipsoid((0, 0, 0), (W, L, H), segments=28, rings=16)
    for v in body.verts:
        if v.co.z < 0:
            v.co.z *= 0.35
    felt = aw.mottled(FELT, FELT_B, 14.0, seed=2)
    mb.add(body, lambda co, n: felt(co, n) if n.z > -0.2 else BELLY)
    # felt hairs on the back
    for i in range(520):
        u, a = rng.uniform(-0.92, 0.92), rng.uniform(-1.0, 1.0)
        x, y = W * a * math.sqrt(1 - u * u) * 0.9, L * u
        z = H * math.sqrt(max(0.0, 1 - (x / W) ** 2 - (y / L) ** 2))
        p = Vector((x, y, z - 0.004))
        d = Vector((x / W * 0.6 + rng.uniform(-.3, .3), 1.2 + rng.uniform(-.3, .3), 0.6)).normalized()
        mb.add(aw.spike(p, p + d * 0.025, r=0.007, sides=3), nh.lerp(FELT, FELT_B, rng.random() * 0.6), smooth=False)
    # side fringe of iridescent bristles and dark spines; short legs below
    for s in range(SEG):
        u = -0.9 + 1.8 * (s + 0.5) / SEG
        y = L * u
        hw = W * math.sqrt(1 - u * u)
        for sg in (-1, 1):
            root = Vector((sg * hw * 0.92, y, 0.0))
            for k in range(6):
                d = Vector((sg * 1.0, 0.35 + 0.15 * k - 0.4 + u * 0.5, 0.5 + rng.uniform(-0.2, 0.2))).normalized()
                c = IRID[(s + k + (sg > 0)) % len(IRID)]
                mb.add(aw.spike(root, root + d * rng.uniform(0.12, 0.17), r=0.006, sides=3), c, smooth=False)
            d = Vector((sg * 1.0, 0.4, 0.15)).normalized()
            mb.add(aw.spike(root, root + d * 0.09, r=0.01, sides=4), SPINE, smooth=False)
            leg = Vector((sg * hw * 0.75, y, -0.04))
            mb.add(nh.tube([leg, leg + Vector((sg * 0.06, 0.0, -0.02))], [0.02, 0.012], sides=5), BELLY)
    # head
    hp = Vector((0, -L * 0.98, 0.0))
    mb.add(nh.uv_ellipsoid(hp, (0.06, 0.05, 0.04), 10, 6), HEAD)
    mb.add(nh.tube([hp + Vector((0, -0.03, 0.02)), hp + Vector((0, -0.09, 0.04))], [0.008, 0.0], sides=4), HEAD)
    for sg in (-1, 1):
        mb.add(nh.tube([hp + Vector((sg * 0.03, -0.03, -0.01)), hp + Vector((sg * 0.06, -0.1, -0.02))],
                       [0.01, 0.0], sides=4), HEAD)
    return aw.centre(mb.to_object(NAME, roughness=0.3))


if __name__ == "__main__":
    aw.export(build, NAME)
