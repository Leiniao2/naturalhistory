"""
Procedural flamboyant cuttlefish (Metasepia pfefferi, now often Ascarosepion pfefferi;
sand and mud bottoms from northern Australia to the Philippines) for the map.

A small cuttlefish, mantle about 6-8 cm: a broad, short, flattened mantle with a narrow
fin round its edge, three pairs of tall blunt flaps (papillae) standing up on the back,
a wide head with big golden eyes, and eight short, broad arms with flattened membranous
edges held in a bunch in front. It walks over the bottom on its ventral arms and two
flaps under the rear of the mantle. Its warning colours, flickering in waves: mantle
banded chocolate-brown and creamy white with a yellow fin margin; head dark maroon
blotched white; arms hot magenta-pink, white at the base, rimmed yellow, with dark tips.

Pivot at the body centre, faces -Y (arms first, as it walks).

Usage:
  blender --background --python tools/blender/metasepia_pfefferi.py -- [--render out.png]

Output: Assets/Resources/Models/Species/MetasepiaPfefferi.fbx
"""

import math
import sys
from pathlib import Path

from mathutils import Vector, noise

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402

BROWN = (0.30, 0.07, 0.05)      # dark chocolate-maroon
MAROON = (0.48, 0.07, 0.10)
CREAM = (0.97, 0.84, 0.74)
YELLOW = (0.99, 0.80, 0.12)
MAGENTA = (0.92, 0.16, 0.42)
PINKWHITE = (0.98, 0.84, 0.88)
TIPDARK = (0.22, 0.03, 0.06)

MANTLE_C = Vector((0.0, 0.12, 0.04))
MANTLE_R = (0.16, 0.27, 0.095)
ARM_ROOT_Y = -0.27


def mantle_edge(y):
    """Half-width of the mantle at y (for the fin margin)."""
    t = (y - MANTLE_C.y) / MANTLE_R[1]
    return MANTLE_R[0] * math.sqrt(max(0.0, 1.0 - t * t))


def body_color(co, n):
    co = Vector(co)
    w = noise.noise(co * 7.0)
    if co.y > -0.12:   # mantle: transverse waves of brown and cream, yellow fin margin
        f = math.sin(co.y * 34.0 + 1.8 * w + 0.8 * abs(co.x) * 10.0)
        c = nh.lerp(BROWN, CREAM, nh.smoothstep(0.15, 0.55, f))
        c = nh.lerp(c, MAROON, 0.4 * nh.smoothstep(0.3, 0.7, noise.noise(co * 16.0)))
        edge = mantle_edge(co.y)
        if abs(co.x) > edge - 0.012 and abs(co.z - 0.0) < 0.05:
            c = YELLOW
        if n.z < -0.6:
            c = nh.lerp(c, MAROON, 0.6)
        return c
    # head: dark maroon with white blotches
    c = nh.lerp(BROWN, MAROON, 0.5 + 0.5 * w)
    b = noise.noise(co * 13.0 + Vector((4.0, 1.0, 0.0)))
    c = nh.lerp(c, CREAM, nh.smoothstep(0.15, 0.35, b))
    y2 = noise.noise(co * 9.0 + Vector((0.0, 7.0, 3.0)))
    c = nh.lerp(c, YELLOW, 0.8 * nh.smoothstep(0.35, 0.5, y2))   # yellow flashes round the head
    return c


def arm(k, n_arms=8):
    """Arm k: short, broad, flattened, from the arm crown forward in a bunch."""
    a = (k + 0.5) / n_arms * math.tau            # around the y axis, 0 = +x
    ca, sa = math.cos(a), math.sin(a)
    root = Vector((ca * 0.045, ARM_ROOT_Y, 0.045 + sa * 0.035))
    out = Vector((ca * 0.16, -1.0, sa * 0.14)).normalized()   # held together in a bunch
    length = 0.13 + 0.03 * max(0.0, sa)           # short arms in a bunch; the dorsal ones a little longer
    pts, radii = [], []
    for i in range(9):
        t = i / 8
        p = root + out * length * t
        if sa < 0.2:   # ventral and lateral arms bend down to walk on
            p += Vector((ca * 0.02 * t, -0.02 * t, -0.09 * t * t))
        else:          # dorsal arms curl up and back at the tip
            p += Vector((ca * 0.02 * t, 0.03 * t * t, 0.07 * t * t))
        pts.append(tuple(p))
        radii.append(0.026 * (1 - 0.6 * t))
    radii[-1] = 0.008
    flat = (1.7, 0.75) if sa > -0.3 else (1.2, 0.9)

    def col(co, _n, root=root, length=length):
        t = (Vector(co) - root).length / length
        c = nh.lerp(PINKWHITE, MAGENTA, nh.smoothstep(0.15, 0.45, t))
        c = nh.lerp(c, TIPDARK, nh.smoothstep(0.82, 0.97, t))
        side = abs(_n.dot(Vector((0, 0, 1))))
        if side < 0.35 and 0.25 < t < 0.85:      # the arms' flattened edges, rimmed yellow
            c = nh.lerp(c, YELLOW, 0.85)
        return c
    return nh.tube(pts, radii, sides=12, scale_xy=flat), col


