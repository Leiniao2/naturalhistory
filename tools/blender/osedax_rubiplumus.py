"""
Procedural Osedax rubiplumus (a bone-eating worm, a living siboglinid that grows only on
the bones of dead whales on the deep sea floor; females a few centimetres long) for map
colonies (Fixed).

A piece of whale backbone (a vertebra with its spines) lying on the sea floor, sprouting a
lawn of small worms: each a short, pinkish, translucent trunk rising from the bone (its
green 'roots' are hidden inside, dissolving the bone) crowned with four bright red,
feathery palps. Fixed style: pivot on the seabed (z = 0).

Usage:
  blender --background --python tools/blender/osedax_rubiplumus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/OsedaxRubiplumus.fbx
"""

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_b3_annelids_worm as aw  # noqa: E402
from mathutils import Vector  # noqa: E402

NAME = "OsedaxRubiplumus"
BONE = (0.82, 0.76, 0.62)
BONE_B = (0.62, 0.54, 0.40)
TRUNK = (0.92, 0.70, 0.66)
PALP = (0.86, 0.10, 0.12)
PALP_TIP = (0.98, 0.42, 0.38)


def build():
    rng = random.Random(7)
    mb = nh.MeshBuilder()
    bone = aw.mottled(BONE, BONE_B, 7.0, seed=1)
    # vertebral body (a squat cylinder on its side, along X) with a neural spine and two side processes
    pts = [Vector((-0.32, 0, 0.2)), Vector((-0.28, 0, 0.2)), Vector((0.28, 0, 0.2)), Vector((0.32, 0, 0.2))]
    mb.add(nh.tube(pts, [0.17, 0.2, 0.2, 0.17], sides=16), bone)
    mb.add(nh.tube([Vector((0, 0.02, 0.35)), Vector((0.0, 0.1, 0.62)), Vector((0.0, 0.16, 0.8))],
                   [0.07, 0.05, 0.02], sides=8, scale_xy=(0.5, 1.0)), bone)
    for sg in (-1, 1):
        mb.add(nh.tube([Vector((0, sg * 0.15, 0.2)), Vector((0.0, sg * 0.42, 0.12)), Vector((0.0, sg * 0.55, 0.04))],
                       [0.06, 0.04, 0.025], sides=8, scale_xy=(1.0, 0.45)), bone)
    # worms on the upper surface of the centrum and spine bases
    spots = []
    for i in range(12):
        x = rng.uniform(-0.26, 0.26)
        a = rng.uniform(-1.1, 1.1)
        n = Vector((0, math.sin(a), math.cos(a)))
        spots.append((Vector((x, 0, 0.2)) + n * 0.2, n))
    for base, n in spots:
        h = rng.uniform(0.07, 0.14)
        top = base + n * h
        mb.add(nh.tube([base - n * 0.01, base.lerp(top, 0.5), top], [0.016, 0.015, 0.013], sides=6), TRUNK)
        up = n
        side = up.cross(Vector((1, 0, 0))).normalized()
        for k in range(4):
            ang = k / 4 * math.tau + rng.random()
            o = side * math.cos(ang) + up.cross(side) * math.sin(ang)
            d = (up * 1.0 + o * 0.55).normalized()
            aw.plume(mb, top, d, rng.uniform(0.10, 0.14), PALP, PALP_TIP, pinnules=9, r=0.013,
                     curl=o * 0.25)
    return aw.ground(mb.to_object(NAME, roughness=0.5))


if __name__ == "__main__":
    aw.export(build, NAME, fixed=True)
