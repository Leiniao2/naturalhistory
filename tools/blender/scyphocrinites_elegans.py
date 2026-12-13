"""
Procedural Scyphocrinites elegans (latest Silurian to earliest Devonian camerate crinoid,
found worldwide, especially in Morocco and Bohemia) for map colonies (Float style).

A giant sea lily that hung upside down from the sea surface: at the top of its long
stem (up to a few metres) sat a "lobolith", a big, many-chambered bulb of plates that
is thought to have acted as a float; the stem hung straight down from it, and at its
lower end the large cup-shaped crown opened downward into ten long arms that branched
again and again into a dense, feathery fan to sieve plankton. Waterline at z = 0 (the
float just breaking the surface). Pale ivory float and stem, rose-brown crown.
Faces -Y.

Usage:
  blender --background --python tools/blender/scyphocrinites_elegans.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ScyphocrinitesElegans.fbx
"""

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector, noise  # noqa: E402

import nh_model as nh  # noqa: E402
import nh_jur_kit as kit  # noqa: E402

NAME = "ScyphocrinitesElegans"
FLOAT = (0.86, 0.80, 0.66)
FLOAT_DARK = (0.56, 0.48, 0.36)
STEM = (0.80, 0.72, 0.58)
STEM_DARK = (0.56, 0.48, 0.38)
CUP = (0.62, 0.38, 0.32)
CUP_DARK = (0.40, 0.22, 0.18)
ARM = (0.74, 0.46, 0.38)
ARM_TIP = (0.94, 0.76, 0.62)

STEM_L = 1.05
LOB_R = 0.13     # lobolith radius (10-20 cm diameter on a ~3 m animal; drawn a little large to read on the map)


def float_col(co, n):
    # lobolith: four chambered lobes of small plates; dark seams between the lobes
    a = math.atan2(co.y, co.x)
    seam = nh.smoothstep(0.80, 0.97, abs(math.cos(a * 2.0)))
    d = noise.voronoi(co * 60.0, distance_metric="DISTANCE", exponent=2.5)[0]
    plate = nh.smoothstep(0.0, 0.2, d[1] - d[0])
    c = nh.lerp(FLOAT_DARK, FLOAT, 0.35 + 0.65 * plate)
    return nh.lerp(c, FLOAT_DARK, 0.7 * seam)


def calyx_col(co, n):
    d = noise.voronoi(co * 75.0, distance_metric="DISTANCE", exponent=2.5)[0]
    return nh.lerp(CUP_DARK, CUP, nh.smoothstep(0.0, 0.25, d[1] - d[0]))


def build():
    rng = random.Random(11)
    mb = nh.MeshBuilder()
    # lobolith: a bulbous, four-lobed chambered float, mostly under water
    def lob(v):
        a = math.atan2(v.y, v.x)
        return (1.0 + 0.16 * abs(math.cos(2 * a)) ** 0.6 * (1 - abs(v.z)) - 0.10 * max(0.0, -v.z) ** 3)
    mb.add(nh.uv_ellipsoid((0, 0, -LOB_R * 0.45), (LOB_R, LOB_R, LOB_R * 0.9), 32, 18, deform=lob), float_col)
    # stem hanging down, slightly swaying, with dark columnal joints
    n = 18
    z0 = -LOB_R * 1.25
    pts = [Vector((0.06 * math.sin(t * 2.0) * t, 0.04 * math.sin(t * 3.1) * t, z0 - STEM_L * t))
           for t in [i / n for i in range(n + 1)]]
    mb.add(nh.tube(pts, [0.024 - 0.006 * i / n for i in range(n + 1)], sides=8),
           lambda co, nn: STEM_DARK if math.cos(co.z * 160.0) > 0.7 else STEM)
    c = pts[-1]
    # calyx: a big, knobbly cup of many small plates (~10 cm high), widening downward from the
    # stem into the fixed lower arm divisions (camerate: they are built into the cup wall)
    ring = [0.0, 0.03, 0.06, 0.09, 0.12, 0.14]
    rad = [0.026, 0.045, 0.070, 0.088, 0.098, 0.095]
    cb = nh.tube([c + Vector((0, 0, 0.01 - z)) for z in ring], rad, sides=20)
    for v in cb.verts:
        a = math.atan2(v.co.y - c.y, v.co.x - c.x)
        k = 1.0 + 0.07 * max(0.0, math.cos(10 * a)) + 0.035 * noise.noise(v.co * 60.0)
        v.co.x = c.x + (v.co.x - c.x) * k
        v.co.y = c.y + (v.co.y - c.y) * k
    mb.add(cb, calyx_col)
    base = c + Vector((0, 0, -0.13))

    def col(co, nn):
        return nh.lerp(ARM, ARM_TIP, nh.smoothstep(0.08, 0.40, (co - base).length))

    def arm(p, d, L, r, level):
        steps = 3
        q = Vector(p)
        dd = Vector(d)
        path = [q.copy()]
        for _ in range(steps):
            dd = (dd + Vector((0, 0, -0.10))).normalized()
            q = q + dd * (L / steps)
            path.append(q.copy())
        last = level == 2
        mb.add(kit.limb(path, [r, r * 0.9, r * 0.8, r * 0.6 if not last else 0.0], sides=5, steps=1), col)
        # dense pinnules: a fringe on both sides of every free arm branch
        side = dd.cross(Vector((0, 0, 1)))
        if side.length > 1e-4:
            side.normalize()
            m = 4 if level == 0 else 7
            for k in range(m):
                t = (k + 0.5) / m
                b = path[0].lerp(path[-1], t)
                for sg in (-1, 1):
                    tip = b + (side * sg * 0.8 + dd * 0.6 + Vector((0, 0, -0.1))).normalized() * L * 0.32
                    mb.add(nh.tube([b, tip], [r * 0.5, 0.0], sides=3), col, smooth=False)
        if level < 2:
            perp = dd.cross(Vector((0, 0, 1)))
            if perp.length < 1e-4:
                perp = Vector((1, 0, 0))
            perp.normalize()
            for sg in (-1, 1):
                nd = (dd + perp * sg * 0.16 + Vector((rng.uniform(-0.04, 0.04),) * 3)).normalized()
                arm(q, nd, L * (1.8 if level == 0 else 0.9), r * 0.8, level + 1)

    # ten arms, fixed into the calyx for their first two divisions, then free and pinnulate,
    # spread into a deep funnel (feeding posture)
    for k in range(10):
        a = k / 10 * math.tau + rng.uniform(-0.05, 0.05)
        out = Vector((math.cos(a), math.sin(a), 0))
        arm(base + out * 0.085, (out * 0.42 + Vector((0, 0, -0.9))).normalized(), 0.08, 0.020, 0)
    obj = kit.finish(mb, NAME, pivot="none", roughness=0.6)
    return obj


if __name__ == "__main__":
    nh.run(build, NAME, background=(0.04, 0.10, 0.13), views=((35, 10), (-90, 0), (30, -40)))
