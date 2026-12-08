"""
Procedural Alvinella pompejana (the Pompeii worm, a living bristle worm about 13 cm long
that builds papery tubes on the walls of hot black-smoker chimneys at deep-sea vents; its
tail end sits in water of up to about 80 degrees C) for map colonies (Fixed).

A chunk of dark, sulphide-crusted chimney with orange-yellow mineral streaks, covered in
grey-white papery tubes; from each tube a worm peers out, showing its tuft of bright red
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
CHIM = (0.14, 0.12, 0.11)
CHIM_B = (0.62, 0.42, 0.16)
TUBE = (0.80, 0.78, 0.72)
TUBE_B = (0.62, 0.60, 0.54)
WORM = (0.86, 0.62, 0.56)
FLEECE = (0.96, 0.95, 0.90)
GILL = (0.88, 0.12, 0.12)


def build():
    rng = random.Random(11)
    mb = nh.MeshBuilder()
    # chimney: a tapering, lumpy column
    for i, (z, rx) in enumerate(((0.0, 0.36), (0.3, 0.3), (0.6, 0.24), (0.85, 0.18))):
        mb.add(aw.rock((0.02 * i, 0.0, z), (rx, rx * 0.9, 0.24), seed=i + 4, amp=0.25, flat_base=(i == 0)),
               aw.mottled(CHIM, CHIM_B, 4.0, seed=i))
    # tubes on the chimney wall, pointing out and a little up
    for k in range(14):
        a = k / 14 * 2.3 * math.tau + rng.uniform(-0.2, 0.2)
        z = rng.uniform(0.15, 0.85)
        rad = 0.34 - 0.2 * z
        o = Vector((math.cos(a), math.sin(a), 0.0))
        base = Vector((0, 0, z)) + o * (rad * 0.75)
        d = (o + Vector((0, 0, 0.6))).normalized()
        top = base + d * 0.26
        mb.add(nh.tube([base, base.lerp(top, 0.5), top], [0.05, 0.052, 0.056], sides=8, cap_end=False),
               aw.mottled(TUBE, TUBE_B, 18.0, seed=k))
        # worm front: fleece-covered back, red gill tuft at the mouth
        w0, w1 = top - d * 0.04, top + d * 0.05
        mb.add(nh.tube([w0, w1], [0.04, 0.036], sides=8), WORM)
        up = d.cross(o.cross(Vector((0, 0, 1)))).normalized()
        for j in range(16):
            q = w0.lerp(w1, rng.random()) + up * 0.02 + d.cross(up) * rng.uniform(-0.02, 0.02)
            mb.add(aw.spike(q, q + (up + d * 0.2 + Vector((rng.uniform(-.4, .4),) * 3)).normalized() * 0.03,
                            r=0.005, sides=3), FLEECE, smooth=False)
        side = d.cross(up)
        for j in range(8):
            ang = j / 8 * math.tau
            oo = side * math.cos(ang) + up * math.sin(ang)
            q = w1 + oo * 0.012
            tip = q + (d + oo * 0.8).normalized() * 0.07
            mb.add(nh.tube([q, q.lerp(tip, 0.5) + oo * 0.008, tip], [0.007, 0.006, 0.0], sides=4), GILL)
    return aw.ground(mb.to_object(NAME, roughness=0.55))


if __name__ == "__main__":
    aw.export(build, NAME, fixed=True)
