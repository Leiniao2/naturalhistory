"""
Procedural Hibolithes hastatus (Middle Jurassic-Early Cretaceous belemnite, one of the
longer-lived belemnite genera) for map colonies (Swim style, swims backward). A squid-like
coleoid about 40 cm long: a streamlined mantle with small fins, a head with large eyes and
ten hooked arms, and inside the back end a long, slender internal guard (rostrum) marked by
one deep groove down its underside, tapering to a sharp point. Faces -Y (arms forward),
pivot at the body centre.

Usage:
  blender --background --python tools/blender/hibolithes_hastatus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/HibolithesHastatus.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector, noise  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_foil as nf  # noqa: E402
import bmesh  # noqa: E402

PALE = (0.80, 0.64, 0.54)
DORSAL = (0.44, 0.24, 0.20)
SPOT = (0.30, 0.14, 0.12)
ARM = (0.66, 0.44, 0.38)
HOOK = (0.93, 0.88, 0.80)
GUARD = (0.78, 0.72, 0.60)
GROOVE = (0.34, 0.28, 0.20)
EYE = (0.03, 0.03, 0.05)
IRIS = (0.58, 0.48, 0.28)


def body_col(co, n):
    up = nh.smoothstep(-0.4, 0.6, n.z)
    c = nh.lerp(PALE, DORSAL, up * 0.85)
    sp = noise.noise(co * 22.0)
    return nh.lerp(c, SPOT, nh.smoothstep(0.30, 0.50, sp) * (0.3 + 0.5 * up))


def grooved_guard(y0, y1, r0, rows=24, sides=28):
    """A long, slender, slowly tapering guard with one deep ventral groove."""
    bm = bmesh.new()
    rings = []
    for i in range(rows + 1):
        t = i / rows
        y = y0 + (y1 - y0) * t
        r = r0 * (1.0 - t) ** 0.72 + 0.0006
        ring = []
        for k in range(sides):
            a = k / sides * math.tau
            groove = math.exp(-((a - math.pi) / 0.5) ** 2) * nh.smoothstep(0.0, 0.3, t) * nh.smoothstep(1.0, 0.6, t)
            rr = r * (1.0 - 0.35 * groove)
            ring.append(bm.verts.new((rr * math.cos(a), y, rr * math.sin(a))))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            bm.faces.new([a[k], a[j], b[j], b[k]])
    c = bm.verts.new((0, y0, 0))
    for k in range(sides):
        bm.faces.new([rings[0][(k + 1) % sides], rings[0][k], c])
    tip = bm.verts.new((0, y1 + 0.003, 0))
    for k in range(sides):
        bm.faces.new([rings[-1][k], rings[-1][(k + 1) % sides], tip])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def guard_col(co, n):
    a = math.atan2(co.z, co.x)
    groove = math.exp(-((a - math.pi) / 0.5) ** 2)
    return nh.lerp(GUARD, GROOVE, nh.smoothstep(0.3, 0.8, groove))


def build():
    parts = nh.MeshBuilder()
    g = (0.5, 0.5, 0.5)
    parts.add(nh.tube([(0, -0.33, 0), (0, -0.21, 0), (0, -0.05, 0), (0, 0.12, 0), (0, 0.22, 0), (0, 0.30, 0)],
                      [0.068, 0.078, 0.078, 0.066, 0.048, 0.032], sides=26), g)
    parts.add(nh.ellipsoid((0, -0.40, 0.0), (0.066, 0.080, 0.058), 3), g)
    for s in (-1, 1):
        parts.add(nh.ellipsoid((s * 0.044, -0.40, 0.013), (0.034, 0.040, 0.034), 3), g)
    parts.add(nh.ellipsoid((0, -0.48, 0.0), (0.046, 0.042, 0.042), 3), g)
    fused = parts.fuse(voxel=0.008, smooth=6, smooth_factor=0.5, max_tris=6500)
    mb = nh.MeshBuilder()
    mb.add(fused, body_col)
    mb.add(grooved_guard(0.26, 1.05, 0.034), guard_col)
    for s in (-1, 1):
        fin = nf.foil((s * 0.038, 0.03, 0.0), (0, 1, 0), (s, 0, 0),
                      [(0.0, -0.02, 0.25), (0.04, 0.01, 0.235), (0.075, 0.05, 0.205), (0.095, 0.085, 0.175)],
                      0.014, rows=9, nc=8)
        mb.add(fin, lambda co, n: nh.lerp(PALE, DORSAL, 0.25 + 0.5 * nh.smoothstep(-0.3, 0.8, n.z)))
        c = Vector((s * 0.076, -0.404, 0.016))
        mb.add(nh.ellipsoid(c, (0.018, 0.027, 0.026), 2), lambda co, n, s=s: EYE if n.x * s > 0.5 else IRIS)
    for k in range(10):
        a = k / 10 * math.tau + math.pi / 10
        L = 0.28 + 0.03 * math.cos(a * 2.0)
        pts, rad = [], []
        for i in range(11):
            t = i / 10
            spread = 0.034 * (1.0 + 1.0 * math.sin(t * math.pi * 0.85)) * (1.0 - 0.2 * t)
            pts.append((math.cos(a) * spread, -0.48 - L * t, math.sin(a) * spread * 0.9 - 0.012 * t))
            rad.append(0.014 * (1.0 - 0.85 * t) + 0.0013)
        rad[-1] = 0.0
        mb.add(nh.tube(pts, rad, sides=6, cap_start=False), ARM)
        for i in range(2, 9, 2):
            p = Vector(pts[i])
            inward = Vector((-math.cos(a), 0, -math.sin(a))) * rad[i]
            mb.add(nh.ellipsoid(tuple(p + inward), (0.0032, 0.0032, 0.0032), 1), HOOK)
    obj = mb.to_object("HibolithesHastatus", roughness=0.35)
    corners = [Vector(c) for c in obj.bound_box]
    centre = sum(corners, Vector()) / 8
    for v in obj.data.vertices:
        v.co -= centre
    return obj


if __name__ == "__main__":
    nh.run(build, "HibolithesHastatus", background=(0.05, 0.16, 0.22), views=((35, 25), (-90, 8), (150, 35)))
