"""
Procedural short-beaked common dolphin (Delphinus delphis) for the map (Swim style).

A slender, streamlined body with a long, narrow beak set off from the rounded
melon by a sharp crease, a tall falcate dorsal fin at mid-back, small pointed
flippers, a laterally compressed tail stock and broad notched flukes.

The body, dorsal fin, flippers and flukes are lofted sections and fin slabs
fused into one seamless surface (nh_model.MeshBuilder.fuse) and repainted
analytically with the species' criss-cross "hourglass": a dark cape on the back
that dips into a V under the dorsal fin, a tan-yellow thoracic patch in front
of it and a pale grey patch behind, a white belly, a dark stripe from the
chin to the flipper, a dark eye patch joined to the beak, and dark fins.
Crisp eyes and a blowhole are added on top.

Usage:
  blender --background --python tools/blender/delphinus_delphis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/CommonDolphin.fbx
Pivot at the body centre, faces -Y, dorsal fin up (+Z). About 2 units long.
"""

import math
import sys
from pathlib import Path

import bmesh
from mathutils import Vector, noise

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402

VOXEL = 0.017

CAPE = (0.10, 0.11, 0.14)       # dark charcoal back
TAN = (0.86, 0.70, 0.38)        # yellow-ochre thoracic patch
GREY = (0.48, 0.50, 0.54)       # pale grey rear flank patch
HEAD_GREY = (0.42, 0.44, 0.48)
BELLY = (0.94, 0.94, 0.93)
STRIPE = (0.20, 0.21, 0.25)
FIN = (0.09, 0.10, 0.12)
EYE = (0.02, 0.02, 0.025)

Y_TIP, Y_PED = -1.0, 0.80      # beak tip, end of the tail stock
Y_MELON = -0.84                # beak / melon crease


# ---------------------------------------------------------------- body profile

def _interp(table, y):
    """Monotone cubic (PCHIP) interpolation through (y, value) control points."""
    if y <= table[0][0]:
        return table[0][1]
    if y >= table[-1][0]:
        return table[-1][1]
    xs = [p[0] for p in table]
    vs = [p[1] for p in table]
    n = len(xs)
    d = [(vs[i + 1] - vs[i]) / (xs[i + 1] - xs[i]) for i in range(n - 1)]
    m = [d[0]]
    for i in range(1, n - 1):
        if d[i - 1] * d[i] <= 0:
            m.append(0.0)
            continue
        h0, h1 = xs[i] - xs[i - 1], xs[i + 1] - xs[i]
        w1, w2 = 2 * h1 + h0, h1 + 2 * h0
        m.append((w1 + w2) / (w1 / d[i - 1] + w2 / d[i]))
    m.append(d[-1])
    for i in range(n - 1):
        if y <= xs[i + 1]:
            h = xs[i + 1] - xs[i]
            t = (y - xs[i]) / h
            h00, h10 = 2 * t ** 3 - 3 * t ** 2 + 1, t ** 3 - 2 * t ** 2 + t
            h01, h11 = -2 * t ** 3 + 3 * t ** 2, t ** 3 - t ** 2
            return h00 * vs[i] + h10 * h * m[i] + h01 * vs[i + 1] + h11 * h * m[i + 1]
    return vs[-1]


HALF_W = [(-1.0, 0.010), (-0.97, 0.024), (-0.90, 0.034), (-0.85, 0.045), (-0.80, 0.080), (-0.72, 0.115),
          (-0.55, 0.150), (-0.30, 0.170), (-0.08, 0.165), (0.15, 0.140), (0.40, 0.095), (0.60, 0.052),
          (0.72, 0.034), (0.80, 0.030)]
HALF_H_TOP = [(-1.0, 0.010), (-0.97, 0.018), (-0.90, 0.024), (-0.855, 0.032), (-0.82, 0.085), (-0.76, 0.130),
              (-0.62, 0.165), (-0.38, 0.190), (-0.10, 0.188), (0.15, 0.160), (0.40, 0.120), (0.60, 0.088),
              (0.72, 0.058), (0.80, 0.036)]
