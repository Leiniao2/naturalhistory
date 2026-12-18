"""
Shared helpers for the "birds" set of the colourful batch (resplendent quetzal, golden pheasant,
rainbow lorikeet, Raggiana bird-of-paradise, European bee-eater, mandrill, Caihong).

On top of nh_birds_raptors_kit.flier (fused body + lofted wings + crisp details):

  * ribbon(): a long, thin, flat feather (tail streamers, flank plumes, tail wires) along a
    curve, its width per point, lying in a plane given by `up` (its flat face normal).
  * plume_fan(): a spray of ribbons from one root (the bird-of-paradise's flank plumes).
  * bands(): a colour fn helper - picks a colour by thresholds along a value.
  * wing_bands(): the upper / under wing colour fn from a list of (t0, t1, c0, c1, colour) boxes
    in span fraction t and chord fraction c, painted in order (later boxes on top).
  * shimmer(): an iridescent colour that shifts hue with the surface normal (quetzal green,
    Caihong's rainbow neck).

Faces -Y, pivot at the body centre for the fliers (as nh_birds_raptors_kit).
"""

import math

import bmesh
from mathutils import Vector, noise

import nh_model as nh


def ribbon(points, widths, up=(0, 0, 1), thick=0.004, sides=6):
    """A thin flat feather through `points` (a curve), half-width per point (0 = pointed end),
    flat across `up` (its broad face looks along up). Returns a bmesh."""
    bm = bmesh.new()
    pts = [Vector(p) for p in points]
    up = Vector(up).normalized()
    rings = []
    for i, (p, w) in enumerate(zip(pts, widths)):
        if i == 0:
            fwd = pts[1] - pts[0]
        elif i == len(pts) - 1:
            fwd = pts[-1] - pts[-2]
        else:
            fwd = pts[i + 1] - pts[i - 1]
        fwd.normalize()
        u = (up - fwd * up.dot(fwd)).normalized()
        side = fwd.cross(u).normalized()
        if w <= 1e-6:
            rings.append([bm.verts.new(p)])
            continue
        ring = []
        for k in range(sides):
            a = k / sides * math.tau
            ring.append(bm.verts.new(p + side * math.cos(a) * w + u * math.sin(a) * thick * 0.5))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        if len(a) == 1 and len(b) == 1:
            continue
        if len(a) == 1:
            for k in range(sides):
                bm.faces.new([a[0], b[k], b[(k + 1) % sides]])
        elif len(b) == 1:
            for k in range(sides):
                bm.faces.new([a[k], a[(k + 1) % sides], b[0]])
        else:
            for k in range(sides):
                j = (k + 1) % sides
                bm.faces.new([a[k], a[j], b[j], b[k]])
    if len(rings[0]) > 1:
        bm.faces.new(list(reversed(rings[0])))
    if len(rings[-1]) > 1:
        bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def curve(root, direction, length, bend=(0, 0, 0), wave=0.0, wave_n=1.5, n=14):
    """Points along a gently bending curve from root: direction bends by `bend` (a vector added
    over the whole length), with an optional sideways wave of amplitude `wave`."""
    root, d = Vector(root), Vector(direction).normalized()
    bend = Vector(bend)
    side = d.cross(Vector((0, 0, 1)))
    if side.length < 1e-4:
        side = Vector((1, 0, 0))
    side.normalize()
    pts, p = [], root.copy()
    seg = length / n
    for i in range(n + 1):
        t = i / n
        pts.append(p + side * wave * math.sin(t * math.pi * wave_n) * t)
        d = (d + bend / n).normalized()
        p = p + d * seg
    return pts


def along(points):
    """fn(co) -> 0..1, how far along the polyline the nearest point is (for colouring ribbons)."""
    pts = [Vector(p) for p in points]
    cum = [0.0]
    for a, b in zip(pts, pts[1:]):
        cum.append(cum[-1] + (b - a).length)
    total = max(cum[-1], 1e-6)

    def fn(co):
        co = Vector(co)
        best, bt = 1e9, 0.0
        for i, (a, b) in enumerate(zip(pts, pts[1:])):
            ab = b - a
            t = max(0.0, min(1.0, (co - a).dot(ab) / max(ab.length_squared, 1e-12)))
            d = (a + ab * t - co).length
            if d < best:
                best, bt = d, (cum[i] + t * ab.length) / total
        return bt
    return fn


def shimmer(base, alt, co, n, view=(0.0, -0.5, 0.85), amount=1.0, grain=0.25, freq=60.0):
    """Iridescence: base where the surface faces `view` (the map's camera, above and in front),
    turning to alt where it faces away, plus a fine feather grain."""
    v = Vector(view).normalized()
    f = max(0.0, min(1.0, 0.5 + 0.5 * Vector(n).dot(v)))
    c = nh.lerp(alt, base, f ** 1.3 * amount + (1 - amount))
    g = noise.noise(Vector(co) * freq)
    return tuple(max(0.0, min(1.0, x * (1 + grain * g))) for x in c)


