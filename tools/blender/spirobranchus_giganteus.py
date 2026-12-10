"""
Procedural Spirobranchus giganteus (the Christmas tree worm, a living serpulid tube worm
of tropical coral reefs, about 4 cm long) for map colonies (Fixed).

A small group of worms (the coral head they bore into is not modelled): each shows the
rim of its white limy tube and its two spiral crowns of feathery radioles, stacked like little
Christmas trees, in bright and varied colours (red, orange, yellow, blue, white), with a
spiny trapdoor (operculum) between them that shuts the tube when the worm pulls in.
Fixed style: pivot on the seabed (z = 0).

Usage:
  blender --background --python tools/blender/spirobranchus_giganteus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/SpirobranchusGiganteus.fbx
"""

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_b3_annelids_worm as aw  # noqa: E402
from mathutils import Vector  # noqa: E402

NAME = "SpirobranchusGiganteus"
TUBE = (0.88, 0.86, 0.80)        # white limy tube
OPER = (0.80, 0.74, 0.62)
COLOURS = [((0.92, 0.18, 0.12), (1.0, 0.86, 0.80)), ((1.0, 0.62, 0.10), (1.0, 0.92, 0.60)),
           ((0.18, 0.36, 0.90), (0.80, 0.90, 1.0)), ((0.98, 0.86, 0.18), (1.0, 1.0, 0.80)),
           ((0.94, 0.94, 0.92), (0.70, 0.30, 0.50))]


def spiral_tree(mb, base, height, radius, col, tip, sg, turns=4.5):
    """A cone-shaped spiral whorl of short radioles."""
    n = int(turns * 26)
    axis = []
    for i in range(n):
        u = i / (n - 1)
        a = sg * u * turns * math.tau
        rr = radius * (1 - u * 0.85)
        p = base + Vector((math.cos(a) * rr * 0.35, math.sin(a) * rr * 0.35, u * height))
        o = Vector((math.cos(a), math.sin(a), 0.25))
        q = p + o.normalized() * rr
        c = nh.lerp(col, tip, 0.35 * (0.5 + 0.5 * math.sin(i * 1.7)) + 0.3 * u)
        mb.add(aw.spike(p, q + Vector((0, 0, -rr * 0.3)), r=radius * 0.16, sides=3), c, smooth=False)
        axis.append(p)
    mb.add(nh.tube([base, base + Vector((0, 0, height))], [radius * 0.25, radius * 0.08], sides=5), col)


def build():
    rng = random.Random(5)
    mb = nh.MeshBuilder()
    spots = [(0.0, 0.0), (0.28, 0.12), (-0.24, 0.18), (0.1, -0.28), (-0.2, -0.22), (0.3, -0.2), (-0.05, 0.32)]
    for i, (x, y) in enumerate(spots):
        # the mouth of the worm's own limy tube, which flares a little at the rim
        mb.add(nh.tube([Vector((x, y, 0.0)), Vector((x, y, 0.03)), Vector((x, y, 0.05))],
                       [0.10, 0.095, 0.105], sides=14, cap_end=False), TUBE)
        base = Vector((x, y, 0.04))
        col, tip = COLOURS[i % len(COLOURS)]
        h = rng.uniform(0.17, 0.21)
        a = rng.uniform(0, math.tau)
        off = Vector((math.cos(a), math.sin(a), 0)) * 0.06
        for sg in (-1, 1):
            spiral_tree(mb, base + off * sg, h, 0.085, col, tip, sg)
        # operculum: a stalked disc with small spines
        o0 = base + off.cross(Vector((0, 0, 1))).normalized() * 0.04
        mb.add(nh.tube([o0, o0 + Vector((0, 0, 0.05))], [0.008, 0.008], sides=5), OPER)
        mb.add(nh.uv_ellipsoid(o0 + Vector((0, 0, 0.055)), (0.022, 0.022, 0.008), 8, 4), OPER)
        for k in range(3):
            aa = k / 3 * math.tau
            p = o0 + Vector((math.cos(aa) * 0.012, math.sin(aa) * 0.012, 0.06))
            mb.add(aw.spike(p, p + Vector((math.cos(aa) * 0.01, math.sin(aa) * 0.01, 0.02)), r=0.004, sides=3), OPER)
    return aw.ground(mb.to_object(NAME, roughness=0.5))


if __name__ == "__main__":
    aw.export(build, NAME, fixed=True)
