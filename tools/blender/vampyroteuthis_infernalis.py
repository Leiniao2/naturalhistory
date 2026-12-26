"""
Procedural vampire squid (Vampyroteuthis infernalis, oxygen-starved deep midwaters
worldwide) for map colonies (Swim style). A small, dark red-black cephalopod about 30 cm
long: a gelatinous mantle with a pair of small fins, a head with huge blue eyes, and eight
arms webbed together almost to the tips by a fleshy, spine-covered cape it can turn inside
out over its whole body as a startle defence. Two long, thin, retractile sensory filaments
(much longer than the body) trail from between the arms, and small light-producing
photophores dot the arm tips. Pivot at the body centre, faces -Y.

Usage:
  blender --background --python tools/blender/vampyroteuthis_infernalis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/VampyroteuthisInfernalis.fbx
"""

import math
import sys
from pathlib import Path

import bmesh
from mathutils import Vector, noise

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402

SKIN = (0.20, 0.05, 0.07)
DARK = (0.10, 0.02, 0.03)
PALE = (0.34, 0.12, 0.14)
SPINE = (0.42, 0.18, 0.18)
WEB = (0.16, 0.04, 0.06)
PHOTO = (0.55, 0.70, 0.95)
EYE = (0.05, 0.05, 0.25)
IRIS = (0.30, 0.45, 0.85)


def arm_points(k, n_arms=8):
    """Arm k: leaves the arm crown, spreads out with the web stretched between the arms
    almost to the tips, only the last fraction free."""
    a = (k + 0.5) / n_arms * math.tau
    d = Vector((math.cos(a), math.sin(a), 0))
    side = Vector((-d.y, d.x, 0))
    curl = 1 if k % 2 else -1
    length = 0.42
    pts, radii = [], []
    n = 18
    for i in range(n):
        t = i / (n - 1)
        r = 0.065 + length * t
        bend = side * curl * (0.05 * t * t)
        z = -0.04 - 0.05 * math.sin(t * math.pi * 0.7)
        p = d * r + bend + Vector((0, -0.02, z))
        pts.append(tuple(p))
        radii.append(0.028 * (1 - t) ** 1.0 + 0.0035)
    radii[-1] = 0.0
    return pts, radii


def web_panel(k, n_arms, pts_a, pts_b, frac=0.78):
    """A thin webbed sheet joining two neighbouring arms from the crown out to `frac` of
    their length, fleshy and dark, with the free arm tips poking past its edge."""
    bm = bmesh.new()
    n = int(len(pts_a) * frac)
    for i in range(n - 1):
        a0, a1 = Vector(pts_a[i]), Vector(pts_a[i + 1])
        b0, b1 = Vector(pts_b[i]), Vector(pts_b[i + 1])
        mid_a = a0.lerp(b0, 0.5) + (a0 - b0).cross(Vector((0, 0, 1))).normalized() * 0.0
        va0 = bm.verts.new(a0.lerp(b0, 0.12))
        va1 = bm.verts.new(a1.lerp(b1, 0.12))
        vb0 = bm.verts.new(a0.lerp(b0, 0.88))
        vb1 = bm.verts.new(a1.lerp(b1, 0.88))
        f = bm.faces.new([va0, va1, vb1, vb0])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def filament(sx):
    """A long, thin retractile sensory filament trailing from between the arms."""
    n = 30
    pts, radii = [], []
    for i in range(n):
        t = i / (n - 1)
        x = sx * (0.02 + 0.55 * t ** 1.3)
        z = -0.05 - 0.35 * t + 0.05 * math.sin(t * math.pi * 3) * t
        y = -0.02 - 0.05 * t
        pts.append((x, y, z))
        radii.append(0.006 * (1 - t) ** 1.5 + 0.0008)
    radii[-1] = 0.0
    return pts, radii


def skin_color(co, n):
    up = nh.smoothstep(-0.2, 0.6, n.z)
    col = nh.lerp(PALE, SKIN, 0.6 + 0.3 * up)
    sp = noise.noise(co * 16.0)
    col = nh.lerp(col, DARK, nh.smoothstep(0.1, 0.5, sp) * 0.5)
    return col


def build():
    parts = nh.MeshBuilder()
    grey = (0.5, 0.5, 0.5)
    parts.add(nh.ellipsoid((0, 0.09, 0.02), (0.12, 0.15, 0.115), subdivisions=4), grey)
    parts.add(nh.ellipsoid((0, -0.02, 0.0), (0.10, 0.09, 0.085), subdivisions=3), grey)
    for sx in (-1, 1):
        parts.add(nh.ellipsoid((sx * 0.072, -0.015, 0.045), (0.05, 0.05, 0.05), subdivisions=3), grey)
    parts.add(nh.ellipsoid((0, -0.03, -0.07), (0.16, 0.16, 0.03), subdivisions=3), grey)
    arm_pts = []
    for k in range(8):
        pts, radii = arm_points(k)
        arm_pts.append(pts)
        parts.add(nh.tube(pts, radii, sides=8, cap_start=False), grey)
    fused = parts.fuse(voxel=0.0075, smooth=5, smooth_factor=0.5, max_tris=8500)

    mb = nh.MeshBuilder()
    mb.add(fused, color=skin_color)
    # web between neighbouring arms, with fleshy spines along its free edge
    for k in range(8):
        j = (k + 1) % 8
        mb.add(web_panel(k, 8, arm_pts[k], arm_pts[j]),
               color=lambda co, n: nh.lerp(WEB, DARK, 0.3))
    for k in range(8):
        pts = arm_pts[k]
        for i in range(int(len(pts) * 0.78), len(pts), 3):
            p = Vector(pts[i])
            mb.add(nh.ellipsoid(tuple(p), (0.008, 0.008, 0.012), subdivisions=1), SPINE)
        tip = Vector(pts[-1])
        mb.add(nh.ellipsoid(tuple(tip), (0.006, 0.006, 0.006), subdivisions=1), PHOTO)
    for sx in (-1, 1):
        at = Vector((sx * 0.12, -0.02, 0.09))
        nh.eye(mb, at, (sx * 0.85, -0.3, 0.45), 0.034, SKIN, iris=IRIS, lid=False)
    for sx in (-1, 1):
        pts, radii = filament(sx)
        mb.add(nh.tube(pts, radii, sides=4, cap_start=False), PALE)
    # small paired fins on the mantle
    import nh_foil
    for sx in (-1, 1):
        fin = nh_foil.foil((sx * 0.1, 0.12, 0.0), (0, 1, 0), (sx, 0, 0),
                           [(0.0, -0.02, 0.05), (0.03, 0.0, 0.045), (0.055, 0.03, 0.03)], 0.012, rows=8, nc=7)
        mb.add(fin, color=lambda co, n: nh.lerp(SKIN, DARK, 0.4))
    obj = mb.to_object("VampyroteuthisInfernalis", roughness=0.3)
    vs = obj.data.vertices
    lo = Vector((min(v.co.x for v in vs), min(v.co.y for v in vs), min(v.co.z for v in vs)))
    hi = Vector((max(v.co.x for v in vs), max(v.co.y for v in vs), max(v.co.z for v in vs)))
    c = (lo + hi) / 2
    for v in vs:
        v.co -= c
    return obj


if __name__ == "__main__":
    nh.run(build, "VampyroteuthisInfernalis", background=(0.02, 0.03, 0.06), views=((35, 25), (-90, 8), (0, 85)))
