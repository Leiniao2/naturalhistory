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
FELT = (0.46, 0.42, 0.30)    # olive grey-brown felt
FELT_B = (0.33, 0.30, 0.20)
BELLY = (0.78, 0.62, 0.52)
IRID = [(0.30, 0.78, 0.36), (0.90, 0.72, 0.20), (0.92, 0.34, 0.20), (0.24, 0.62, 0.70)]
SPINE = (0.20, 0.16, 0.12)
HEAD = (0.70, 0.52, 0.42)
SEG = 28
L, W, H = 0.62, 0.235, 0.30   # L/W ~2.7, spindle-shaped (photos: geograph 1735554, 1736171; Oxwich Bay)


def build():
    rng = random.Random(9)
    mb = nh.MeshBuilder()
    # poles at the two ends (along Y), not on top of the back where the map looks
    body = nh.uv_ellipsoid((0, 0, 0), (W, H, L), segments=28, rings=112)
    for v in body.verts:
        v.co.y, v.co.z = -v.co.z, v.co.y
    for v in body.verts:
        u = max(-0.999, min(0.999, v.co.y / L))
        e = math.sqrt(1 - u * u)
        # narrower, more pointed ends than an ellipse, front slightly blunter than the tail
        k = (1 - u * u) ** (0.8 if u > 0 else 0.65) / max(e, 1e-3)
        v.co.x *= k
        if v.co.z < 0:
            v.co.z *= 0.12 * k   # flat sole
        else:
            ridge = 1.0 + 0.06 * math.cos((u + 0.9) / 1.8 * SEG * math.tau) * e
            v.co.z *= k * ridge
    felt = aw.mottled(FELT, FELT_B, 14.0, seed=2)
    mb.add(body, lambda co, n: felt(co, n) if n.z > -0.2 else BELLY)
    # felt hairs on the back
    for i in range(520):
        u, a = rng.uniform(-0.92, 0.92), rng.uniform(-1.0, 1.0)
        wu = W * (1 - u * u) ** (0.8 if u > 0 else 0.65)
        x, y = wu * a * 0.9, L * u
        z = H * (1 - u * u) ** (0.8 if u > 0 else 0.65) * math.sqrt(max(0.0, 1 - (0.9 * a) ** 2))
        p = Vector((x, y, z - 0.004))
        d = Vector((x / W * 0.6 + rng.uniform(-.3, .3), 1.2 + rng.uniform(-.3, .3), 0.2)).normalized()
        mb.add(aw.spike(p, p + d * 0.025, r=0.007, sides=3), nh.lerp(FELT, FELT_B, rng.random() * 0.6), smooth=False)
    # side fringe of iridescent bristles and dark spines; short legs below
    for s in range(SEG):
        u = -0.9 + 1.8 * (s + 0.5) / SEG
        y = L * u
        hw = W * (1 - u * u) ** (0.8 if u > 0 else 0.65)
        for sg in (-1, 1):
            # iridescent hairs lying back along the flank, from low on the side
            root = Vector((sg * hw * 0.8, y, H * 0.35))
            for k in range(9):
                d = Vector((sg * 0.7, 0.8 + 0.1 * k, -0.25 + 0.08 * k + rng.uniform(-0.1, 0.1))).normalized()
                c = IRID[(s + k + (sg > 0)) % len(IRID)]
                mb.add(aw.spike(root, root + d * rng.uniform(0.13, 0.2), r=0.006, sides=3), c, smooth=False)
            # dark stiff spines poking out and up through them
            for k in range(2):
                d = Vector((sg * 1.0, 0.3 + 0.3 * k, 0.45 + 0.2 * k)).normalized()
                mb.add(aw.spike(root, root + d * 0.08, r=0.008, sides=4), SPINE, smooth=False)
    # head
    hp = Vector((0, -L * 0.95, -0.01))   # small head mostly hidden under the felt
    mb.add(nh.uv_ellipsoid(hp, (0.04, 0.035, 0.03), 10, 6), HEAD)
    mb.add(nh.tube([hp + Vector((0, -0.03, 0.02)), hp + Vector((0, -0.09, 0.04))], [0.008, 0.0], sides=4), HEAD)
    for sg in (-1, 1):
        mb.add(nh.tube([hp + Vector((sg * 0.03, -0.03, -0.01)), hp + Vector((sg * 0.06, -0.1, -0.02))],
                       [0.01, 0.0], sides=4), HEAD)
    return aw.centre(mb.to_object(NAME, roughness=0.75))


if __name__ == "__main__":
    aw.export(build, NAME)
