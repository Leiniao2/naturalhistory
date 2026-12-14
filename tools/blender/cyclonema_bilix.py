"""
Procedural Cyclonema bilix (Late Ordovician sea snail, very common in the Cincinnatian
of Ohio, Indiana and Kentucky; shell about 2 cm high) for the map (Fixed style).

A small turbiniform (top-shaped) gastropod: a few rounded whorls expanding quickly into
a large body whorl and a round aperture, the whole shell covered in fine raised spiral
cords crossed by growth lines. Three snails creep with foot and
tentacles out. Buff shell with darker cords (colour conjectural). Built with
nh_ord_shells.py.

Usage:
  blender --background --python tools/blender/cyclonema_bilix.py -- [--render out.png]

Output: Assets/Resources/Models/Species/CyclonemaBilix.fbx (pivot on the sea floor, z = 0)
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Matrix, Vector  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_ord_echino as ec  # noqa: E402
import nh_ord_shells as sh  # noqa: E402

SHELL = (0.80, 0.70, 0.52)
CORD = (0.56, 0.44, 0.30)
FOOT = (0.66, 0.56, 0.46)


def turbo_shell(mb, matrix, turns=3.4, w=2.15, spire=2.6, sz=1.15, sides=20, spt=28, ribs=10):
    """Turbiniform shell (copied from nh_ord_shells.snail_shell and changed): whorls coil around
    +Z, the tube's inner side reaches the axis (no gaps between whorls), oval section taller than
    wide (sz) so the ventricose whorls overlap the one above; spiral ribs are real ridges."""
    import bmesh
    n = int(turns * spt)
    r_end = 0.3
    vr, cols = [], []
    bm = bmesh.new()
    cl = bm.loops.layers.color.new("Col")
    for i in range(n + 1):
        th = i / spt * math.tau
        R = r_end * w ** ((i - n) / spt)
        c = Vector((R * math.cos(th), R * math.sin(th), -spire * R))
        out = Vector((math.cos(th), math.sin(th), 0))
        ring, rc = [], []
        for j in range(sides):
            a = j / sides * math.tau
            rib = 1.0 + 0.08 * max(0.0, math.cos(a * ribs)) ** 3
            p = c + (out * math.cos(a) * R * 0.98 + Vector((0, 0, 1)) * math.sin(a) * R * sz) * rib
            ring.append(bm.verts.new(p))
            g = 0.5 + 0.5 * math.sin(th * 18)
            col = nh.lerp(SHELL, CORD, 0.45 * max(0.0, math.cos(a * ribs)) ** 3 + 0.12 * g)
            rc.append(col)
        vr.append(ring)
        cols.append(rc)
    for i in range(n):
        for j in range(sides):
            jj = (j + 1) % sides
            f = bm.faces.new([vr[i][j], vr[i][jj], vr[i + 1][jj], vr[i + 1][j]])
            for lp, (ii, kk) in zip(f.loops, [(i, j), (i, jj), (i + 1, jj), (i + 1, j)]):
                c3 = cols[ii][kk]
                lp[cl] = (c3[0], c3[1], c3[2], 1.0)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ap = sum((v.co for v in vr[-1]), Vector()) / sides
    nh.transform(bm, matrix)
    mb.add(bm, None)
    # soft body under the aperture: foot and two head tentacles
    fz = ap.z - r_end * sz * 0.9
    # dark soft body filling the aperture, so the shell doesn't read as a hollow sheet
    th_end = n / spt * math.tau
    tan = Vector((-math.sin(th_end), math.cos(th_end), 0))
    parts = [(nh.ellipsoid(tuple(ap - tan * 0.06), (r_end * 0.9, r_end * 0.3, r_end * sz * 0.9), subdivisions=3,
                           rotation=Matrix.Rotation(th_end, 4, "Z")), (0.36, 0.28, 0.22))]
    parts += [(nh.ellipsoid((ap.x * 0.5, ap.y - 0.05, fz), (0.30, 0.42, 0.08), subdivisions=3), FOOT)]
    for sx in (-1, 1):
        b = Vector((ap.x * 0.5 + sx * 0.10, ap.y - 0.40, fz + 0.06))
        parts.append((nh.tube([b, b + Vector((sx * 0.05, -0.14, 0.07))], [0.025, 0.0], sides=6), FOOT))
    for bm2, c in parts:
        nh.transform(bm2, matrix)
        mb.add(bm2, c)


SNAILS = ((0.0, -0.05, 200, 1.0), (-0.55, 0.40, 120, 0.8), (0.55, 0.35, 300, 0.7))


def build():
    mb = nh.MeshBuilder()
    for x, y, yaw, k in SNAILS:
        m = Matrix.Translation(Vector((x, y, 0.95 * k))) @ Matrix.Rotation(math.radians(yaw), 4, "Z") \
            @ Matrix.Scale(k, 4)
        turbo_shell(mb, m)
    obj = mb.to_object("CyclonemaBilix", roughness=0.55)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, "CyclonemaBilix", **ec.VIEWS)
