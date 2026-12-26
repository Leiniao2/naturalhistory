"""
Procedural greater argonaut (Argonauta argo, open ocean worldwide) for map colonies,
modelled as the much larger shell-bearing female. A small pelagic octopus whose two
broadened dorsal arms secrete and hold a thin, white, ribbed, coiled eggcase - not a true
mollusc shell, but a floating case she lives in and broods her eggs inside. Six ordinary
arms trail below the shell as she drifts. Pivot at the body centre, faces -Y.

Usage:
  blender --background --python tools/blender/argonauta_argo.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ArgonautaArgo.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_ammonite as am  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

SHELL = (0.94, 0.92, 0.86)
RIB = (0.78, 0.74, 0.62)
KEEL = (0.86, 0.82, 0.72)
SKIN = (0.72, 0.56, 0.46)
UNDER = (0.86, 0.72, 0.62)
SAIL = (0.80, 0.64, 0.54)
EYE = (0.04, 0.03, 0.03)
IRIS = (0.45, 0.32, 0.20)

W = 1.9
K = math.log(W) / math.tau
WHORLS = 1.9
A_END = -math.pi * 0.42
N_PHI = 26
PHI = [(-math.pi + (i + 0.5) / N_PHI * math.tau) for i in range(N_PHI)]


def outer(a):
    return math.exp(K * (a - A_END))


def radial(a):
    return Vector((0.0, -math.cos(a), math.sin(a)))


def section(phi):
    c, s = math.cos(phi), math.sin(phi)
    u = math.copysign(abs(c) ** (2 / 2.0), c)
    v = math.copysign(abs(s) ** (2 / 2.0), s)
    # a sharp keel along the outer edge, like the real eggcase
    u += 0.22 * math.exp(-(phi / 0.12) ** 2)
    return u, v


def shell():
    rings, colors = [], []
    a0 = A_END - WHORLS * math.tau
    a = a0
    i = 0
    while True:
        ro = outer(a)
        rd = outer(a - math.tau) * 0.22
        rc, hh = (ro + rd) / 2, (ro - rd) / 2
        hw = 0.55 * hh
        e = radial(a)
        rib = 1.0 if i % 2 == 0 else 0.0
        ring, cols = [], []
        for phi in PHI:
            u, v = section(phi)
            ap = abs(phi)
            k = 1.0 + 0.05 * rib * nh.smoothstep(0.3, 0.8, ap)
            ring.append(e * (rc + u * hh * k) + Vector((v * hw * k * 0.5, 0, 0)))
            col = nh.lerp(SHELL, RIB, 0.5 * rib * nh.smoothstep(0.2, 0.7, ap))
            col = nh.lerp(col, KEEL, nh.smoothstep(0.08, 0.0, ap))
            cols.append(col)
        rings.append(ring)
        colors.append(cols)
        if a >= A_END - 1e-6:
            break
        ribs = 26
        a = min(A_END, a + math.tau / (2 * ribs))
        i += 1
    ap = radial(A_END) * (outer(A_END) + outer(A_END - math.tau) * 0.22) / 2
    return am.grid_mesh(rings, colors, cap_start=True, cap_end=True), ap, \
        (outer(A_END) - outer(A_END - math.tau) * 0.22) / 2 * 0.55


def skin_color(co, n):
    up = nh.smoothstep(-0.2, 0.5, n.z)
    col = nh.lerp(UNDER, SKIN, up)
    m = noise.noise(co * 18.0)
    return nh.lerp(col, SKIN, nh.smoothstep(0.2, 0.5, m) * 0.3)


def arm_points(k, n_arms, sail=False):
    a = (k + 0.5) / n_arms * math.tau
    d = Vector((math.cos(a), math.sin(a), 0))
    length = 0.26 if sail else 0.20
    pts, radii = [], []
    n = 12
    for i in range(n):
        t = i / (n - 1)
        r = 0.035 + length * t
        z = -0.02 - 0.04 * math.sin(t * math.pi * 0.6)
        p = d * r + Vector((0, -0.01, z))
        pts.append(tuple(p))
        radii.append((0.016 if sail else 0.011) * (1 - t) ** 0.9 + 0.0018)
    radii[-1] = 0.0
    return pts, radii


def build():
    mb = nh.MeshBuilder()
    bm, aperture, hh = shell()
    mb.add(bm, None)

    body_c = aperture + Vector((0, 0.05, 0))
    parts = nh.MeshBuilder()
    grey = (0.5, 0.5, 0.5)
    parts.add(nh.ellipsoid(tuple(body_c), (0.065, 0.075, 0.06), subdivisions=3), grey)
    parts.add(nh.ellipsoid(tuple(body_c + Vector((0, -0.05, 0))), (0.05, 0.05, 0.045), subdivisions=3), grey)
    SAIL_ARMS = (0, 1)
    arm_pts = []
    for k in range(8):
        pts, radii = arm_points(k, 8, sail=(k in SAIL_ARMS))
        pts = [tuple(Vector(p) + body_c + Vector((0, -0.12, 0))) for p in pts]
        arm_pts.append(pts)
        parts.add(nh.tube(pts, radii, sides=7, cap_start=False), grey)
    fused = parts.fuse(voxel=0.007, smooth=5, smooth_factor=0.5, max_tris=6500)
    mb.add(fused, color=skin_color)
    # the two broadened dorsal arms spread as a thin "sail" draped over the shell
    for k in SAIL_ARMS:
        pts = arm_pts[k]
        for i in range(0, len(pts) - 1, 3):
            p0, p1 = Vector(pts[i]), Vector(pts[i + 1])
            out = (p1 - p0).cross(Vector((0, 0, 1))).normalized() * 0.018
            mb.add(nh.tube([tuple(p0 - out), tuple(p0 + out)], [0.004, 0.004], sides=4), SAIL)
    for sx in (-1, 1):
        at = body_c + Vector((sx * 0.052, -0.03, 0.03))
        nh.eye(mb, at, (sx * 0.8, -0.3, 0.4), 0.014, SKIN, iris=IRIS)
    obj = mb.to_object("ArgonautaArgo", roughness=0.4)
    corners = [Vector(c) for c in obj.bound_box]
    centre = sum(corners, Vector()) / 8
    for v in obj.data.vertices:
        v.co -= centre
    return obj


if __name__ == "__main__":
    nh.run(build, "ArgonautaArgo", background=(0.05, 0.14, 0.2), views=((35, 20), (-90, 5), (0, 10)))