def papilla(base, h, lean):
    base = Vector(base)
    tip = base + Vector((0, lean, h))
    pts = [base - Vector((0, 0, 0.02)), base.lerp(tip, 0.45), base.lerp(tip, 0.85), tip]
    bm = nh.tube([tuple(p) for p in pts], [0.030, 0.026, 0.018, 0.0], sides=12, scale_xy=(0.35, 1.0))  # blunt flat flaps

    def col(co, _n, b=base, h=h):
        t = (co.z - b.z) / h
        return nh.lerp(BROWN, YELLOW, nh.smoothstep(0.55, 0.95, t))
    return bm, col


def build():
    parts = nh.MeshBuilder()
    grey = (0.5, 0.5, 0.5)
    parts.add(nh.uv_ellipsoid(tuple(MANTLE_C), MANTLE_R, 32, 16,
                              deform=lambda v: 1.0 - 0.12 * max(0.0, -v.z)), grey)          # flat-bellied mantle
    parts.add(nh.ellipsoid((0, -0.17, 0.05), (0.13, 0.11, 0.09), subdivisions=4), grey)       # head
    for sx in (-1, 1):
        parts.add(nh.ellipsoid((sx * 0.09, -0.17, 0.10), (0.05, 0.06, 0.05), subdivisions=3), grey)  # eye bulges
    # narrow fin round the mantle
    parts.add(nh.uv_ellipsoid(tuple(MANTLE_C + Vector((0, 0.01, -0.005))), (MANTLE_R[0] + 0.025, MANTLE_R[1] + 0.01, 0.012), 40, 8), grey)
    # two walking flaps under the rear of the mantle
    for sx in (-1, 1):
        parts.add(nh.ellipsoid((sx * 0.06, 0.18, -0.06), (0.03, 0.06, 0.02), subdivisions=3), grey)
    fused = parts.fuse(voxel=0.009, smooth=5, smooth_factor=0.5, max_tris=9000)

    mb = nh.MeshBuilder()
    mb.add(fused, color=body_color)
    for k in range(8):
        bm, col = arm(k)
        mb.add(bm, col)
    # three pairs of tall blunt papillae on the back
    for y, h in ((-0.02, 0.07), (0.12, 0.085), (0.26, 0.06)):
        for sx in (-1, 1):
            zt = MANTLE_C.z + MANTLE_R[2] * math.sqrt(max(0.0, 1 - ((y - MANTLE_C.y) / MANTLE_R[1]) ** 2 - 0.25))
            bm, col = papilla((sx * 0.07, y, zt), h, 0.03)
            mb.add(bm, col)
    # golden eyes with a dark W pupil
    for sx in (-1, 1):
        at = Vector((sx * 0.125, -0.175, 0.115))
        nh.eye(mb, at, (sx * 0.85, -0.25, 0.45), 0.028, MAROON, iris=(0.90, 0.72, 0.22))
    obj = mb.to_object("MetasepiaPfefferi", roughness=0.35)
    vs = obj.data.vertices
    lo = Vector((min(v.co.x for v in vs), min(v.co.y for v in vs), min(v.co.z for v in vs)))
    hi = Vector((max(v.co.x for v in vs), max(v.co.y for v in vs), max(v.co.z for v in vs)))
    c = (lo + hi) / 2
    for v in vs:
        v.co -= c
    return obj


if __name__ == "__main__":
    nh.run(build, "MetasepiaPfefferi", background=(0.05, 0.16, 0.22), views=((35, 30), (-90, 8), (0, 85)))