HALF_H_BOT = [(-1.0, 0.010), (-0.97, 0.018), (-0.90, 0.025), (-0.85, 0.036), (-0.78, 0.075), (-0.66, 0.125),
              (-0.42, 0.175), (-0.12, 0.182), (0.15, 0.150), (0.40, 0.100), (0.60, 0.070), (0.72, 0.046),
              (0.80, 0.032)]
CENTER_Z = [(-1.0, -0.035), (-0.86, -0.03), (-0.70, -0.005), (-0.3, 0.0), (0.8, 0.0)]


def w(y): return _interp(HALF_W, y)
def ht(y): return _interp(HALF_H_TOP, y)
def hb(y): return _interp(HALF_H_BOT, y)
def zc(y): return _interp(CENTER_Z, y)


def section(y, a, n=2.25):
    """Superellipse cross-section point at angle a (0 = +x, pi/2 = up)."""
    c, s = math.cos(a), math.sin(a)
    x = w(y) * math.copysign(abs(c) ** (2.0 / n), c)
    hz = ht(y) if s >= 0 else hb(y)
    return Vector((x, y, zc(y) + hz * math.copysign(abs(s) ** (2.0 / n), s)))


def loft(y0, y1, ny, na, point):
    """Closed lofted shell between y0 and y1 (pointed caps) from point(y, angle)."""
    bm = bmesh.new()
    ys = [y0 + (y1 - y0) * (0.5 - 0.5 * math.cos(i / (ny - 1) * math.pi)) for i in range(ny)]
    rings = []
    for i, y in enumerate(ys):
        if i == 0 or i == ny - 1:
            p = sum((point(y, k / na * math.tau) for k in range(na)), Vector()) / na
            rings.append([bm.verts.new(p)])
            continue
        rings.append([bm.verts.new(point(y, k / na * math.tau)) for k in range(na)])
    for a, b in zip(rings, rings[1:]):
        if len(a) == 1:
            for k in range(na):
                bm.faces.new([a[0], b[(k + 1) % na], b[k]])
        elif len(b) == 1:
            for k in range(na):
                bm.faces.new([a[k], a[(k + 1) % na], b[0]])
        else:
            for k in range(na):
                j = (k + 1) % na
                bm.faces.new([a[k], a[j], b[j], b[k]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def fin_slab(outline, thick, frame):
    """Fin from a 2D outline [(u, v)] with a thickness per point; frame(u, v) -> (pos, normal)."""
    bm = bmesh.new()
    top, bot = [], []
    for (u, v), t in zip(outline, thick):
        p, n = frame(u, v)
        top.append(bm.verts.new(p + n * t * 0.5))
        bot.append(bm.verts.new(p - n * t * 0.5))
    bm.faces.new(top)
    bm.faces.new(list(reversed(bot)))
    m = len(outline)
    for i in range(m):
        j = (i + 1) % m
        bm.faces.new([top[i], bot[i], bot[j], top[j]])
    bmesh.ops.triangulate(bm, faces=bm.faces, ngon_method="EAR_CLIP")
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def curve(p0, p1, bulge, steps):
    """Points from p0 to p1 (exclusive of p1) bowed sideways by `bulge` (fraction of length)."""
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    side = Vector((-d.y, d.x))
    return [tuple(p0 + d * (i / steps) + side * bulge * math.sin(i / steps * math.pi)) for i in range(steps)]


# ---------------------------------------------------------------- fins

def dorsal():
    """Tall falcate dorsal fin: convex leading edge, deeply concave trailing edge."""
    base_z = lambda y: zc(y) + ht(y) - 0.04  # noqa: E731
    front, back = (-0.16, base_z(-0.16)), (0.16, base_z(0.16))
    apex = (0.18, ht(0.0) + 0.26)
    notch = (0.13, base_z(0.13) + 0.06)
    pts = [front] + curve(front, apex, 0.08, 10) + curve(apex, notch, -0.16, 9) + [notch, back]
    pts += curve(back, front, 0.0, 4)[1:]
    th = [0.07 - 0.035 * min(1.0, max(0.0, (v - ht(0.0)) / 0.26)) for _u, v in pts]
    return fin_slab(pts, th, lambda u, v: (Vector((0.0, u, v)), Vector((1.0, 0.0, 0.0))))


def flukes():
    """Broad horizontal flukes, swept back to pointed tips with a median notch."""
    half = [(0.0, 0.72), (0.04, 0.76)] + curve((0.04, 0.76), (0.33, 0.99), -0.10, 9) \
        + curve((0.33, 0.99), (0.03, 0.935), -0.05, 8) + [(0.03, 0.935), (0.0, 0.915)]
    pts = half + [(-x, y) for x, y in reversed(half[1:-1])]
    th = [0.055 - 0.025 * min(1.0, abs(x) / 0.33) for x, _y in pts]
    return fin_slab(pts, th, lambda u, v: (Vector((u, v, zc(Y_PED))), Vector((0.0, 0.0, 1.0))))


def flipper(sign):
    """Small, pointed, swept-back pectoral flipper hanging below the flank."""
    droop, sweep = math.radians(38), 0.95
    def frame(u, v):
        x = sign * (w(u) * 0.75 + v * math.cos(droop))
        z = zc(u) - hb(u) * 0.55 - v * math.sin(droop)
        return Vector((x, u + v * sweep, z)), Vector((sign * math.sin(droop), 0.0, math.cos(droop)))
    a, b = (-0.62, 0.0), (-0.52, 0.0)
    tip = (-0.60, 0.24)
    pts = [a] + curve(a, tip, 0.18, 8) + curve(tip, b, 0.10, 7) + [b]
    th = [0.05 - 0.02 * min(1.0, v / 0.24) for _u, v in pts]
    return fin_slab(pts, th, frame)


# ---------------------------------------------------------------- colour

def rel_z(p):
    """-1 (belly) .. 1 (back) across the flank at the point's y."""
    y = max(min(p.y, Y_PED), Y_TIP)
    d = p.z - zc(y)
    return d / max(ht(y) if d >= 0 else hb(y), 1e-3)


def outside(p):
    """How far a point sits outside the body envelope (0 on the body), to find the fins."""
    y = max(min(p.y, Y_PED), Y_TIP)
    hz = ht(y) if p.z >= zc(y) else hb(y)
    r = math.sqrt((p.x / max(w(y), 1e-3)) ** 2 + ((p.z - zc(y)) / max(hz, 1e-3)) ** 2)
    return max(0.0, r - 1.0) * min(w(y), hz)


def seg_dist(p, a, b):
    p, a, b = Vector(p), Vector(a), Vector(b)
    ab = b - a
    t = max(0.0, min(1.0, (p - a).dot(ab) / ab.dot(ab)))
    return (p - (a + ab * t)).length


def body_color(p, n):
    y = p.y
    yc = max(min(y, Y_PED), Y_TIP)
    # fins are dark
    if y > Y_PED + 0.02 or (outside(p) > 0.012 and y > 0.55):
        return FIN
    if outside(p) > 0.012:
        return nh.lerp(FIN, STRIPE, nh.smoothstep(0.3, -0.5, n.z) * 0.4) if p.z < zc(yc) else FIN

    r = rel_z(p)
    wob = noise.noise(Vector((y * 4.0, 0.0, 2.1))) * 0.05
    # dark cape on the back, dipping in a V below the dorsal fin
    v_dip = max(0.0, 1.0 - abs(y - 0.0) / 0.32) ** 1.2
    cape_b = 0.55 - 0.85 * v_dip + wob
    cape_b -= 0.25 * nh.smoothstep(-0.66, -0.80, y)    # cape covers more of the head toward the beak
    # white belly, rising toward the crossing point and falling again behind it
    belly_b = -0.42 + 0.26 * max(0.0, 1.0 - abs(y - 0.0) / 0.4) - 0.6 * nh.smoothstep(0.42, 0.68, y)
    belly_b -= 0.25 * nh.smoothstep(-0.7, -0.85, y)
    # tan in front of the crossing, grey behind (the split leans forward toward the belly)
    split = 0.02 + 0.10 * r
    flank = nh.lerp(TAN, GREY, nh.smoothstep(split - 0.025, split + 0.025, y))
    flank = nh.lerp(HEAD_GREY, flank, nh.smoothstep(-0.70, -0.60, y))
    # tan patch is brightest along its centre, fading a little toward the back
    flank = nh.lerp(flank, (0.70, 0.58, 0.36), nh.smoothstep(-0.2, 0.0, y) * nh.smoothstep(split + 0.02, split - 0.05, y) * 0.4)

    col = nh.lerp(flank, BELLY, 1.0 - nh.smoothstep(belly_b - 0.04, belly_b + 0.04, r))
    col = nh.lerp(col, CAPE, nh.smoothstep(cape_b - 0.05, cape_b + 0.05, r))

    side = Vector((y, r * 0.15))
    # dark stripe from the lower jaw to the flipper
    col = nh.lerp(col, STRIPE, (1.0 - nh.smoothstep(0.006, 0.014, seg_dist(side, (-0.84, -0.10 * 0.15), (-0.60, -0.62 * 0.15)))) * 0.9)
    # dark eye patch, joined to the beak by a thin line
    col = nh.lerp(col, STRIPE, 1.0 - nh.smoothstep(0.016, 0.026, seg_dist(side, (-0.72, 0.03 * 0.15), (-0.70, 0.03 * 0.15))))
    col = nh.lerp(col, STRIPE, (1.0 - nh.smoothstep(0.004, 0.010, seg_dist(side, (-0.85, 0.12 * 0.15), (-0.72, 0.03 * 0.15)))) * 0.85)
    # beak: dark above, a thin dark lip line, paler below
    if y < Y_MELON + 0.02:
        beak = CAPE if r > 0.05 else nh.lerp(HEAD_GREY, BELLY, nh.smoothstep(-0.2, -0.8, r) * 0.6)
        col = nh.lerp(col, beak, nh.smoothstep(Y_MELON + 0.02, Y_MELON - 0.01, y))
        col = nh.lerp(col, STRIPE, 1.0 - nh.smoothstep(0.03, 0.12, abs(r)))
    return col


def skin_detail(bm):
    """Very faint ripple so the big smooth flanks don't look like plastic."""
    bm.normal_update()
    for v in bm.verts:
        v.co = v.co + v.normal * noise.noise(v.co * 30.0) * 0.0008


# ---------------------------------------------------------------- dolphin-only shape (model-iterate 2026-12)
# The helpers above (tables, section, loft, fin_slab, curve, dorsal, flukes, flipper, body_color, rel_z,
# outside, skin_detail) are imported by other cetacean scripts and stay exactly as they were. The common
# dolphin itself is built from the D_* tables and d_* functions below (measured on field photos, see
# tools/dossiers/animals/delphinus_delphis.md): body width 0.17 TL (laterally a little compressed: width /
# depth ~0.85), dorsal fin ~0.10 TL tall at mid-body, flippers ~0.11 TL inserted ~0.25 TL behind the beak tip,
# fluke span ~0.25 TL, beak ~0.075 TL with a thicker base, eye ~0.13 TL behind the beak tip.

D_VOXEL = 0.011          # finer remesh so the beak and melon crease survive; decimated back to D_MAX_TRIS
D_MAX_TRIS = 12000
D_EYE_Y = -0.755
D_MOUTH_Y = -0.795       # mouth corner, just in front of and below the eye

D_HALF_W = [(-1.0, 0.010), (-0.975, 0.024), (-0.92, 0.033), (-0.865, 0.042), (-0.83, 0.064), (-0.78, 0.090),
            (-0.70, 0.112), (-0.55, 0.138), (-0.30, 0.153), (-0.08, 0.150), (0.15, 0.128), (0.40, 0.086),
            (0.60, 0.046), (0.72, 0.030), (0.80, 0.027)]
D_HALF_H_TOP = [(-1.0, 0.010), (-0.975, 0.020), (-0.92, 0.027), (-0.866, 0.034), (-0.835, 0.070), (-0.79, 0.112),
                (-0.72, 0.140), (-0.60, 0.165), (-0.38, 0.186), (-0.10, 0.186), (0.15, 0.160), (0.40, 0.122),
                (0.60, 0.090), (0.72, 0.060), (0.80, 0.038)]
D_HALF_H_BOT = [(-1.0, 0.010), (-0.975, 0.020), (-0.92, 0.028), (-0.86, 0.036), (-0.80, 0.066), (-0.70, 0.110),
                (-0.50, 0.160), (-0.20, 0.180), (0.10, 0.160), (0.40, 0.100), (0.60, 0.066), (0.72, 0.042),
                (0.80, 0.030)]
D_CENTER_Z = [(-1.0, -0.040), (-0.86, -0.034), (-0.72, -0.008), (-0.4, 0.0), (0.8, 0.0)]


def d_w(y): return _interp(D_HALF_W, y)
def d_ht(y): return _interp(D_HALF_H_TOP, y)
def d_hb(y): return _interp(D_HALF_H_BOT, y)
def d_zc(y): return _interp(D_CENTER_Z, y)


def d_section(y, a, n=2.1):
    """Near-elliptical section (no rounded-square flanks); a shallow mouth groove along the beak."""
    c, s = math.cos(a), math.sin(a)
    x = d_w(y) * math.copysign(abs(c) ** (2.0 / n), c)
    hz = d_ht(y) if s >= 0 else d_hb(y)
    z = d_zc(y) + hz * math.copysign(abs(s) ** (2.0 / n), s)
    if y < D_MOUTH_Y + 0.02:
        # mouth line: slightly below the beak's mid-height, curving up a touch at the corner
        t = (y - Y_TIP) / (D_MOUTH_Y - Y_TIP)
        zm = d_zc(y) - d_hb(y) * (0.25 - 0.20 * t * t)
        fade = nh.smoothstep(D_MOUTH_Y + 0.02, D_MOUTH_Y - 0.01, y) * nh.smoothstep(Y_TIP + 0.002, Y_TIP + 0.03, y)
        x *= 1.0 - 0.22 * fade * math.exp(-((z - zm) / 0.0045) ** 2)
    return Vector((x, y, z))


def d_rel_z(p):
    y = max(min(p.y, Y_PED), Y_TIP)
    d = p.z - d_zc(y)
    return d / max(d_ht(y) if d >= 0 else d_hb(y), 1e-3)


def d_outside(p):
    y = max(min(p.y, Y_PED), Y_TIP)
    hz = d_ht(y) if p.z >= d_zc(y) else d_hb(y)
    r = math.sqrt((p.x / max(d_w(y), 1e-3)) ** 2 + ((p.z - d_zc(y)) / max(hz, 1e-3)) ** 2)
    return max(0.0, r - 1.0) * min(d_w(y), hz)


def d_dorsal():
    """Falcate dorsal fin ~0.10 TL tall: convex leading edge, concave trailing edge, rounded tip."""
    base_z = lambda y: d_zc(y) + d_ht(y) - 0.04  # noqa: E731
    front, back = (-0.17, base_z(-0.17)), (0.15, base_z(0.15))
    top = d_ht(0.0) + 0.205
    apex = (0.15, top)
    notch = (0.115, base_z(0.115) + 0.05)
    pts = [front] + curve(front, apex, 0.09, 12) + [(0.165, top - 0.004), (0.16, top - 0.014)] \
        + curve((0.155, top - 0.02), notch, -0.15, 10) + [notch, back]
    pts += curve(back, front, 0.0, 4)[1:]
    th = [0.064 - 0.040 * min(1.0, max(0.0, (v - d_ht(0.0)) / 0.205)) for _u, v in pts]
    return fin_slab(pts, th, lambda u, v: (Vector((0.0, u, v)), Vector((1.0, 0.0, 0.0))))


def d_flukes():
    """Flukes spanning ~0.25 TL, swept back to rounded-pointed tips, with a median notch."""
    half = [(0.0, 0.725), (0.03, 0.75)] + curve((0.03, 0.75), (0.235, 0.955), -0.10, 10) \
        + [(0.242, 0.968), (0.236, 0.976)] + curve((0.228, 0.978), (0.025, 0.925), -0.06, 9) \
        + [(0.025, 0.925), (0.0, 0.905)]
    pts = half + [(-x, y) for x, y in reversed(half[1:-1])]
    th = [0.048 - 0.030 * min(1.0, abs(x) / 0.24) for x, _y in pts]
    return fin_slab(pts, th, lambda u, v: (Vector((u, v, d_zc(Y_PED))), Vector((0.0, 0.0, 1.0))))


def d_flipper(sign):
    """Tapering, swept-back pectoral flipper (~0.11 TL) inserted low on the flank ~0.25 TL behind the tip."""
    droop, sweep = math.radians(36), 0.95
    def frame(u, v):
        x = sign * (d_w(u) * 0.72 + v * math.cos(droop))
        z = d_zc(u) - d_hb(u) * 0.55 - v * math.sin(droop)
        return Vector((x, u + v * sweep, z)), Vector((sign * math.sin(droop), 0.0, math.cos(droop)))
    a, b = (-0.565, 0.0), (-0.47, 0.0)
    tip = (-0.545, 0.215)
    pts = [a] + curve(a, tip, 0.17, 9) + [(tip[0] + 0.006, tip[1] + 0.004)] + curve((tip[0] + 0.012, tip[1]), b, 0.10, 8) + [b]
    th = [0.046 - 0.026 * min(1.0, v / 0.22) for _u, v in pts]
    return fin_slab(pts, th, frame)


D_CAPE = (0.23, 0.24, 0.28)       # dark grey cape (reads charcoal, not black, in photos)
D_TAN = (0.86, 0.74, 0.52)       # buff / cream-tan thoracic patch (field photos), not olive-yellow
D_GREY = (0.56, 0.58, 0.62)      # pale grey rear flank patch
D_HEAD_GREY = (0.52, 0.54, 0.58)
D_FIN = (0.19, 0.20, 0.23)


def d_body_color(p, n):
    y = p.y
    yc = max(min(y, Y_PED), Y_TIP)
    out = d_outside(p)
    if y > Y_PED + 0.02 or (out > 0.012 and y > 0.55):
        return D_FIN
    if out > 0.012:   # dorsal fin dark; flippers dark with a slightly paler underside
        return nh.lerp(D_FIN, STRIPE, nh.smoothstep(0.3, -0.5, n.z) * 0.4) if p.z < d_zc(yc) else D_FIN

    r = d_rel_z(p)
    wob = noise.noise(Vector((y * 4.0, 0.0, 2.1))) * 0.04 * nh.smoothstep(-0.70, -0.55, y)
    # dark cape, dipping in a V below the dorsal fin, covering the melon and upper beak
    v_dip = max(0.0, 1.0 - abs(y - 0.0) / 0.32) ** 1.2
    cape_b = 0.50 - 0.80 * v_dip + wob
    cape_b -= 0.12 * nh.smoothstep(-0.62, -0.76, y)
    # white belly, rising toward the crossing point and dropping behind it
    belly_b = -0.40 + 0.24 * max(0.0, 1.0 - abs(y - 0.0) / 0.4) - 0.6 * nh.smoothstep(0.42, 0.68, y)
    belly_b -= 0.20 * nh.smoothstep(-0.68, -0.82, y)
    # buff in front of the crossing, pale grey behind it
    split = 0.02 + 0.10 * r
    flank = nh.lerp(D_TAN, D_GREY, nh.smoothstep(split - 0.025, split + 0.025, y))
    # the thoracic patch narrows to a point toward the eye; the face around it is grey
    tan_front = -0.73 + 0.10 * max(0.0, abs(r + 0.05) - 0.10)
    flank = nh.lerp(D_HEAD_GREY, flank, nh.smoothstep(tan_front - 0.02, tan_front + 0.04, y))

    col = nh.lerp(flank, BELLY, 1.0 - nh.smoothstep(belly_b - 0.04, belly_b + 0.04, r))
    soft = 0.05 + 0.08 * nh.smoothstep(-0.60, -0.74, y)   # softer cape edge on the small head (vertex colours)
    col = nh.lerp(col, D_CAPE, nh.smoothstep(cape_b - soft, cape_b + soft, r))

    side = Vector((y, r * 0.15))
    # dark stripe from the mouth corner back to the flipper
    col = nh.lerp(col, STRIPE, (1.0 - nh.smoothstep(0.007, 0.015, seg_dist(side, (D_MOUTH_Y + 0.01, -0.20 * 0.15), (-0.56, -0.66 * 0.15)))) * 0.85)
    # dark eye patch, joined to the beak base by a thin line
    ez = 0.06 * 0.15
    col = nh.lerp(col, STRIPE, nh.smoothstep(0.034, 0.020, seg_dist(side, (D_EYE_Y - 0.006, ez), (D_EYE_Y + 0.016, ez))))
    col = nh.lerp(col, STRIPE, (1.0 - nh.smoothstep(0.006, 0.012, seg_dist(side, (-0.862, 0.16 * 0.15), (D_EYE_Y, ez)))) * 0.85)
    # beak: dark above, darker tip and lip line, paler below
    if y < Y_MELON + 0.03:
        beak = D_CAPE if r > 0.0 else nh.lerp(D_HEAD_GREY, BELLY, nh.smoothstep(-0.3, -0.8, r) * 0.5)
        col = nh.lerp(col, beak, nh.smoothstep(Y_MELON + 0.03, Y_MELON - 0.01, y))
        col = nh.lerp(col, STRIPE, 1.0 - nh.smoothstep(0.03, 0.07, abs(r + 0.22)))
        col = nh.lerp(col, D_FIN, nh.smoothstep(-0.975, -0.995, y))
    return col


def d_eye(sign):
    """Small almond eye sunk into the head: only a slim lens shows above the skin."""
    y = D_EYE_Y
    z = d_zc(y) + d_ht(y) * 0.06
    x = sign * d_w(y) * 0.96
    return nh.ellipsoid((x, y, z), (0.006, 0.012, 0.0075), subdivisions=2)


def d_decimate(bm, max_tris, keep):
    """Collapse-decimate bm to about max_tris, sparing vertices where keep(co) is 1 (the head, so the
    vertex-painted face markings stay crisp). Returns a new bmesh."""
    import bpy
    mesh = bpy.data.meshes.new("_dd_dec")
    bm.to_mesh(mesh)
    obj = bpy.data.objects.new("_dd_dec", mesh)
    bpy.context.scene.collection.objects.link(obj)
    vg = obj.vertex_groups.new(name="keep")
    for v in mesh.vertices:
        vg.add([v.index], 1.0 - keep(v.co), "REPLACE")
    dec = obj.modifiers.new("decimate", "DECIMATE")
    dec.decimate_type = "COLLAPSE"
    dec.vertex_group = "keep"
    dec.vertex_group_factor = 8.0
    n0 = sum(len(p.vertices) - 2 for p in mesh.polygons)
    dg = bpy.context.evaluated_depsgraph_get()
    ratio = min(1.0, max_tris / max(n0, 1))
    for _ in range(4):   # the protected head makes the result overshoot: refine the ratio
        dec.ratio = ratio
        dg.update()
        n = sum(len(p.vertices) - 2 for p in obj.evaluated_get(dg).data.polygons)
        if abs(n - max_tris) < max_tris * 0.04:
            break
        ratio = max(0.01, min(1.0, ratio * max_tris / max(n, 1)))
    out = bmesh.new()
    out.from_mesh(obj.evaluated_get(dg).to_mesh())
    obj.evaluated_get(dg).to_mesh_clear()
    bpy.data.objects.remove(obj)
    bpy.data.meshes.remove(mesh)
    bmesh.ops.triangulate(out, faces=out.faces)
    return out


def build():
    parts = nh.MeshBuilder()
    grey = (0.5, 0.5, 0.5)   # repainted after fusing
    parts.add(loft(Y_TIP, Y_PED + 0.02, 150, 48, d_section), grey)
    parts.add(d_dorsal(), grey)
    parts.add(d_flukes(), grey)
    for sg in (-1, 1):
        parts.add(d_flipper(sg), grey)
    fused = parts.fuse(voxel=D_VOXEL, smooth=6, smooth_factor=0.5)
    fused = d_decimate(fused, D_MAX_TRIS, lambda co: nh.smoothstep(-0.56, -0.66, co.y))
    skin_detail(fused)

    mb = nh.MeshBuilder()
    mb.add(fused, d_body_color)
    for sg in (-1, 1):
        mb.add(d_eye(sg), EYE)
    # blowhole: a small dark crescent on top of the head, above and just behind the eye
    y = -0.665
    mb.add(nh.ellipsoid((0, y, d_zc(y) + d_ht(y) - 0.002), (0.016, 0.005, 0.005), subdivisions=1), (0.05, 0.05, 0.06))

    return mb.to_object("CommonDolphin", roughness=0.35)


if __name__ == "__main__":
    nh.run(build, "CommonDolphin", background=(0.05, 0.18, 0.24),
           views=((35, 25), (-90, 4), (90, 4), (30, 62), (180, -40)))
