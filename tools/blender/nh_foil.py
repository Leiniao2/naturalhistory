"""
Aerofoil fins and egg-section bodies for swimmers (model-iterate "not boxy" rule).

foil(): a fin lofted from spanwise stations, each an aerofoil section (round, thick leading
edge tapering to a thin trailing edge), so the outline can be swept, tapered and round-tipped
(paddle, leaf, crescent) instead of a flat panel.

  foil(origin, chord_dir, span_dir, stations, th, rows=12, nc=9, th_min=0.0)
    origin:    root point of the leading edge reference (model units)
    chord_dir: direction from leading to trailing edge (usually +Y, tailwards)
    span_dir:  direction from root to tip
    stations:  [(v, le, te), ...] v along span, le/te the leading/trailing edge along chord;
               resampled smoothly to `rows` rows; make the last chord small for a round tip
    th:        maximum thickness at the longest chord (it thins with the chord towards the tips)

egg_body(): a drop-in for nh_car_fish.body with true elliptical / egg cross-sections
(cf.body uses a slightly squared superellipse). Use: cf.body = nh_foil.egg_body(egg=-0.1).
"""

import math

import bmesh
from mathutils import Vector


def _naca(x):
    x = min(max(x, 0.0), 1.0)
    k = 0.2969 * math.sqrt(x) - 0.126 * x - 0.3516 * x * x + 0.2843 * x ** 3 - 0.1036 * x ** 4
    return max(k / 0.1002, 0.0)


def _interp(key, v, idx):
    if v <= key[0][0]:
        return key[0][idx]
    for a, b in zip(key, key[1:]):
        if v <= b[0]:
            t = (v - a[0]) / max(b[0] - a[0], 1e-9)
            t = t * t * (3 - 2 * t)
            return a[idx] + (b[idx] - a[idx]) * t
    return key[-1][idx]


def foil(origin, chord_dir, span_dir, stations, th, rows=12, nc=9, th_min=0.0):
    o = Vector(origin)
    S = Vector(span_dir).normalized()
    C = Vector(chord_dir)
    C = (C - S * C.dot(S)).normalized()
    N = C.cross(S).normalized()
    v0, v1 = stations[0][0], stations[-1][0]
    c_root = max(max(st[2] - st[1] for st in stations), 1e-6)  # thickness follows the longest chord
    xs = [0.5 - 0.5 * math.cos(math.pi * i / nc) for i in range(nc + 1)]  # cosine spacing
    bm = bmesh.new()
    rings = []
    for r in range(rows + 1):
        v = v0 + (v1 - v0) * r / rows
        le, te = _interp(stations, v, 1), _interp(stations, v, 2)
        ch = max(te - le, 1e-5)
        half = max(0.5 * th * (ch / c_root) ** 0.7, th_min * 0.5)
        base = o + S * v
        top = [base + C * (le + ch * x) + N * half * _naca(x) for x in xs]
        bot = [base + C * (le + ch * x) - N * half * _naca(x) for x in xs[1:-1]]
        loop = top + list(reversed(bot))  # LE (x=0) ... TE (x=1) on top, back along the bottom
        rings.append([bm.verts.new(p) for p in loop])
    m = len(rings[0])
    for a, b in zip(rings, rings[1:]):
        for k in range(m):
            j = (k + 1) % m
            bm.faces.new([a[k], a[j], b[j], b[k]])
    for ring, rev in ((rings[0], True), (rings[-1], False)):
        c = bm.verts.new(sum((vv.co for vv in ring), Vector()) / len(ring))
        for k in range(m):
            j = (k + 1) % m
            bm.faces.new([ring[j], ring[k], c] if rev else [ring[k], ring[j], c])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def egg_body(egg=0.0, flat=1.0):
    """Factory for an nh_car_fish-compatible body(sp, stations, ring) with elliptical sections.
    egg > 0 widens the back, egg < 0 the belly; flat < 1 flattens the belly side slightly."""
    import nh_car_fish as cf

    def body(sp, stations=80, ring=28):
        bm = bmesh.new()
        rings = []
        for i in range(stations + 1):
            t = i / stations
            y = sp.y0 + (sp.y1 - sp.y0) * t
            h, w, zc = cf.interp(sp.height, y), cf.interp(sp.width, y), cf.zmid(sp, y)
            if i == 0 or i == stations or h < 1e-4:
                rings.append([bm.verts.new((0, y, zc))])
                continue
            r = []
            for k in range(ring):
                a = k / ring * math.tau
                c, s = math.cos(a), math.sin(a)
                x = w * c * (1.0 + egg * s)
                z = h * s * (flat if s < 0 else 1.0)
                r.append(bm.verts.new((x, y, zc + z)))
            rings.append(r)
        for a, b in zip(rings, rings[1:]):
            if len(a) == 1 and len(b) == 1:
                continue
            if len(a) == 1:
                for k in range(ring):
                    bm.faces.new([a[0], b[(k + 1) % ring], b[k]])
            elif len(b) == 1:
                for k in range(ring):
                    bm.faces.new([a[k], a[(k + 1) % ring], b[0]])
            else:
                for k in range(ring):
                    j = (k + 1) % ring
                    bm.faces.new([a[k], a[j], b[j], b[k]])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        return bm
    return body