def wing_boxes(boxes, default):
    """A wing colour fn(t, c) from boxes (t0, t1, c0, c1, colour[, soft]) painted in order:
    t = span fraction (0 root .. 1 tip), c = chord fraction (0 leading .. 1 trailing edge)."""
    def fn(t, c):
        col = default
        for b in boxes:
            t0, t1, c0, c1, bc = b[:5]
            soft = b[5] if len(b) > 5 else 0.04
            k = (nh.smoothstep(t0 - soft, t0 + soft, t) * (1 - nh.smoothstep(t1 - soft, t1 + soft, t))
                 * nh.smoothstep(c0 - soft, c0 + soft, c) * (1 - nh.smoothstep(c1 - soft, c1 + soft, c)))
            if k > 0:
                col = nh.lerp(col, bc, k)
        return col
    return fn


def feather_edge(t, c, n=9.0, depth=0.12):
    """0..1 near the trailing edge in a scalloped pattern (feather tips), for darker tips."""
    s = abs(math.sin(t * math.pi * n))
    return nh.smoothstep(1.0 - depth * (0.4 + 0.6 * s), 1.0, c)


# ---------------------------------------------------------------- perched birds (resting models)
#
# The map shows a flier that has a flightModel sitting on its perch (SpeciesColonies: "perched"),
# and swaps to the flight model only to travel or strike: so the resting model is what the player
# mostly sees. These parts build an upright perched bird standing on its feet at z = 0 (call
# nh.ground_to_zero after); the species script places them.

def folded_wing(side, shoulder, tip, width, thick=0.35, bulge=0.0):
    """A folded wing lying along the flank: a tapering flattened tube from the shoulder to the
    wing tip (side = +1 right / -1 left). width: half-width at its broadest; thick: flattening
    across the flank; bulge: how far its middle stands out from the body."""
    shoulder, tip = Vector(shoulder), Vector(tip)
    pts, rr = [], []
    for k in range(9):
        t = k / 8
        p = shoulder.lerp(tip, t) + Vector((side * bulge * math.sin(math.pi * t), 0, 0))
        pts.append(tuple(p))
        rr.append(width * (0.6 + 0.4 * math.sin(math.pi * t)) * (1 - t ** 2.2) + 0.002)
    rr[-1] = 0.0
    return nh.tube(pts, rr, sides=12, scale_xy=(thick, 1.0)), pts


def hanging_tail(root, direction, length, w_root, w_tip, thick=0.012, n=10, curve=0.0):
    """A closed tail hanging from the rump: a flattened tube from root along direction, half-width
    w_root -> w_tip, square-ended; curve bends it toward vertical. Flat face looks backward/up."""
    root, d = Vector(root), Vector(direction).normalized()
    pts, rr = [], []
    for i in range(n + 1):
        t = i / n
        dd = (d + Vector((0, 0, -curve * t))).normalized()
        pts.append(tuple(root + dd * length * t))
        rr.append(w_root + (w_tip - w_root) * t)
    f0 = Vector(pts[1]) - Vector(pts[0])
    k = thick / max(w_root, w_tip)
    flat = (1.0, k) if abs(f0.normalized().z) < 0.9 else (k, 1.0)   # broad across X either way
    return nh.tube(pts, rr, sides=16, scale_xy=flat), pts


def perch_feet(mb, centre, col, spread=0.03, r=0.008, toe=0.035, claw=(0.15, 0.13, 0.12), top=None):
    """Two short legs gripping (standing on z = centre.z): forward toes and a hind toe. top: the
    height where the legs enter the belly feathers (default 4.5 leg radii)."""
    centre = Vector(centre)
    top = r * 4.5 if top is None else top
    for sx in (-1, 1):
        base = centre + Vector((sx * spread, 0, 0))
        mb.add(nh.tube([tuple(base + Vector((0, 0.004, top))), tuple(base + Vector((0, 0, r * 0.6)))],
                       [r * 1.3, r], sides=8), col)
        for a in (-0.35, 0.0, 0.35, math.pi):
            d = Vector((math.sin(a) * sx * 0.7, -math.cos(a), 0))
            L = toe * (0.6 if a == math.pi else 1.0)
            tip = base + d * L + Vector((0, 0, r * 0.3))
            mb.add(nh.tube([tuple(base + Vector((0, 0, r * 0.6))), tuple(tip)], [r * 0.7, r * 0.45], sides=6), col)
            mb.add(nh.tube([tuple(tip), tuple(tip + d * L * 0.25 + Vector((0, 0, -r * 0.4)))], [r * 0.4, 0.0], sides=5), claw)
