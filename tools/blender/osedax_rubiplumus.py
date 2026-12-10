"""
Procedural Osedax rubiplumus (a bone-eating worm, a living siboglinid that grows only on
the bones of dead whales on the deep sea floor; females a few centimetres long) for map
colonies (Fixed).

A small lawn of worms: each a short, pinkish, translucent trunk (in life rising from a whale
bone, its green 'roots' hidden inside, dissolving the bone) crowned with four bright red,
feathery palps. Only the worms are modelled (no bone): the trunks rise from the ground.
Fixed style: pivot on the seabed (z = 0).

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
TRUNK = (0.92, 0.70, 0.66)
PALP = (0.86, 0.10, 0.12)
PALP_TIP = (0.98, 0.42, 0.38)


def build():
    rng = random.Random(7)
    mb = nh.MeshBuilder()
    # a small lawn of worms, trunks rising from the ground (the whale bone they grow in is not
    # modelled: only the animals), leaning a little outward from the middle
    spots = []
    for i in range(12):
        x = rng.uniform(-0.26, 0.26)
        a = rng.uniform(-1.1, 1.1)
        n = Vector((0, 0.5 * math.sin(a), 1.0)).normalized()
        spots.append((Vector((x, 0.26 * math.sin(a), 0.0)), n))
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
