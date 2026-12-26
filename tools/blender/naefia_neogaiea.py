"""
Procedural Naefia neogaiea (Late Cretaceous coleoid, order Diplobelida, from the cold seas
off what is now Chile) for map colonies (Swim style). Unlike its belemnite relatives it lost
the external rostrum (guard), keeping only a thin internal shell shown as a pale ridge down
the back - a mosaic of belemnite and squid-like features linking the armoured belemnites to
the soft-bodied squid and octopus line. A slender, agile, torpedo-shaped mantle with small
fins, a head with large eyes and ten arms with rows of small hooks. Pivot at the body
centre, arms forward (-Y), back up (+Z).

Usage:
  blender --background --python tools/blender/naefia_neogaiea.py -- [--render out.png]

Output: Assets/Resources/Models/Species/NaefiaNeogaiea.fbx
"""

import math
import sys
from pathlib import Path

import bmesh
from mathutils import Vector, noise

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402

PALE = (0.86, 0.80, 0.72)
DORSAL = (0.52, 0.34, 0.34)
SPOT = (0.36, 0.20, 0.22)
GLADIUS = (0.88, 0.82, 0.74)
FIN = (0.80, 0.62, 0.60)
FIN_EDGE = (0.56, 0.36, 0.36)
ARM = (0.74, 0.54, 0.52)
HOOK = (0.95, 0.90, 0.82)
EYE = (0.03, 0.03, 0.05)
IRIS = (0.55, 0.52, 0.28)

Y_COLLAR, Y_END = -0.28, 0.62


def _interp(table, y):
    if y <= table[0][0]:
        return table[0][1]
    for (y0, v0), (y1, v1) in zip(table, table[1:]):
        if y <= y1:
            t = (y - y0) / (y1 - y0)
            t = t * t * (3 - 2 * t)
            return v0 + (v1 - v0) * t
    return table[-1][1]


MANTLE_R = [(-0.30, 0.072), (-0.22, 0.080), (-0.04, 0.082), (0.22, 0.078), (0.42, 0.066),
            (0.52, 0.054), (0.58, 0.042), (0.605, 0.026), (0.618, 0.010), (0.625, 0.002)]


def mr(y):
    return _interp(MANTLE_R, y)


