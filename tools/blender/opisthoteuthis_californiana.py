"""
Procedural flapjack octopus (Opisthoteuthis californiana, cold North Pacific deep-sea
floor) for map colonies. A small, gelatinous, umbrella-shaped octopus: a short, rounded
mantle and eight short arms webbed together almost to the tips, so the whole animal
flattens like a pancake when it settles onto the mud. A pair of large, ear-like fins above
the eyes beat gently to help it glide, "Dumbo octopus" style. Pale translucent pink,
crawling with its web spread. Pivot at the body centre, faces -Y.

Usage:
  blender --background --python tools/blender/opisthoteuthis_californiana.py -- [--render out.png]

Output: Assets/Resources/Models/Species/OpisthoteuthisCaliforniana.fbx
"""

import math
import sys
from pathlib import Path

from mathutils import Vector, noise

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_foil  # noqa: E402

SKIN = (0.92, 0.72, 0.72)
MOTTLE = (0.80, 0.56, 0.58)
UNDER = (0.96, 0.84, 0.82)
EYE = (0.04, 0.03, 0.04)
IRIS = (0.55, 0.35, 0.30)
FIN = (0.90, 0.68, 0.68)
FIN_EDGE = (0.74, 0.48, 0.48)


def arm_points(k, n_arms=8):
    """Short arm, almost fully webbed, spreading flat and slightly curling at the free tip."""
    a = (k + 0.5) / n_arms * math.tau
    d = Vector((math.cos(a), math.sin(a), 0))
    curl = 1 if k % 2 else -1
    length = 0.40
    pts, radii = [], []
    n = 16
    for i in range(n):
        t = i / (n - 1)
        r = 0.06 + length * t
        side = Vector((-d.y, d.x, 0)) * curl * 0.03 * t * t
        z = -0.02 - 0.015 * math.sin(t * math.pi * 0.7)
        p = d * r + side + Vector((0, -0.01, z))
        pts.append(tuple(p))
        radii.append(0.024 * (1 - t) ** 0.9 + 0.003)
    radii[-1] = 0.0
    return pts, radii


def web_panel(pts_a, pts_b, frac=0.86):
    import bmesh
    bm = bmesh.new()
    n = int(len(pts_a) * frac)
    for i in range(n - 1):
        a0, a1 = Vector(pts_a[i]), Vector(pts_a[i + 1])
        b0, b1 = Vector(pts_b[i]), Vector(pts_b[i + 1])
        va0 = bm.verts.new(a0.lerp(b0, 0.1))
        va1 = bm.verts.new(a1.lerp(b1, 0.1))
        vb0 = bm.verts.new(a0.lerp(b0, 0.9))
        vb1 = bm.verts.new(a1.lerp(b1, 0.9))
        bm.faces.new([va0, va1, vb1, vb0])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def skin_color(co, n):
    up = nh.smoothstep(-0.2, 0.5, n.z)
    col = nh.lerp(UNDER, SKIN, up)
    m = noise.noise(co * 14.0)
    col = nh.lerp(col, MOTTLE, nh.smoothstep(0.15, 0.5, m) * 0.4 * up)
    return col


def build():
    parts = nh.MeshBuilder()
    grey = (0.5, 0.5, 0.5)
    parts.add(nh.ellipsoid((0, 0.07, 0.03), (0.135, 0.15, 0.10), subdivisions=4), grey)
    parts.add(nh.ellipsoid((0, -0.03, 0.0), (0.105, 0.09, 0.075), subdivisions=3), grey)
    for sx in (-1, 1):
        parts.add(nh.ellipsoid((sx * 0.075, -0.02, 0.045), (0.045, 0.045, 0.04), subdivisions=3), grey)
    arm_pts = []
    for k in range(8):
        pts, radii = arm_points(k)
        arm_pts.append(pts)
        parts.add(nh.tube(pts, radii, sides=8, cap_start=False), grey)
    fused = parts.fuse(voxel=0.008, smooth=5, smooth_factor=0.55, max_tris=9000)

    mb = nh.MeshBuilder()
    mb.add(fused, color=skin_color)
    for k in range(8):
        j = (k + 1) % 8
        mb.add(web_panel(arm_pts[k], arm_pts[j]), color=lambda co, n: nh.lerp(SKIN, UNDER, 0.3))
    for sx in (-1, 1):
        at = Vector((sx * 0.10, -0.03, 0.09))
        nh.eye(mb, at, (sx * 0.8, -0.35, 0.45), 0.022, SKIN, iris=IRIS)
    # large ear-like fins above the eyes
    for sx in (-1, 1):
        fin = nh_foil.foil((sx * 0.09, 0.0, 0.085), (0, -1, 0), (sx, 0.3, 0),
                           [(0.0, -0.02, 0.05), (0.035, 0.0, 0.045), (0.065, 0.02, 0.025)], 0.012, rows=9, nc=7)
        mb.add(fin, color=lambda co, n: nh.lerp(FIN, FIN_EDGE, nh.smoothstep(0.03, 0.06, abs(n.x))))
    obj = mb.to_object("OpisthoteuthisCaliforniana", roughness=0.3)
    vs = obj.data.vertices
    lo = Vector((min(v.co.x for v in vs), min(v.co.y for v in vs), min(v.co.z for v in vs)))
    hi = Vector((max(v.co.x for v in vs), max(v.co.y for v in vs), max(v.co.z for v in vs)))
    c = (lo + hi) / 2
    for v in vs:
        v.co -= c
    return obj


if __name__ == "__main__":
    nh.run(build, "OpisthoteuthisCaliforniana", background=(0.04, 0.1, 0.16), views=((35, 30), (-90, 8), (0, 85)))
