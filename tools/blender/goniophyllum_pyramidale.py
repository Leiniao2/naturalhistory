"""
Procedural Goniophyllum pyramidale (mid-Silurian solitary rugose coral of Gotland and the
Wenlock Limestone of England, a few centimetres tall) for map colonies (Fixed style).

A four-sided "box coral": a solitary corallite shaped like an upside-down square pyramid,
tip down on the sea floor, with growth wrinkles across its flat faces and a deep square calice
that could be shut with four triangular lid plates (an operculum of one large and three
smaller plates) - an armoured door for the polyp. The group shows one coral with its lids
lifted and the polyp's ring of tentacles out, and two with their lids shut. Grey-buff
skeleton, darker lids, pink-orange polyp. Only the corals are modelled (no sediment), each
standing on its tip. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/goniophyllum_pyramidale.py -- [--render out.png]

Output: Assets/Resources/Models/Species/GoniophyllumPyramidale.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

import nh_model as nh  # noqa: E402
import nh_ord_echino as ec  # noqa: E402

NAME = "GoniophyllumPyramidale"
WALL = (0.86, 0.80, 0.66)
WALL_DARK = (0.60, 0.53, 0.42)
EDGE = (0.84, 0.80, 0.70)
LID = (0.70, 0.62, 0.50)
LID_EDGE = (0.56, 0.48, 0.38)
POLYP = (0.92, 0.56, 0.42)
POLYP_TIP = (0.98, 0.84, 0.62)
CALICE = (0.20, 0.16, 0.12)

H = 0.62     # corallite height (squat: about as tall as wide, Haeckel 1904 / museum specimens)
R = 0.32     # half-width of the square top
SQ = 5.0     # superellipse exponent of the cross-section (rounded square)
NRING, NSIDE = 26, 32


def wall_col(co, n):
    k = 0.5 + 0.5 * math.sin(co.z * 70.0 + 0.4 * math.sin(co.x * 9.0))
    return nh.lerp(WALL, WALL_DARK, 0.45 * nh.smoothstep(0.6, 0.95, k))


def sq(a, r):
    c, s_ = math.cos(a), math.sin(a)
    e = 2.0 / SQ
    return Vector((r * math.copysign(abs(c) ** e, c), r * math.copysign(abs(s_) ** e, s_), 0.0))


def axis(t):
    """Horn axis: the apex curves off to one side (+x), the upper part rises straight."""
    bend = (1.0 - nh.smoothstep(0.0, 0.55, t)) ** 2
    return Vector((0.16 * bend, 0.0, H * t))


def corallite(mb, m, open_lids):
    bm = bmesh.new()
    cl = bm.loops.layers.color.new("Col")
    rows = []
    for i in range(NRING + 1):
        t = i / NRING
        r = R * (0.04 + 0.96 * t ** 0.62) * (1.0 + 0.025 * math.sin(t * 46.0))   # growth wrinkles
        c = axis(t)
        rows.append([bm.verts.new(c + sq(j / NSIDE * math.tau, r)) for j in range(NSIDE)])
    for i in range(NRING):
        for j in range(NSIDE):
            jj = (j + 1) % NSIDE
            bm.faces.new([rows[i][j], rows[i][jj], rows[i + 1][jj], rows[i + 1][j]])
    tip = bm.verts.new(axis(0.0) - Vector((0, 0, 0.02)))
    for j in range(NSIDE):
        bm.faces.new([rows[0][(j + 1) % NSIDE], rows[0][j], tip])
    # inner wall down to the calice floor, so the rim has thickness
    inner = [bm.verts.new(axis(1.0) + sq(j / NSIDE * math.tau, R * 0.90) - Vector((0, 0, 0.01))) for j in range(NSIDE)]
    floor = [bm.verts.new(axis(1.0) + sq(j / NSIDE * math.tau, R * 0.80) - Vector((0, 0, 0.12))) for j in range(NSIDE)]
    dark = set()
    for j in range(NSIDE):
        jj = (j + 1) % NSIDE
        bm.faces.new([rows[-1][j], rows[-1][jj], inner[jj], inner[j]])
        dark.add(bm.faces.new([inner[j], inner[jj], floor[jj], floor[j]]))
    dark.add(bm.faces.new(list(reversed(floor))))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        for lp in f.loops:
            co = lp.vert.co
            if f in dark:
                c3 = nh.lerp(CALICE, WALL_DARK, 0.25 * nh.smoothstep(H - 0.12, H, co.z))
            else:
                c3 = wall_col(co, None)
            lp[cl] = (c3[0], c3[1], c3[2], 1.0)
    nh.transform(bm, m)
    mb.add(bm, None)
    # four triangular lid plates forming a low pyramid over the square calice
    top = axis(1.0)
    corners = [top + sq(math.radians(45 + 90 * i), R * 1.0) for i in range(4)]
    apex0 = top + Vector((0, 0, 0.13))
    for i in range(4):
        a, b = corners[i], corners[(i + 1) % 4]
        mid = (a + b) / 2
        apex = apex0.copy()
        if open_lids:
            hinge = (b - a).normalized()
            rot = Matrix.Rotation(math.radians(95 if i == 0 else 75), 4, hinge)
            apex = mid + (rot @ (apex - mid).to_4d()).to_3d()
        lb = bmesh.new()
        lc = lb.loops.layers.color.new("Col")
        nu = 6
        nrm = (b - a).cross(apex - a).normalized()
        if nrm.dot((a + b + apex) / 3 - top) < 0:
            nrm = -nrm
        for side, off in ((1, 0.006), (-1, -0.010)):
            grid = []
            for u in range(nu + 1):
                row = []
                for v in range(nu + 1 - u):
                    w = u / nu
                    q = v / max(nu - u, 1)
                    p = a * (1 - w) * (1 - q) + b * (1 - w) * q + apex * w
                    bulge = 0.018 * (1 - w) * w * 4 * (1 - abs(2 * q - 1) ** 2)
                    row.append(lb.verts.new(p + nrm * (bulge + off)))
                grid.append(row)
            for u in range(nu):
                for v in range(nu - u):
                    tri = [grid[u][v], grid[u][v + 1], grid[u + 1][v]]
                    lb.faces.new(tri if side > 0 else tri[::-1])
                    if v < nu - u - 1:
                        tri = [grid[u][v + 1], grid[u + 1][v + 1], grid[u + 1][v]]
                        lb.faces.new(tri if side > 0 else tri[::-1])
        for f in lb.faces:
            for lp in f.loops:
                co = lp.vert.co
                d = (co - apex).length / max((mid - apex).length, 1e-6)
                g = 0.5 + 0.5 * math.sin(d * 30.0)
                c3 = nh.lerp(LID, LID_EDGE, 0.25 * g)
                lp[lc] = (c3[0], c3[1], c3[2], 1.0)
        nh.transform(lb, m)
        mb.add(lb, None)
    # rootlets (talons) round the curved apex that anchored it to the sea floor
    for k in range(7):
        t = 0.06 + 0.05 * k
        c = axis(t)
        ang = math.radians(-60 + 20 * k)
        d = Vector((math.cos(ang), math.sin(ang) * 0.6, -0.6)).normalized()
        p0 = c + Vector((R * 0.2 * t ** 0.62 * 3, 0, 0)) * 0.3
        rt = nh.tube([p0, p0 + d * 0.06, p0 + d * 0.10 + Vector((0, 0, -0.02))], [0.012, 0.009, 0.004], sides=5)
        nh.transform(rt, m)
        mb.add(rt, WALL_DARK)
    if open_lids:
        col = nh.tube([(0, 0, H - 0.12), (0, 0, H + 0.05)], [0.20, 0.18], sides=14)
        nh.transform(col, m @ Matrix.Translation(Vector((top.x, 0, 0))))
        mb.add(col, POLYP)
        for k in range(16):
            ang = k / 16 * math.tau
            d = Vector((math.cos(ang), math.sin(ang), 0))
            p0 = top + Vector((0, 0, 0.05)) + d * 0.14
            t = nh.tube([p0, p0 + d * 0.07 + Vector((0, 0, 0.10)), p0 + d * 0.15 + Vector((0, 0, 0.13))],
                        [0.020, 0.013, 0.0], sides=6)
            nh.transform(t, m)
            mb.add(t, lambda co, n: nh.lerp(POLYP, POLYP_TIP, 0.6))


CORALS = ((0.0, -0.10, 0.0, 8, 0, True, 1.0), (-0.48, 0.34, 0.0, -12, 145, False, 0.85),
          (0.50, 0.36, 0.0, 10, 70, False, 0.75))


def build():
    mb = nh.MeshBuilder()
    for x, y, z, tilt, yaw, open_lids, k in CORALS:
        m = Matrix.Translation(Vector((x, y, z))) @ Matrix.Rotation(math.radians(yaw), 4, "Z") \
            @ Matrix.Rotation(math.radians(tilt), 4, "X") @ Matrix.Scale(k, 4)
        corallite(mb, m, open_lids)
    obj = mb.to_object(NAME, roughness=0.6)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, NAME, **ec.VIEWS)
