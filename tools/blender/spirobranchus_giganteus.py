"""
Procedural Spirobranchus giganteus (the Christmas tree worm, a living serpulid tube worm
of tropical coral reefs, about 4 cm long) for map colonies (Fixed).

A few worms in a low, lumpy coral head (the massive coral they settle in): each shows the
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


CORAL = (0.62, 0.53, 0.38)       # the massive (Porites-like) coral head it lives in
CORAL_DARK = (0.46, 0.40, 0.29)


def spiral_tree(mb, base, height, radius, col, tip, sg, turns=5.0, per_turn=40):
    """A cone-shaped spiral whorl (the Christmas tree): many fine radioles running round a
    helical axis, long at the base and short near the top, angled out and a little down."""
    n = int(turns * per_turn)
    for i in range(n):
        u = i / (n - 1)
        a = sg * u * turns * math.tau
        rr = radius * (1 - u * 0.78)
        p = base + Vector((math.cos(a) * rr * 0.18, math.sin(a) * rr * 0.18, u * height))
        o = Vector((math.cos(a), math.sin(a), 0.0))
        q = p + o * rr + Vector((0, 0, -rr * 0.45))   # radioles splay out and droop: a solid cone
        c = nh.lerp(col, tip, 0.25 * (0.5 + 0.5 * math.sin(i * 2.3)) + 0.25 * u)
        mb.add(aw.spike(p, q, r=radius * 0.11, sides=3), c, smooth=False)
    mb.add(nh.tube([base, base + Vector((0, 0, height * 1.02))], [radius * 0.16, radius * 0.04], sides=6), tip)


def surface_z(bm, x, y):
    """Height of the coral surface above (x, y): a ray cast down onto its faces."""
    from mathutils.geometry import intersect_ray_tri
    o, d = Vector((x, y, 5.0)), Vector((0, 0, -1))
    best = 0.0
    for f in bm.faces:
        vs = [v.co for v in f.verts]
        for k in range(1, len(vs) - 1):
            hit = intersect_ray_tri(vs[0], vs[k], vs[k + 1], d, o, True)
            if hit is not None:
                best = max(best, hit.z)
    return best


def build():
    rng = random.Random(5)
    mb = nh.MeshBuilder()
    # the coral head the worms are bored into: a low lumpy dome, pitted by its polyps
    coral = aw.rock((0, 0, 0), (0.42, 0.36, 0.13), seed=3, amp=0.10, freq=1.8, subdiv=4)
    pits = aw.mottled(CORAL, CORAL_DARK, scale=38.0, seed=2)
    blotch = aw.mottled(CORAL, (0.70, 0.62, 0.46), scale=4.0, seed=5)
    spots = [(0.0, 0.02), (0.21, 0.12), (-0.19, 0.14), (0.10, -0.17), (-0.17, -0.12)]
    zs = [surface_z(coral, x, y) - 0.005 for x, y in spots]
    mb.add(coral, lambda co, n: nh.lerp(blotch(co, n), pits(co, n), 0.5))
    for i, (x, y) in enumerate(spots):
        z = zs[i]
        # just the white lip of its limy tube shows at the coral surface
        mb.add(nh.tube([Vector((x, y, z - 0.01)), Vector((x, y, z + 0.008)), Vector((x, y, z + 0.014))],
                       [0.028, 0.026, 0.031], sides=12, cap_end=False), TUBE)
        base = Vector((x, y, z + 0.01))
        mb.add(nh.tube([base, base + Vector((0, 0, 0.035))], [0.022, 0.018], sides=8), TUBE)  # collar under the crowns
        col, tip = COLOURS[i % len(COLOURS)]
        h = rng.uniform(0.12, 0.14)
        a = rng.uniform(0, math.tau)
        off = Vector((math.cos(a), math.sin(a), 0)) * 0.058
        for sg in (-1, 1):
            spiral_tree(mb, base + off * sg + Vector((0, 0, 0.03)), h, 0.085, col, tip, sg)
        # operculum: a stalked disc between the whorls with a pair of branched (antler) spines
        o0 = base + off.cross(Vector((0, 0, 1))).normalized() * 0.03
        top = o0 + Vector((0, 0, 0.035))
        mb.add(nh.tube([o0, top], [0.007, 0.007], sides=5), OPER)
        mb.add(nh.uv_ellipsoid(top + Vector((0, 0, 0.003)), (0.020, 0.020, 0.006), 10, 4), OPER)
        for sgn in (-1, 1):
            d = off.normalized() * sgn
            p0 = top + Vector((0, 0, 0.006))
            p1 = p0 + d * 0.010 + Vector((0, 0, 0.016))
            mb.add(aw.spike(p0, p1, r=0.0035, sides=4, r_tip=0.002), OPER)
            for k in (-1, 1):
                b = p1 + (d * 0.6 + off.cross(Vector((0, 0, 1))).normalized() * 0.5 * k).normalized() * 0.008 + Vector((0, 0, 0.006))
                mb.add(aw.spike(p1, b, r=0.002, sides=3), OPER)
    return aw.ground(mb.to_object(NAME, roughness=0.5))


if __name__ == "__main__":
    aw.export(build, NAME, fixed=True)
