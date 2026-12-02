"""
Folded rib-wings for gliding reptiles at rest (icarosaurus_siefkeri.py, xianglong_zhaoi.py --walk).

Like a living Draco on a branch, the elongated ribs that carry the gliding membrane swing
back and lie along the flank, and the membrane furls between them into a narrow pleated
band. A species script describes each rib (front -> rear) twice: where it lies when the
wing is spread (to look up the spread wing's colours and markings) and where it lies when
folded; folded_fan() skins the membrane between the folded ribs, coloured from the spread
wing, and mirrors it to the left side.
Faces -Y, right side x > 0 (as nh_model).
"""

import math

import bmesh
from mathutils import Vector


def _line(a, b, n):
    a, b = Vector(a), Vector(b)
    return [a.lerp(b, i / n) for i in range(n + 1)]


def folded_fan(spread, folded, color, sx=1, thickness=0.0025, pleat=0.003, taper=0.6):
    """Membrane between folded ribs. spread / folded: lists (front -> rear) of polylines
    for the right side, each the same number of points (root -> tip); spread polylines may
    also be given as (root, tip) pairs. color(co, n) is the spread wing's colour function
    (evaluated at the matching spread point, normal up). Between neighbouring ribs a crease
    is pushed outward by `pleat` (the furled pleats), fading toward the roots. The tips are
    trimmed toward the ribs by `taper` so the band's free edge is scalloped, not straight.
    Returns a double-sided bmesh with its own "Col" layer (add it with color=None)."""
    m = len(folded[0]) - 1
    spread = [s if len(s) == m + 1 else _line(s[0], s[-1], m) for s in spread]
    folded = [[Vector(p) for p in f] for f in folded]
    # rows across the band: rib, crease, rib, crease, ... rib
    rows_f, rows_s = [], []
    for i in range(len(folded)):
        rows_f.append(folded[i])
        rows_s.append([Vector(p) for p in spread[i]])
        if i + 1 < len(folded):
            a, b = folded[i], folded[i + 1]
            sa, sb = spread[i], spread[i + 1]
            crease, cs = [], []
            for k in range(m + 1):
                t = k / m
                mid = a[k].lerp(b[k], 0.5)
                # outward = away from the body midline, perpendicular to the band
                along = (a[min(k + 1, m)] - a[max(k - 1, 0)]).normalized()
                across = (b[k] - a[k])
                nrm = along.cross(across)
                if nrm.length < 1e-9:
                    nrm = Vector((1, 0, 0))
                nrm.normalize()
                if nrm.x < 0:
                    nrm = -nrm
                # the free edge between two rib tips is drawn in toward the ribs
                trim = taper * max(0.0, (t - 0.85) / 0.15)
                if trim > 0 and k > 0:
                    mid = mid.lerp(a[k - 1].lerp(b[k - 1], 0.5), trim)
                crease.append(mid + nrm * pleat * math.sin(math.pi * min(1.0, t * 1.6)) ** 0.7)
                cs.append(Vector(sa[k]).lerp(Vector(sb[k]), 0.5))
            rows_f.append(crease)
            rows_s.append(cs)

    bm = bmesh.new()
    col = bm.loops.layers.color.new("Col")
    nr, nc = len(rows_f), m + 1

    def mirror(p):
        return Vector((sx * p.x, p.y, p.z))

    # per-point normal (for the two skins)
    norms = []
    for r in range(nr):
        row = []
        for k in range(nc):
            along = rows_f[r][min(k + 1, m)] - rows_f[r][max(k - 1, 0)]
            across = rows_f[min(r + 1, nr - 1)][k] - rows_f[max(r - 1, 0)][k]
            nv = along.cross(across)
            if nv.length < 1e-9:
                nv = Vector((1, 0, 0))
            nv.normalize()
            if nv.x < 0:
                nv = -nv
            row.append(nv)
        norms.append(row)

    up = Vector((0, 0, 1))
    for side in (1, -1):
        verts, src = [], {}
        for r in range(nr):
            row = []
            for k in range(nc):
                v = bm.verts.new(mirror(rows_f[r][k] + norms[r][k] * (side * thickness * 0.5)))
                src[v] = rows_s[r][k]
                row.append(v)
            verts.append(row)
        for r in range(nr - 1):
            for k in range(m):
                f = bm.faces.new([verts[r][k], verts[r][k + 1], verts[r + 1][k + 1], verts[r + 1][k]])
                f.normal_update()
                want = mirror(norms[r][k]) * side
                if f.normal.dot(want) < 0:
                    f.normal_flip()
                for loop in f.loops:
                    c = color(src[loop.vert], up)
                    loop[col] = (c[0], c[1], c[2], 1.0)
    return bm
