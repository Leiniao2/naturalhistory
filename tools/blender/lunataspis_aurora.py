"""
Procedural Lunataspis aurora (Late Ordovician, about 445 million years ago, the oldest
known horseshoe crab, from shallow-marine Konservat-Lagerstaetten in Manitoba, Canada;
about 4 cm long) for map colonies (Swim style).

A large crescent-shaped (lunate) prosomal shield with a low central cardiac lobe
flanked by weak ophthalmic ridges carrying small compound eyes; a shorter opisthosoma
of separate, freely movable segments with short lateral spines (unlike the fused
abdomen of living horseshoe crabs); and a long, keeled, lance-shaped telson. Walking
legs peek out under the shield. Olive-brown (colour conjectural).
Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/lunataspis_aurora.py -- [--render out.png]

Output: Assets/Resources/Models/Species/LunataspisAurora.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh  # noqa: E402
from mathutils import Vector  # noqa: E402
import nh_model as nh  # noqa: E402

SHELL = (0.40, 0.36, 0.22)
SHELL_LIGHT = (0.60, 0.55, 0.36)
DARK = (0.20, 0.17, 0.10)
UNDER = (0.55, 0.48, 0.32)
EYE = (0.06, 0.05, 0.04)

R = 0.62        # prosoma radius; shield centre at y = 0, front edge at y = -R
H = 0.15        # shield dome height
BACK_MID = 0.19  # y of the shield's concave back margin at the midline
PRE_Y0, PRE_Y1, PRE_W = 0.12, 0.58, 0.42   # broad preabdomen plate
POST_Y1 = 0.82                               # end of the narrow postabdomen rings
TEL_Y1 = 1.56                                # telson tip


def shield_outline(n=72):
    """Horseshoe outline: a front arc swinging back past the sides to the genal corners,
    then a shallow concave back margin."""
    pts = []
    a_end = math.radians(116)
    na = int(n * 0.8)
    for i in range(na + 1):
        a = -a_end + 2 * a_end * i / na
        pts.append((R * math.sin(a), -R * math.cos(a)))
    cx, cy = pts[-1]
    nb = n - na
    for i in range(1, nb):
        t = i / nb
        x = cx * (1 - 2 * t)
        y = BACK_MID + (cy - BACK_MID) * (abs(x) / cx) ** 1.6
        pts.append((x, y))
    return pts


def plate(outline, c, height, rings=14, under=0.25, rim=0.006):
    """Domed plate over a star-shaped outline around c; height(x, y, rho) gives the top.
    The underside is a shallow dome (under * top), so the edge tapers to a thin rim."""
    bm = bmesh.new()
    n = len(outline)
    top, bot = [], []
    for k in range(1, rings + 1):
        rho = k / rings
        rt, rb = [], []
        for (ox, oy) in outline:
            x = c[0] + (ox - c[0]) * rho
            y = c[1] + (oy - c[1]) * rho
            z = height(x, y, rho)
            rt.append(bm.verts.new((x, y, z + rim)))
            rb.append(bm.verts.new((x, y, z * under - rim)))
        top.append(rt)
        bot.append(rb)
    ct = bm.verts.new((c[0], c[1], height(c[0], c[1], 0.0) + rim))
    cb = bm.verts.new((c[0], c[1], height(c[0], c[1], 0.0) * under - rim))
    for j in range(n):
        j2 = (j + 1) % n
        bm.faces.new([ct, top[0][j], top[0][j2]])
        bm.faces.new([cb, bot[0][j2], bot[0][j]])
        for k in range(rings - 1):
            bm.faces.new([top[k][j], top[k + 1][j], top[k + 1][j2], top[k][j2]])
            bm.faces.new([bot[k][j2], bot[k + 1][j2], bot[k + 1][j], bot[k][j]])
        bm.faces.new([top[-1][j], bot[-1][j], bot[-1][j2], top[-1][j2]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def pro_height(x, y, rho):
    h = H * (1 - rho ** 2) ** 0.55
    # cardiac lobe and the axial ridges converging backward
    h += 0.03 * math.exp(-(x / 0.11) ** 4) * nh.smoothstep(-0.45, -0.1, y) * (1 - rho ** 4)
    for sx in (-1, 1):  # weak ophthalmic ridges running back to the eyes
        h += 0.012 * math.exp(-((x - sx * 0.30) / 0.035) ** 2) * nh.smoothstep(-0.35, -0.05, y) * (1 - rho ** 4)
    return h


def pro_color(co, n):
    if n.z < -0.3:
        return UNDER
    c = nh.lerp(SHELL_LIGHT, SHELL, nh.smoothstep(0.0, 0.45, abs(co.x)))
    c = nh.lerp(c, DARK, 0.45 * math.exp(-((abs(co.x) - 0.13) / 0.018) ** 2) * nh.smoothstep(-0.45, -0.1, co.y))
    r = math.hypot(co.x, co.y) / R
    return nh.lerp(c, SHELL_LIGHT, 0.5 * nh.smoothstep(0.88, 0.98, r) * (co.y < 0.1))


def pre_outline(n=40):
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        x = PRE_W * math.sin(a)
        y = (PRE_Y0 + PRE_Y1) / 2 - (PRE_Y1 - PRE_Y0) / 2 * math.cos(a)
        if math.cos(a) < 0:  # back half tapers into the postabdomen
            x *= 1 - 0.35 * (-math.cos(a)) ** 1.5
        pts.append((x, y))
    return pts


def pre_height(x, y, rho):
    h = 0.075 * (1 - rho ** 2) ** 0.6
    seg = (y - PRE_Y0) / (PRE_Y1 - PRE_Y0) * 6
    h -= 0.006 * math.exp(-((seg - round(seg)) / 0.12) ** 2) * (1 - rho)   # tergite grooves
    return h


def pre_color(co, n):
    if n.z < -0.3:
        return UNDER
    seg = (co.y - PRE_Y0) / (PRE_Y1 - PRE_Y0) * 6
    c = nh.lerp(SHELL, SHELL_LIGHT, 0.45 * math.exp(-(co.x / 0.07) ** 2))
    return nh.lerp(c, DARK, 0.45 * math.exp(-((seg - round(seg)) / 0.1) ** 2) * (abs(co.x) < PRE_W * 0.8))


def build():
    mb = nh.MeshBuilder()
    mb.add(plate(shield_outline(), (0.0, -0.02), pro_height, rings=16), pro_color)
    mb.add(plate(pre_outline(), (0.0, (PRE_Y0 + PRE_Y1) / 2), pre_height, rings=8, under=0.3), pre_color)
    # small marginal spines along the preabdomen
    for i in range(1, 6):
        t = i / 6
        y = PRE_Y0 + (PRE_Y1 - PRE_Y0) * t
        w = PRE_W * math.sqrt(max(0.0, 1 - (2 * t - 1) ** 2)) * (1 - 0.35 * max(0.0, 2 * t - 1) ** 1.5)
        for sx in (-1, 1):
            mb.add(nh.tube([(sx * (w - 0.02), y, 0.0), (sx * (w + 0.04), y + 0.05, -0.005)],
                           [0.012, 0.0], sides=4, scale_xy=(1.0, 0.5)), SHELL)
    # postabdomen: three narrow free rings
    for i in range(3):
        y0 = PRE_Y1 - 0.03 + (POST_Y1 - PRE_Y1 + 0.03) * i / 3
        y1 = PRE_Y1 - 0.03 + (POST_Y1 - PRE_Y1 + 0.03) * (i + 1) / 3
        w = 0.13 - 0.02 * i
        mb.add(nh.uv_ellipsoid((0, (y0 + y1) / 2, 0.02), (w, (y1 - y0) * 0.62, 0.05), 16, 8),
               lambda co, nn: UNDER if nn.z < -0.3 else nh.lerp(SHELL, SHELL_LIGHT, 0.4 * math.exp(-(co.x / 0.05) ** 2)))
    # telson: long, keeled, lance-shaped spine
    mb.add(nh.tube([(0, POST_Y1 - 0.03, 0.02), (0, POST_Y1 + 0.1, 0.02), (0, POST_Y1 + 0.45, 0.005), (0, TEL_Y1, -0.01)],
                   [0.045, 0.035, 0.02, 0.0], sides=8, scale_xy=(1.0, 0.7)), SHELL)
    cx, cy = shield_outline()[int(72 * 0.8)]
    for sx in (-1, 1):
        # long genal horns sweeping back from the shield corners beside the preabdomen
        mb.add(nh.tube([(sx * (cx - 0.05), cy - 0.16, 0.012), (sx * (cx - 0.005), cy - 0.02, 0.004),
                        (sx * (cx - 0.01), cy + 0.14, -0.002), (sx * (cx - 0.06), cy + 0.30, -0.008),
                        (sx * (cx - 0.13), cy + 0.42, -0.01)],
                       [0.07, 0.055, 0.035, 0.016, 0.0], sides=10, scale_xy=(1.0, 0.25)), SHELL)
        # lateral compound eyes (small, crescentic) on the ophthalmic ridges
        y = -0.02
        mb.add(nh.ellipsoid((sx * 0.31, y, pro_height(0.31, y, 0.5) + 0.01), (0.022, 0.04, 0.014), subdivisions=2), EYE)
        # median ocelli near the front
        mb.add(nh.ellipsoid((sx * 0.025, -0.40, pro_height(0.0, -0.40, 0.6) + 0.006), (0.01, 0.01, 0.006), subdivisions=1), EYE)
        # walking-leg tips peeking out under the shield
        for k in range(3):
            y = 0.02 + 0.07 * k
            x = 0.40 + 0.03 * k
            mb.add(nh.tube([(sx * x, y, -0.02), (sx * (x + 0.08), y + 0.09, -0.04)], [0.014, 0.0], sides=5), UNDER)
    obj = mb.to_object("LunataspisAurora", roughness=0.45)
    vs = obj.data.vertices
    zs, ys = [v.co.z for v in vs], [v.co.y for v in vs]
    off = Vector((0, -(min(ys) + max(ys)) / 2, -(min(zs) + max(zs)) / 2))
    for v in vs:
        v.co += off
    return obj


if __name__ == "__main__":
    nh.run(build, "LunataspisAurora", background=(0.05, 0.18, 0.22), views=((30, 40), (0, 85), (-90, 10)))
