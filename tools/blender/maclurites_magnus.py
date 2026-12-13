"""
Procedural Maclurites magnus Lesueur, 1818 (Middle Ordovician sea snail of North America, common
in the limestones of New York and the Lake Champlain region) for the map (Fixed style).

A big, heavy, low-spired snail several centimetres to over 8 cm across: its thick shell is coiled
almost flat, with a flat upper face and a broad, rounded body whorl, finely marked by growth
lines. Its trademark is the operculum, a very thick, horn-shaped calcareous lid on the back of the
foot that sealed the large aperture like a trapdoor; when closed it may have also anchored the
snail to the sea floor. Two snails, one creeping with its foot and lid out,
one shut tight. Grey-buff shell, dark brown lid (colours conjectural). Built with nh_ord_shells.

Usage:
  blender --background --python tools/blender/maclurites_magnus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/MacluritesMagnus.fbx (pivot on the sea floor, z = 0)
"""

import math
import sys

import bmesh
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Matrix, Vector  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_ord_echino as ec  # noqa: E402
import nh_ord_shells as sh  # noqa: E402

TURNS = 3.8
W = 2.2            # whorl expansion per turn
SECTION = 0.41     # whorl half-width / coil radius (adjacent whorls just touch)
HK = 0.80          # whorl height / coil radius
SIDES = 22
STEPS = 30
SHELL = (0.66, 0.62, 0.53)
SUTURE = (0.40, 0.37, 0.31)
LID = (0.50, 0.44, 0.36)
LID_RIM = (0.36, 0.31, 0.25)
FOOT = (0.64, 0.54, 0.44)
# (x, y, yaw, scale, lid open)
SNAILS = ((-0.18, -0.12, 30, 1.0, True), (0.60, 0.48, 220, 0.78, False))
R_END = 0.3


def section(t, R):
    """D-shaped whorl section: flat base on z = 0, the crest nearer the inner side, a
    rounded outer flank sloping down to the base, a steep inner wall into the umbilicus."""
    # inner whorls stay relatively taller so the upper side is a shallow dish, not a hole
    a, h = R * SECTION, R_END * HK * (R / R_END) ** 0.35
    c, s = math.cos(t), math.sin(t)
    if s >= 0.0:
        x = a * c * (1.0 + 0.35 * max(-c, 0.0))   # inner flank laps onto the older whorl
        z = h * s * (1.0 - 0.25 * c) * (1.0 - 0.25 * max(-c, 0.0) ** 2)
    else:  # nearly flat base with rounded corners
        x = a * math.copysign(abs(c) ** 0.45, c)
        z = 0.05 * h * s
    return x, z


def ring_at(th, k):
    R = R_END * k
    out = Vector((math.cos(th), math.sin(th), 0.0))
    c = out * R
    pts = []
    for j in range(SIDES):
        x, z = section(j / SIDES * math.tau, R)
        pts.append(c + out * x + Vector((0, 0, z)))
    return pts


def shell(mb, m):
    n = int(TURNS * STEPS)
    rings, cols = [], []
    for i in range(n + 1):
        th = i / STEPS * math.tau
        k = W ** ((i - n) / STEPS)
        rings.append(ring_at(th, k))
        g = 0.5 + 0.5 * math.sin(th * 22)        # fine growth lines
        rc = []
        for j in range(SIDES):
            t = j / SIDES * math.tau
            # darker suture where the whorl meets the next (inner shoulder, base corners)
            sut = nh.smoothstep(0.55, 0.95, -math.cos(t)) * (1.0 if math.sin(t) > -0.2 else 0.5)
            col = nh.lerp(SHELL, SUTURE, 0.55 * sut)
            if math.sin(t) < -0.3:
                col = tuple(x * 0.9 for x in col)
            rc.append(tuple(x * (0.94 + 0.06 * g) for x in col))
        cols.append(rc)
    bm = bmesh.new()
    cl = bm.loops.layers.color.new("Col")
    vr = [[bm.verts.new(p) for p in ring] for ring in rings]
    for i in range(n):
        for j in range(SIDES):
            jj = (j + 1) % SIDES
            f = bm.faces.new([vr[i][j], vr[i][jj], vr[i + 1][jj], vr[i + 1][j]])
            for l, (ii, kk) in zip(f.loops, [(i, j), (i, jj), (i + 1, jj), (i + 1, j)]):
                c3 = cols[ii][kk]
                l[cl] = (c3[0], c3[1], c3[2], 1.0)
    # close the apex
    bm.faces.new(list(reversed(vr[0])))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    nh.transform(bm, m)
    mb.add(bm, None)
    return rings[-1]


