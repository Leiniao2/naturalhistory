"""
Procedural Gorgonocephalus arcticus (northern basket star, North Atlantic and Arctic, up to
~30 cm across).

A knobbly disc with five ridged radial lines, from which five thick arms rise and branch again
and again (like a Gorgon's snakes) into thousands of fine, hooked tips curled into a living
basket; it perches on a sponge or rock tip at night and spreads the net to catch plankton in
the current. Pale cream-brown. Faces -Y, pivot on the base of the disc.

Output: Assets/Resources/Models/Species/GorgonocephalusArcticus.fbx
"""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa
import nh_echino_kit as k  # noqa
from mathutils import Vector, noise  # noqa

NAME = "GorgonocephalusArcticus"
DISC = (0.66, 0.52, 0.38)
RIDGE = (0.78, 0.66, 0.50)
ARM0 = (0.62, 0.48, 0.34)
ARM1 = (0.86, 0.76, 0.60)


def fork(mb, rng, p, d, L, r, depth):
    d = d.normalized()
    tip = p + d * L
    mid = p + d * L * 0.5 + Vector((0, 0, 0.12 * L))
    c = ARM0 if depth > 2 else ARM1
    mb.add(nh.tube([p, mid, tip], [r, r * 0.85, r * 0.7], sides=5, cap_start=False), c, smooth=False)
    if depth == 0:
        # hooked tip curling inward
        hook = tip + (-Vector((d.x, d.y, 0)) * 0.3 + Vector((0, 0, -0.6)) ).normalized() * L * 0.5
        mb.add(nh.tube([tip, tip.lerp(hook, 0.5) + Vector((0, 0, 0.01)), hook], [r * 0.7, r * 0.5, 0.0], sides=3), ARM1, smooth=False)
        return
    n = 2
    for sg in (-1, 1):
        side = d.cross(Vector((0, 0, 1)))
        side = side.normalized() if side.length > 1e-3 else Vector((1, 0, 0))
        nd = (d + side * sg * 0.55 + Vector((0, 0, 0.18))).normalized()
        fork(mb, rng, tip, nd, L * 0.74 * rng.uniform(0.9, 1.1), r * 0.74, depth - 1)


def build():
    rng = random.Random(12)
    mb = nh.MeshBuilder()
    def dcol(co, n):
        phi = math.atan2(co.y, co.x)
        return nh.lerp(RIDGE, DISC, k.penta(phi) ** 0.5) if n.z > 0.2 else DISC
    mb.add(nh.ellipsoid((0, 0, 0.09), (0.15, 0.15, 0.07), subdivisions=3,
                        deform=lambda v: 1 + 0.12 * max(0, math.cos(5 * math.atan2(v.y, v.x))) ), dcol)
    for kk in range(5):
        a = kk / 5 * math.tau + math.pi / 2 + math.pi / 5
        d = Vector((math.cos(a), math.sin(a), 0.8))
        p = Vector((math.cos(a) * 0.10, math.sin(a) * 0.10, 0.12))
        fork(mb, rng, p, d, 0.20, 0.036, 5)
    return k.finish(mb, NAME, 0.6)

if __name__ == "__main__":
    k.run(build, NAME, views=((35, 30), (0, 80), (-90, 10)))