def mantle():
    bm = bmesh.new()
    ny, na = 36, 22
    rings = []
    for i in range(ny):
        y = Y_COLLAR - 0.02 + (Y_END - Y_COLLAR + 0.02) * i / (ny - 1)
        r = mr(y)
        if i == ny - 1:
            rings.append([bm.verts.new((0, y, 0))])
            continue
        rings.append([bm.verts.new((r * math.cos(k / na * math.tau), y, r * 0.9 * math.sin(k / na * math.tau)))
                      for k in range(na)])
    bm.faces.new(list(reversed(rings[0])))
    for a, b in zip(rings, rings[1:]):
        for k in range(na):
            j = (k + 1) % na
            if len(b) == 1:
                bm.faces.new([a[k], a[j], b[0]])
            else:
                bm.faces.new([a[k], a[j], b[j], b[k]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def body_color(p, n):
    r = max(math.hypot(p.x, p.z), 1e-3)
    up = nh.smoothstep(-0.3, 0.7, p.z / r)
    col = nh.lerp(PALE, DORSAL, up * 0.8)
    sp = noise.noise(p * 28.0)
    col = nh.lerp(col, SPOT, nh.smoothstep(0.30, 0.50, sp) * (0.3 + 0.5 * up))
    if p.y > Y_COLLAR and p.z > 0:
        g = nh.smoothstep(0.03, 0.01, abs(p.x)) * nh.smoothstep(0.58, 0.46, p.y)
        col = nh.lerp(col, GLADIUS, 0.8 * g)
    return col


def fin(sign):
    import nh_foil
    st = [(0.0, 0.40, 0.66), (0.035, 0.37, 0.655), (0.065, 0.39, 0.63), (0.09, 0.43, 0.59),
          (0.10, 0.47, 0.55)]
    x0 = sign * 0.002
    return nh_foil.foil((x0, 0.0, 0.0), (0, 1, 0), (sign, 0, 0), st, 0.013, rows=12, nc=8)


def fin_color(co, n):
    u = abs(co.x)
    col = nh.lerp(FIN, FIN_EDGE, nh.smoothstep(0.06, 0.1, u))
    return nh.lerp(col, SPOT, nh.smoothstep(0.35, 0.55, noise.noise(co * 32.0)) * 0.4)


ARM_BASE_Y = -0.42


def arm_path(k):
    a = k / 10 * math.tau + math.pi / 10
    ring = 0.048
    length = 0.26 + 0.025 * math.cos(a * 2.0)
    pts, radii = [], []
    n = 12
    for i in range(n):
        t = i / (n - 1)
        spread = ring * (1.0 + math.sin(t * math.pi * 0.85)) * (1.0 - 0.3 * t)
        curl = 0.03 * t * t
        x = math.cos(a) * spread + curl * math.cos(a + 1.2)
        z = math.sin(a) * spread * 0.9 + curl * math.sin(a + 1.2) - 0.015 * t
        pts.append((x, ARM_BASE_Y + 0.04 - length * t, z))
        radii.append(0.020 * (1.0 - 0.85 * t) + 0.0016)
    radii[-1] = 0.0
    return pts, radii, a


def arm_color(a):
    inward = Vector((-math.cos(a), 0.0, -math.sin(a)))

    def fn(co, n):
        facing_in = n.dot(inward)
        col = nh.lerp(ARM, (0.62, 0.42, 0.40), 0.4 * nh.smoothstep(0.0, -0.6, facing_in))
        if facing_in > 0.3:
            s = 0.5 + 0.5 * math.sin(co.y * 170.0)
            col = nh.lerp(col, HOOK, nh.smoothstep(0.6, 0.9, s) * nh.smoothstep(0.3, 0.65, facing_in) * 0.6)
        return col
    return fn


def build():
    parts = nh.MeshBuilder()
    grey = (0.5, 0.5, 0.5)
    parts.add(mantle(), grey)
    parts.add(nh.ellipsoid(center=(0, -0.34, 0.0), radii=(0.076, 0.1, 0.068), subdivisions=3), grey)
    for s in (-1, 1):
        parts.add(nh.ellipsoid(center=(s * 0.054, -0.34, 0.013), radii=(0.044, 0.056, 0.044), subdivisions=3), grey)
    parts.add(nh.ellipsoid(center=(0, -0.27, 0.0), radii=(0.078, 0.044, 0.07), subdivisions=3), grey)
    parts.add(nh.tube([(0, -0.21, -0.065), (0, -0.30, -0.078), (0, -0.36, -0.068)], [0.026, 0.021, 0.015], sides=10), grey)
    parts.add(nh.ellipsoid(center=(0, -0.42, 0.0), radii=(0.056, 0.05, 0.05), subdivisions=3), grey)
    fused = parts.fuse(voxel=0.019, smooth=4, smooth_factor=0.5)

    mb = nh.MeshBuilder()
    mb.add(fused, color=body_color)
    for s in (-1, 1):
        mb.add(fin(s), color=fin_color, smooth=False)
        c = Vector((s * 0.089, -0.345, 0.021))
        mb.add(nh.ellipsoid(center=c, radii=(0.027, 0.039, 0.036), subdivisions=2),
               color=lambda co, n, s=s: EYE if n.x * s > 0.55 else IRIS)
    for k in range(10):
        pts, radii, a = arm_path(k)
        mb.add(nh.tube(pts, radii, sides=6, cap_start=False), color=arm_color(a))
    obj = mb.to_object("NaefiaNeogaiea", roughness=0.35)
    corners = [Vector(c) for c in obj.bound_box]
    centre = sum(corners, Vector()) / 8
    for v in obj.data.vertices:
        v.co -= centre
    return obj


if __name__ == "__main__":
    nh.run(build, "NaefiaNeogaiea", background=(0.05, 0.16, 0.22),
           views=((35, 25), (-90, 8), (150, 35), (0, 90)))
