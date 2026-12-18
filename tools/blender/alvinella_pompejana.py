"""
Procedural Alvinella pompejana (the Pompeii worm, a living bristle worm about 13 cm long
that builds papery tubes on the walls of hot black-smoker chimneys at deep-sea vents; its
tail end sits in water of up to about 80 degrees C) for map colonies (Fixed).

A clump of grey-white papery tubes cemented together at the base and fanning out and up
(the chimney they grow on is not modelled); from each tube a worm peers out, showing its tuft of bright red
gill tentacles and the start of its back, shaggy with a white fleece of bacteria.
Fixed style: pivot on the seabed (z = 0).

Usage:
  blender --background --python tools/blender/alvinella_pompejana.py -- [--render out.png]

Output: Assets/Resources/Models/Species/AlvinellaPompejana.fbx
"""

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_b3_annelids_worm as aw  # noqa: E402
from mathutils import Vector  # noqa: E402

NAME = "AlvinellaPompejana"
TUBE = (0.80, 0.78, 0.72)
TUBE_B = (0.62, 0.60, 0.54)
WORM = (0.86, 0.62, 0.56)
FLEECE = (0.96, 0.95, 0.90)
GILL = (0.88, 0.12, 0.12)


def build():
    rng = random.Random(11)
    mb = nh.MeshBuilder()
    # a clump of tubes cemented together at the base, fanning out and up
    for k in range(14):
        a = k * 2.39996 + rng.uniform(-0.2, 0.2)
        rr = 0.055 * math.sqrt(k + 0.5)
        o = Vector((math.cos(a), math.sin(a), 0.0))
        base = o * rr
        d = (o * (0.25 + 0.9 * rr) + Vector((0, 0, 1.0))).normalized()
        top = base + d * rng.uniform(0.42, 0.62)
        # papery tube: a slightly wandering path, uneven growth rings and a flared, ragged lip
        n_pts = 9
        side0 = d.cross(Vector((0, 0, 1))).normalized() if abs(d.z) < 0.999 else Vector((1, 0, 0))
        side1 = d.cross(side0)
        pts, rads = [], []
        for i in range(n_pts):
            t = i / (n_pts - 1)
            wob = (side0 * math.sin(t * 5.0 + k) + side1 * math.cos(t * 4.0 + k * 1.7)) * 0.010 * t
            pts.append(base.lerp(top, t) + wob)
            ring = 0.004 * math.sin(t * 38.0 + k) + rng.uniform(-0.002, 0.002)
            rads.append(0.048 + 0.008 * t + ring + 0.012 * max(0.0, t - 0.85) / 0.15)
        mb.add(nh.tube(pts, rads, sides=14, cap_end=False), aw.mottled(TUBE, TUBE_B, 18.0, seed=k))
        # worm front: fleece-covered back, red gill tuft at the mouth
        w0, w1 = top - d * 0.04, top + d * 0.05
        mb.add(nh.tube([w0, w1], [0.04, 0.036], sides=12), WORM)
        up = d.cross(o.cross(Vector((0, 0, 1)))).normalized()
        for j in range(16):
            q = w0.lerp(w1, rng.random()) + up * 0.02 + d.cross(up) * rng.uniform(-0.02, 0.02)
            mb.add(aw.spike(q, q + (up + d * 0.2 + Vector((rng.uniform(-.4, .4),) * 3)).normalized() * 0.03,
                            r=0.005, sides=3), FLEECE, smooth=False)
        side = d.cross(up)
        # gills and buccal tentacles: a crown of curling red filaments
        for j in range(12):
            ang = j / 12 * math.tau + rng.uniform(-0.15, 0.15)
            oo = side * math.cos(ang) + up * math.sin(ang)
            q = w1 + oo * 0.014
            ln = rng.uniform(0.06, 0.09)
            gp = [q + (d * (0.9 - 0.5 * u) + oo * (0.5 + 0.9 * u)).normalized() * ln * u for u in (0.0, 0.35, 0.7, 1.0)]
            mb.add(nh.tube(gp, [0.008, 0.007, 0.005, 0.0], sides=5), GILL)
    return aw.ground(mb.to_object(NAME, roughness=0.55))


if __name__ == "__main__":
    aw.export(build, NAME, fixed=True)
