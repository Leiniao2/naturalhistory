"""
Procedural Caryocrinites ornatus (a rhombiferan "cystoid" echinoderm, theca about
3-4 cm across, from the Silurian of New York, Ontario and Britain) for map colonies
(Fixed).

A walnut-like echinoderm on a stalk: a stem of round columnals carries an egg-shaped
cup (theca) built of a few large, six-sided plates arranged in rings, each plate
decorated with fine ridges radiating to its edges; diamond-shaped pore rhombs straddle
some of the sutures and served for breathing. At the top, around the mouth, a ring of
long, slender, upright arms (brachioles) gathered food from the water.
Fixed style: pivot on the sea floor, facing -Y.

Usage:
  blender --background --python tools/blender/caryocrinites_ornatus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/CaryocrinitesOrnatus.fbx
"""

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh  # noqa: E402
from mathutils import Vector  # noqa: E402

import nh_model as nh  # noqa: E402
import nh_ord_echino as ec  # noqa: E402

NAME = "CaryocrinitesOrnatus"
PLATE = (0.80, 0.68, 0.50)
PLATE_DARK = (0.62, 0.50, 0.34)
SUTURE = (0.30, 0.22, 0.14)
RHOMB = (0.22, 0.14, 0.09)
STEM = (0.66, 0.56, 0.42)
STEM_DARK = (0.42, 0.34, 0.24)
ARM = (0.72, 0.60, 0.44)

STEM_H = 1.25      # stem ~2.5x the theca diameter (NMNS Tokyo slab, museum diorama)
R = 0.26


def build():
    mb = nh.MeshBuilder()
    for k in range(6):
        a = k / 6 * math.tau + 0.2
        d = Vector((math.cos(a), math.sin(a), 0))
        mb.add(nh.tube([Vector((0, 0, 0.05)), d * 0.10 + Vector((0, 0, 0.015)), d * 0.20 + Vector((0, 0, -0.005))],
                       [0.035, 0.02, 0.0], sides=6), STEM_DARK)
    pts = [Vector((0.05 * math.sin(t * 2.2), 0.02 * math.sin(t * 3.1), STEM_H * t)) for t in [i / 16 for i in range(17)]]
    mb.add(nh.tube(pts, [0.036 * (1.0 - 0.2 * i / 16) for i in range(17)], sides=10),
           lambda co, n: STEM_DARK if math.cos(co.z * 160.0) > 0.55 else STEM)
    top = pts[-1]
    c0 = top + Vector((0, 0, R * 0.92))

    # thecal plates: jittered icosphere seeds; each plate is slightly convex and carries ridges
    # running from its centre to the centres of its neighbours (the stellate ridges of the fossil)
    rnd = random.Random(5)
    sb = bmesh.new()
    bmesh.ops.create_icosphere(sb, subdivisions=2, radius=1.0)   # 42 plates
    seeds = [(v.co + Vector((rnd.uniform(-.08, .08), rnd.uniform(-.08, .08), rnd.uniform(-.08, .08)))).normalized()
             for v in sb.verts]
    sb.free()
    nbr = [sorted(range(len(seeds)), key=lambda j: (seeds[j] - s0).length)[1:7] for s0 in seeds]

    def seg_dist(p, a, b):
        ab = b - a
        t = max(0.0, min(1.0, (p - a).dot(ab) / ab.length_squared))
        return (p - (a + ab * t)).length

    def plate_info(n):
        order = sorted(range(len(seeds)), key=lambda j: (n - seeds[j]).length)
        i0, i1 = order[0], order[1]
        d0, d1 = (n - seeds[i0]).length, (n - seeds[i1]).length
        ridge = max(math.exp(-(seg_dist(n, seeds[i0], seeds[j]) / 0.05) ** 2) for j in nbr[i0])
        return d0, d1, ridge

    def relief(n):
        d0, d1, ridge = plate_info(n)
        dome = 1.0 - nh.smoothstep(0.0, 0.25, d0)
        groove = 1.0 - nh.smoothstep(0.0, 0.05, d1 - d0)
        base = 1.0 - 0.06 * max(0.0, n.z) ** 3 + 0.04 * max(0.0, -n.z) ** 2 * 0   # flatter top
        return base * (1.0 + 0.02 * dome + 0.04 * ridge - 0.015 * groove)

    def col(co, n):
        d = Vector(((co.x - c0.x) / R, (co.y - c0.y) / R, (co.z - c0.z) / (R * 0.95))).normalized()
        d0, d1, ridge = plate_info(d)
        c = nh.lerp(PLATE_DARK, PLATE, 0.6 + 0.4 * ridge)
        c = nh.lerp(c, RHOMB, 0.0 * nh.smoothstep(0.55, 0.85, ridge) * (1.0 - nh.smoothstep(0.0, 0.08, d1 - d0)))
        return nh.lerp(c, SUTURE, 0.8 * (1.0 - nh.smoothstep(0.01, 0.05, d1 - d0)))

    mb.add(nh.ellipsoid(tuple(c0), (R, R, R * 0.95), subdivisions=5, deform=relief), col)
    # mouth and a crown of long, slender brachioles that spread and curve outward
    apex = c0 + Vector((0, 0, R * 0.86))
    mb.add(nh.ellipsoid(tuple(apex), (0.06, 0.06, 0.025), subdivisions=2), SUTURE)
    for k in range(10):
        a = k / 10 * math.tau + rnd.uniform(-0.1, 0.1)
        o = Vector((math.cos(a), math.sin(a), 0))
        b = apex + o * 0.05 - Vector((0, 0, 0.01))
        L = 0.85 * rnd.uniform(0.9, 1.05)
        pts = []
        for i in range(7):
            t = i / 6
            pts.append(b + o * (0.55 * L * t ** 1.5) + Vector((0, 0, L * 0.85 * (t - 0.25 * t ** 2.5))))
        mb.add(nh.tube(pts, [0.025, 0.023, 0.020, 0.016, 0.012, 0.007, 0.0], sides=6),
               lambda co, n: nh.lerp(ARM, STEM_DARK, 0.4 * nh.smoothstep(0.7, 1.0, math.cos(co.z * 200))))
    obj = mb.to_object(NAME, roughness=0.6)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, NAME, **ec.VIEWS)