def plug(mb, m, ring, depth, color, rim, bulge=0.0):
    """Thick lid filling the D-shaped aperture, a shallow cone with a coiled face."""
    th = TURNS * math.tau
    tan = Vector((-math.sin(th), math.cos(th), 0.0))
    ctr = sum(ring, Vector()) / len(ring)
    bm = bmesh.new()
    cl = bm.loops.layers.color.new("Col")
    back = [bm.verts.new(p - tan * depth) for p in ring]
    front = [bm.verts.new(p + tan * 0.004) for p in ring]
    tip = bm.verts.new(ctr + tan * (0.004 + bulge))
    faces = []
    for j in range(len(ring)):
        jj = (j + 1) % len(ring)
        faces.append((bm.faces.new([back[j], back[jj], front[jj], front[j]]), rim))
        faces.append((bm.faces.new([front[j], front[jj], tip]), color))
    faces.append((bm.faces.new(list(reversed(back))), rim))
    for f, c in faces:
        for l in f.loops:
            cc = c
            if c is color:  # coiled growth lines on the outer face
                d = (l.vert.co - ctr).length / (R_END * SECTION)
                ang = math.atan2((l.vert.co - ctr).z, (l.vert.co - ctr).dot(Vector((math.cos(th), math.sin(th), 0))))
                cc = nh.lerp(color, rim, 0.35 * (0.5 + 0.5 * math.sin(d * 14 + ang)))
            l[cl] = (cc[0], cc[1], cc[2], 1.0)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    nh.transform(bm, m)
    mb.add(bm, None)


def soft_body(mb, m, ring):
    """Foot creeping out of the aperture, the operculum carried on its back."""
    th = TURNS * math.tau
    tan = Vector((-math.sin(th), math.cos(th), 0.0))
    out = Vector((math.cos(th), math.sin(th), 0.0))
    ctr = sum(ring, Vector()) / len(ring)
    a = R_END * SECTION
    base = Vector((ctr.x, ctr.y, 0.0))
    parts = []
    foot = nh.ellipsoid((0, 0, 0), (a * 0.95, a * 1.9, a * 0.32), subdivisions=2)
    rot = Matrix.Rotation(math.atan2(tan.y, tan.x) - math.pi / 2, 4, "Z")
    nh.transform(foot, Matrix.Translation(base + tan * a * 0.9 + Vector((0, 0, a * 0.25))) @ rot)
    parts.append((foot, FOOT))
    for sx in (-1, 1):
        b = base + tan * a * 2.4 + out * sx * a * 0.35 + Vector((0, 0, a * 0.35))
        parts.append((nh.tube([b, b + tan * 0.055 + out * sx * 0.02 + Vector((0, 0, 0.025))],
                              [0.018, 0.0], sides=5), FOOT))
    # inner shadow of the open aperture
    parts.append((nh.ellipsoid(ctr - tan * 0.01 + Vector((0, 0, a * 0.2)), (a * 0.7, 0.01, a * 0.6),
                               subdivisions=2), (0.20, 0.16, 0.12)))
    for bm2, c in parts:
        nh.transform(bm2, m)
        mb.add(bm2, c)
    # thick operculum lying on the back of the foot, outer (coiled) face up
    lid = nh.tube([Vector((0, 0, 0)), Vector((0, 0, a * 0.35)), Vector((0, 0, a * 0.55))],
                  [a * 0.85, a * 0.8, a * 0.25], sides=18)
    nh.transform(lid, m @ Matrix.Translation(base + tan * a * 0.3 + Vector((0, 0, a * 0.42)))
                 @ Matrix.Rotation(math.radians(-25), 4, (Vector((0, 0, 1)).cross(tan)).normalized()))
    mb.add(lid, lambda co, n: nh.lerp(LID_RIM, LID, nh.smoothstep(0.2, 0.9, n.z)))


def build():
    mb = nh.MeshBuilder()
    for x, y, yaw, k, open_ in SNAILS:
        m = Matrix.Translation(Vector((x, y, 0.0))) @ Matrix.Rotation(math.radians(yaw), 4, "Z") \
            @ Matrix.Scale(k, 4)
        ring = shell(mb, m)
        if open_:
            soft_body(mb, m, ring)
        else:
            plug(mb, m, ring, R_END * 0.08, LID, LID_RIM, bulge=R_END * 0.10)
    obj = mb.to_object("MacluritesMagnus", roughness=0.55)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, "MacluritesMagnus", **ec.VIEWS)
