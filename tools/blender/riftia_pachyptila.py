"""
Procedural Riftia pachyptila (the giant tube worm of deep-sea hydrothermal vents in the
eastern Pacific; tubes up to about 2 m long) for map colonies (Fixed).

A clump of long, slightly curving, white chitinous tubes rising from the sea floor by a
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
    # a dense vent clump: many tubes (about 4 cm across, up to ~1.5-2 m long) packed at the
    # base and splaying out, gently sinuous, of mixed lengths; each topped by the white collar
    # (vestimentum) and a blood-red feathery plume of gill lamellae ~ 4-5 tube widths long
    rng = random.Random(7)
    mb = nh.MeshBuilder()
    n_tubes = 17
    tubes = []
    for i in range(n_tubes):
        ang = i * 2.39996 + rng.uniform(-0.2, 0.2)
        rad = 0.035 + 0.17 * math.sqrt(i / n_tubes)
        h = 1.32 - 0.75 * (i / n_tubes) ** 0.8 + rng.uniform(-0.12, 0.12)
        tubes.append((rad * math.cos(ang), rad * math.sin(ang), h, ang))
    for x, y, h, a in tubes:
        out = Vector((x, y, 0.0))
        out = out.normalized() if out.length > 1e-6 else Vector((1, 0, 0))
        lean = out * (0.10 + 0.12 * rng.random()) * h
        wob = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), 0)) * 0.05 * h
        ctrl = [Vector((x, y, 0.0)), Vector((x, y, h * 0.3)) + lean * 0.2 + wob,
                Vector((x, y, h * 0.65)) + lean * 0.55 - wob * 0.6, Vector((x, y, h)) + lean]
        pts = aw.resample(aw.spline(ctrl, 10), 16)
        r = 0.02 + 0.006 * rng.random()
        mb.add(nh.tube(pts, [r * (1.12 - 0.12 * i / 15) for i in range(16)], sides=12, cap_end=False),
               ringed(TUBE, TUBE_B, 0.07))
        top, prev = pts[-1], pts[-2]
        d = (top - prev).normalized()
        # white collar (vestimentum) just showing above the tube lip
        mb.add(nh.tube([top - d * 0.01, top + d * 0.03], [r * 0.95, r * 0.9], sides=10), COLLAR)
        # plume: a smooth, elongate blood-red tongue of tightly packed gill lamellae, slightly
        # flattened, of two halves with a shallow groove between them, curving over to one side
        L = r * (8.0 + 3.0 * rng.random())
        bend = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), 0.0))
        bend = (bend - d * bend.dot(d)).normalized() if bend.length > 1e-6 else out
        side = d.cross(bend).normalized()
        p0 = top + d * 0.025
        path = []
        for k in range(7):
            t = k / 6
            path.append(p0 + d * (L * t) + bend * (L * 0.35 * t * t))
        radii = [r * f for f in (1.0, 1.25, 1.32, 1.25, 1.05, 0.7, 0.14)]
        col = (lambda co, n, a=p0: nh.lerp(PLUME_B, PLUME, max(0.0, min(1.0, (co - a).length / (L * 0.5)))))
        for sg in (1, -1):
            pts_h = [q + side * sg * r * 0.42 for q in path]
            mb.add(nh.tube(pts_h, [x * 0.72 for x in radii], sides=10), col)
    return aw.ground(mb.to_object(NAME, roughness=0.5))


if __name__ == "__main__":
    aw.export(build, NAME, fixed=True)
