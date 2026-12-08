"""
Procedural Riftia pachyptila (the giant tube worm of deep-sea hydrothermal vents in the
eastern Pacific; tubes up to about 2 m long) for map colonies (Fixed).

A clump of long, slightly curving, white chitinous tubes rising from dark basalt by a
vent, each crowned with the worm's bright blood-red plume of gill filaments (red from
haemoglobin, which carries sulphide to the bacteria living inside the worm). Fixed style:
pivot on the seabed (z = 0).

Usage:
  blender --background --python tools/blender/riftia_pachyptila.py -- [--render out.png]

Output: Assets/Resources/Models/Species/RiftiaPachyptila.fbx
"""

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_b3_annelids_worm as aw  # noqa: E402
from mathutils import Vector  # noqa: E402

NAME = "RiftiaPachyptila"
ROCK = (0.14, 0.13, 0.13)
ROCK_B = (0.28, 0.24, 0.20)
TUBE = (0.90, 0.89, 0.84)
TUBE_B = (0.72, 0.70, 0.62)
PLUME = (0.80, 0.08, 0.08)
PLUME_B = (0.96, 0.24, 0.20)
COLLAR = (0.86, 0.80, 0.74)


def ringed(a, b, period=0.05):
    def fn(co, _n):
        return nh.lerp(a, b, 0.5 + 0.5 * math.sin(co.z / period * math.tau)) if co.z > 0.05 else b
    return fn


def build():
    rng = random.Random(3)
    mb = nh.MeshBuilder()
    mb.add(aw.rock((0, 0, 0), (0.42, 0.36, 0.16), seed=2, amp=0.3), aw.mottled(ROCK, ROCK_B, 5.0))
    tubes = [(0.0, 0.0, 1.25, 0.0), (0.14, 0.08, 1.0, 0.6), (-0.13, 0.06, 1.1, 2.2), (0.06, -0.15, 0.85, 4.0),
             (-0.08, -0.12, 0.7, 3.1), (0.2, -0.06, 0.6, 5.3), (-0.2, -0.04, 0.5, 1.4)]
    for x, y, h, a in tubes:
        lean = Vector((math.cos(a), math.sin(a), 0)) * 0.18 * h
        ctrl = [Vector((x, y, 0.02)), Vector((x, y, h * 0.4)) + lean * 0.3, Vector((x, y, h)) + lean]
        pts = aw.resample(aw.spline(ctrl, 10), 14)
        r = 0.035
        mb.add(nh.tube(pts, [r * (1.0 - 0.1 * i / 13) for i in range(14)], sides=10, cap_end=False),
               ringed(TUBE, TUBE_B, 0.06))
        top, prev = pts[-1], pts[-2]
        d = (top - prev).normalized()
        mb.add(nh.tube([top - d * 0.02, top + d * 0.02], [r * 0.95, r * 0.9], sides=10), COLLAR)
        # plume: a red cylinder of gill lamellae, frilled
        p0, p1 = top + d * 0.01, top + d * (0.22 + 0.06 * rng.random())
        mb.add(nh.tube([p0, p0.lerp(p1, 0.4), p1], [r * 0.85, r * 1.1, r * 0.5], sides=10),
               lambda co, n, a=p0, b=p1: nh.lerp(PLUME, PLUME_B, max(0, min(1, (co - a).length / (b - a).length))))
        side = d.cross(Vector((1, 0, 0))).normalized()
        for k in range(16):
            ang = k / 16 * math.tau + rng.random() * 0.3
            o = (side * math.cos(ang) + d.cross(side) * math.sin(ang))
            for j in range(4):
                u = 0.12 + 0.24 * j
                q = p0.lerp(p1, u) + o * r * 0.7
                L = r * (1.3 - 0.6 * u)
                mb.add(aw.blade(q, q + o * L + d * r * 0.9, r * 0.45, thick=0.3),
                       nh.lerp(PLUME, PLUME_B, u), smooth=False)
    return aw.ground(mb.to_object(NAME, roughness=0.5))


if __name__ == "__main__":
    aw.export(build, NAME, fixed=True)
