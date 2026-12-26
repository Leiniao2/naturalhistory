"""
Procedural common blanket octopus (Tremoctopus violaceus, open ocean worldwide) for map
colonies, modelled as the much larger female. A slender-armed pelagic octopus with an
enormous, rippling, iridescent blue-violet web stretched between its longer arms, far
bigger than the body itself, which it can spread wide to look much larger. Two of the
shorter arms carry pale, beaded, whip-like fragments of a Portuguese man o' war's stinging
tentacles, torn off and carried as weapons. Pivot at the body centre, faces -Y.

Usage:
  blender --background --python tools/blender/tremoctopus_violaceus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/TremoctopusViolaceus.fbx
"""

import math
import sys
from pathlib import Path

import bmesh
from mathutils import Vector, noise

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402

SKIN = (0.46, 0.34, 0.62)
SHEEN = (0.70, 0.56, 0.86)
UNDER = (0.80, 0.74, 0.90)
WEB = (0.52, 0.40, 0.70)
WEB_EDGE = (0.30, 0.20, 0.46)
EYE = (0.04, 0.03, 0.06)
IRIS = (0.62, 0.50, 0.30)
STING = (0.85, 0.80, 0.70)
STING_BEAD = (0.55, 0.20, 0.22)


def arm_points(k, n_arms=8, weapon=False):
    a = (k + 0.5) / n_arms * math.tau
    d = Vector((math.cos(a), math.sin(a), 0))
    curl = 1 if k % 2 else -1
    length = 0.30 if weapon else 0.62
    pts, radii = [], []
    n = 20
    for i in range(n):
        t = i / (n - 1)
        r = 0.05 + length * t
        side = Vector((-d.y, d.x, 0)) * curl * 0.08 * t * t
        z = -0.03 - 0.06 * math.sin(t * math.pi * 0.6)
        p = d * r + side + Vector((0, -0.01, z))
        pts.append(tuple(p))
        radii.append((0.012 if weapon else 0.020) * (1 - t) ** 1.0 + 0.0022)
    radii[-1] = 0.0
    return pts, radii


def web_panel(pts_a, pts_b, frac=0.92):
    bm = bmesh.new()
    n = int(len(pts_a) * frac)
    for i in range(n - 1):
        a0, a1 = Vector(pts_a[i]), Vector(pts_a[i + 1])
        b0, b1 = Vector(pts_b[i]), Vector(pts_b[i + 1])
        # a ruffled, wavy edge rather than a flat sheet
        ruf = 0.012 * math.sin(i * 1.3)
        va0 = bm.verts.new(a0.lerp(b0, 0.08) + Vector((0, 0, ruf)))
        va1 = bm.verts.new(a1.lerp(b1, 0.08) + Vector((0, 0, ruf)))
        vb0 = bm.verts.new(a0.lerp(b0, 0.92))
        vb1 = bm.verts.new(a1.lerp(b1, 0.92))
        bm.faces.new([va0, va1, vb1, vb0])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def skin_color(co, n):
    up = nh.smoothstep(-0.2, 0.5, n.z)
    col = nh.lerp(UNDER, SKIN, up)
    sh = noise.noise(co * 10.0)
    col = nh.lerp(col, SHEEN, nh.smoothstep(0.2, 0.55, sh) * 0.5 * up)
    return col


def build():
    parts = nh.MeshBuilder()
    grey = (0.5, 0.5, 0.5)
    parts.add(nh.ellipsoid((0, 0.08, 0.02), (0.085, 0.11, 0.08), subdivisions=4), grey)
    parts.add(nh.ellipsoid((0, -0.02, 0.0), (0.072, 0.065, 0.058), subdivisions=3), grey)
    for sx in (-1, 1):
        parts.add(nh.ellipsoid((sx * 0.050, -0.012, 0.035), (0.032, 0.032, 0.032), subdivisions=3), grey)
    WEAPON = (1, 5)
    arm_pts = []
    for k in range(8):
        pts, radii = arm_points(k, weapon=(k in WEAPON))
        arm_pts.append(pts)
        parts.add(nh.tube(pts, radii, sides=7, cap_start=False), grey)
    fused = parts.fuse(voxel=0.007, smooth=5, smooth_factor=0.5, max_tris=9500)

    mb = nh.MeshBuilder()
    mb.add(fused, color=skin_color)
    for k in range(8):
        j = (k + 1) % 8
        if k in WEAPON or j in WEAPON:
            continue
        mb.add(web_panel(arm_pts[k], arm_pts[j]),
               color=lambda co, n: nh.lerp(WEB, WEB_EDGE, 0.3 + 0.4 * nh.smoothstep(0.0, 0.3, abs(n.z))))
    for sx in (-1, 1):
        at = Vector((sx * 0.077, -0.016, 0.062))
        nh.eye(mb, at, (sx * 0.8, -0.35, 0.45), 0.017, SKIN, iris=IRIS)
    # stolen Portuguese man o' war tentacles: pale beaded whips held in two arms
    for k in WEAPON:
        a = (k + 0.5) / 8 * math.tau
        d = Vector((math.cos(a), math.sin(a), 0))
        base = d * 0.33 + Vector((0, -0.01, -0.06))
        n = 26
        pts, radii = [], []
        for i in range(n):
            t = i / (n - 1)
            wig = 0.03 * math.sin(t * math.pi * 4 + a)
            p = base + d * (0.35 * t) + Vector((wig, 0, -0.02 * t))
            pts.append(tuple(p))
            radii.append(0.006 * (1 - 0.6 * t) + 0.0012)
        mb.add(nh.tube(pts, radii, sides=5, cap_start=False), STING)
        for i in range(3, n - 1, 4):
            mb.add(nh.ellipsoid(pts[i], (0.009, 0.009, 0.009), subdivisions=1), STING_BEAD)
    obj = mb.to_object("TremoctopusViolaceus", roughness=0.3)
    vs = obj.data.vertices
    lo = Vector((min(v.co.x for v in vs), min(v.co.y for v in vs), min(v.co.z for v in vs)))
    hi = Vector((max(v.co.x for v in vs), max(v.co.y for v in vs), max(v.co.z for v in vs)))
    c = (lo + hi) / 2
    for v in vs:
        v.co -= c
    return obj


if __name__ == "__main__":
    nh.run(build, "TremoctopusViolaceus", background=(0.04, 0.12, 0.2), views=((35, 25), (-90, 8), (0, 85)))
