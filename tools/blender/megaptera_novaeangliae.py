"""
Procedural humpback whale (Megaptera novaeangliae, Pleistocene to today, all oceans)
for map colonies.

A robust rorqual about 14 m long and 30-40 tonnes, famous for its long, complex
songs, its breaches and the bubble nets it blows to corral herring and krill.
A stout body, deepest round the flippers, a broad flat head studded with knobs
(tubercles, each holding a sensory hair) along the top of the snout and the
lower jaw, a cluster of them on the chin, a dozen-odd broad throat grooves
running back to the navel, a small dorsal fin set on a low hump two-thirds of
the way back, enormous wing-like pectoral flippers (nearly a third of the body
length) with knobbly leading edges, and broad flukes with a scalloped trailing
edge. Black above; a white, mottled belly and throat; white flippers and white
undersides to the flukes, rimmed black.

Reuses the cetacean loft and fin slabs from delphinus_delphis.py (like
balaenoptera_musculus.py) with humpback proportions, fins and colours; the body,
hump, dorsal fin and flukes are fused into one surface (fine voxel, decimated),
the throat grooves pressed in; the flippers are lofted aerofoils (scalloped
leading edge) added as clean shells, then the tubercles, socketed eyes and
blowholes. Body depth ~0.22 of length (Scammon 1872 plate, underwater photos).
Smooth skin: quality.json detail "none". Pivot at the body centre, faces -Y.

Usage:
  blender --background --python tools/blender/megaptera_novaeangliae.py -- [--render out.png]

Output: Assets/Resources/Models/Species/MegapteraNovaeangliae.fbx
"""

import math
import sys
from pathlib import Path

from mathutils import Matrix, Vector, noise

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import delphinus_delphis as dd  # noqa: E402

VOXEL = 0.008
MAX_TRIS = 11200

BLACK = (0.12, 0.13, 0.15)
SLATE = (0.24, 0.25, 0.28)
WHITE = (0.92, 0.92, 0.90)
MOTTLE = (0.55, 0.56, 0.58)
GROOVE = (0.30, 0.30, 0.33)
KNOB = (0.10, 0.10, 0.12)
JAW = (0.27, 0.28, 0.31)     # the lower jaws: a paler, mottled slate below the mouth line
EYE = (0.02, 0.02, 0.025)

# a stout body, deepest round the flippers; a broad, flat head and a deep tail stock
# measured on the Scammon plate (1872) and underwater side photos: max depth ~0.21-0.24 of the
# total length just behind the flippers (a much stockier rorqual than the blue whale), width a
# little less than depth; a slim flat-topped head, a deep throat, a long narrowing tail stock
dd.HALF_W = [(-1.0, 0.022), (-0.97, 0.052), (-0.90, 0.088), (-0.78, 0.132), (-0.60, 0.175), (-0.40, 0.192),
             (-0.15, 0.186), (0.10, 0.156), (0.35, 0.100), (0.55, 0.058), (0.70, 0.034), (0.80, 0.026)]
dd.HALF_H_TOP = [(-1.0, 0.016), (-0.97, 0.030), (-0.90, 0.052), (-0.78, 0.088), (-0.62, 0.142), (-0.42, 0.190),
                 (-0.20, 0.200), (0.05, 0.182), (0.30, 0.138), (0.50, 0.092), (0.65, 0.060), (0.80, 0.036)]
dd.HALF_H_BOT = [(-1.0, 0.022), (-0.97, 0.054), (-0.90, 0.100), (-0.78, 0.160), (-0.62, 0.215), (-0.42, 0.245),
                 (-0.20, 0.222), (0.05, 0.170), (0.30, 0.104), (0.50, 0.066), (0.65, 0.045), (0.80, 0.032)]
dd.CENTER_Z = [(-1.0, -0.012), (-0.80, 0.0), (0.8, 0.0)]
dd.Y_MELON = -2.0

Y_NAVEL = -0.12          # the throat grooves run back to here
FLIP_ROOT = (-0.50, -0.38)   # leading / trailing edge of the flipper root (y)
FLIP_LEN = 0.60


# the face (measured on underwater side photos and the lunge / spyhop head-on photos): the eye sits
# just above and behind the gape corner, behind the blowholes (~0.20 of the length from the tip);
# the mouth line runs from low at the tip, rises a little along the rostrum, then bends down to the
# gape corner under the eye; the flat-topped rostrum with its median ridge sits inside the wider,
# out-bowed lower jaws, whose tip juts a little past it
Y_GAPE = -0.615
Y_EYE = -0.595
HEAD_END = -0.50
LIP = [(-1.0, -0.24), (-0.96, -0.14), (-0.88, -0.05), (-0.78, -0.03), (-0.70, -0.11), (-0.65, -0.26),
       (Y_GAPE, -0.38), (-0.56, -0.50)]


def lip_r(y):
    """The mouth line as a fraction of the flank height (rel_z)."""
    return dd._interp(LIP, min(y, -0.56))


def head_section(y, a):
    """dd.section reshaped on the head: a narrower, flat-topped rostrum with a low median ridge,
    a lip step at the mouth line, the lower jaws bowed out below it and the chin jutting forward."""
    p = dd.section(y, a)
    f = nh.smoothstep(HEAD_END, HEAD_END - 0.15, y)
    if f <= 0.0:
        return p
    zc = dd.zc(y)
    h = dd.ht(y) if p.z >= zc else dd.hb(y)
    r = (p.z - zc) / max(h, 1e-3)
    W = dd.w(y)
    lip = lip_r(y)
    g = f * nh.smoothstep(Y_GAPE + 0.08, Y_GAPE - 0.03, y)       # the jaws: only ahead of the gape
    up = nh.smoothstep(lip - 0.02, lip + 0.30, r)                 # 0 at the lip, 1 on the rostrum
    sx = 1.0 if p.x >= 0 else -1.0
    x = p.x * (1.0 - 0.20 * up * g)
    x -= sx * W * 0.100 * math.exp(-((r - lip) / 0.09) ** 2) * g                 # the lip step
    x += sx * W * 0.120 * math.exp(-((r - (lip - 0.20)) / 0.20) ** 2) * g * (1.0 - up)   # jaws bowed out
    z = p.z
    if r > 0.0:
        z += h * 0.07 * math.sin(math.pi * min(r, 1.0)) * up * g            # flatter top, fuller shoulders
        ridge = nh.smoothstep(-0.995, -0.96, y) * nh.smoothstep(-0.66, -0.74, y)
        z += 0.0055 * ridge * math.exp(-(p.x / max(W * 0.09, 1e-3)) ** 2) * f   # median ridge
    yy = p.y - 0.012 * (1.0 - up) * nh.smoothstep(-0.88, -0.99, y) * nh.smoothstep(lip, lip - 0.4, r)  # chin
    return Vector((x, yy, z))


# ---------------------------------------------------------------- fins

def dorsal():
    """Small, stubby dorsal fin on a long low hump, two-thirds of the way back."""
    base_z = lambda y: dd.zc(y) + dd.ht(y) - 0.02  # noqa: E731
    front, back = (0.16, base_z(0.16)), (0.47, base_z(0.47))
    hump = (0.33, dd.zc(0.33) + dd.ht(0.33) + 0.022)
    apex = (0.43, dd.zc(0.42) + dd.ht(0.42) + 0.058)
    notch = (0.45, base_z(0.45) + 0.030)
    pts = [front] + dd.curve(front, hump, 0.03, 6) + dd.curve(hump, apex, 0.05, 4) \
        + dd.curve(apex, notch, -0.12, 4) + [notch, back]
    pts += dd.curve(back, front, 0.0, 5)[1:]
    th = [0.05 for _p in pts]
    return dd.fin_slab(pts, th, lambda u, v: (Vector((0.0, u, v)), Vector((1.0, 0.0, 0.0))))


def _flip_edges(t):
    """Leading / trailing edge (u, along the body) of the flipper at t = 0..1 out along it.
    The chord is narrow at the root, broadest about a third out, then tapers to a rounded point;
    the leading edge carries about ten scalloped tubercles."""
    chord = (0.100 + 0.045 * math.sin(math.pi * min(1.0, t / 0.75))) * (1.0 - 0.40 * t) \
        * (1.0 - nh.smoothstep(0.80, 1.0, t) * 0.80)
    mid = FLIP_ROOT[0] + 0.065 + 0.03 * t * t
    knob = (0.5 - 0.5 * math.cos(t * 21.0 * math.pi)) ** 1.5 * 0.007 * nh.smoothstep(0.08, 0.2, t) \
        * (1.0 - nh.smoothstep(0.85, 1.0, t))
    return mid - chord * 0.42 - knob, mid + chord * 0.58


def flipper(sign):
    """Very long, narrow, wing-like flipper (about a third of the body length), held out and back
    and drooping a little: a lofted aerofoil (thick rounded leading edge, thin trailing edge),
    not a voxel slab, so its edges stay clean. Its root is sunk into the flank."""
    import bmesh
    droop, sweep = math.radians(42), 0.45

    def frame(u, v):
        x = sign * (dd.w(u) * 0.62 + v * math.cos(droop))
        z = dd.zc(u) - dd.hb(u) * 0.45 - v * math.sin(droop)
        return Vector((x, u + v * sweep, z)), Vector((sign * math.sin(droop), 0.0, math.cos(droop)))

    def naca(c):   # NACA 00xx half-thickness, normalised to 1 at its maximum
        return (0.2969 * math.sqrt(c) - 0.126 * c - 0.3516 * c * c + 0.2843 * c ** 3 - 0.1036 * c ** 4) / 0.1500

    bm = bmesh.new()
    ns, na = 48, 22
    rings = []
    for i in range(ns + 1):
        t = i / ns
        v = -0.04 + (FLIP_LEN + 0.04) * (t if i < ns else 1.0)
        tt = max(0.0, v / FLIP_LEN)
        if i == ns:
            ul, ut = _flip_edges(1.0)
            p, n = frame((ul + ut) * 0.5, FLIP_LEN + 0.006)
            rings.append([bm.verts.new(p)])
            continue
        ul, ut = _flip_edges(tt)
        th = (0.020 - 0.012 * tt) * (1.0 - 0.5 * nh.smoothstep(0.85, 1.0, tt))   # half-thickness
        ring = []
        for k in range(na):
            ang = k / na * math.tau
            c = 0.5 - 0.5 * math.cos(ang)            # 0 at the leading edge, 1 at the trailing edge
            side = 1.0 if ang < math.pi else -1.0
            u = ul + (ut - ul) * c
            p, n = frame(u, v)
            ring.append(bm.verts.new(p + n * side * th * naca(c)))
        rings.append(ring)
    for ra, rb in zip(rings, rings[1:]):
        if len(rb) == 1:
            for k in range(na):
                bm.faces.new([ra[k], ra[(k + 1) % na], rb[0]])
        else:
            for k in range(na):
                j = (k + 1) % na
                bm.faces.new([ra[k], ra[j], rb[j], rb[k]])
    cap = bm.faces.new(rings[0])
    bmesh.ops.triangulate(bm, faces=[cap])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def flukes():
    """Broad flukes, swept back to pointed tips, with a deep median notch and a scalloped
    (wavy, serrated) trailing edge."""
    tip = (0.33, 1.02)
    half = [(0.0, 0.77), (0.035, 0.80)] + dd.curve((0.035, 0.80), tip, -0.06, 14)
    n = 26
    notch = (0.018, 0.94)
    for i in range(1, n + 1):   # trailing edge: from the pointed tip forward and in to the notch
        t = i / n
        x = tip[0] + (notch[0] - tip[0]) * t
        y = tip[1] + (notch[1] - tip[1]) * (t ** 0.7) + 0.015 * math.sin(t * math.pi)
        y += 0.008 * (0.5 - 0.5 * math.cos(t * 14.0 * math.pi)) * nh.smoothstep(0.0, 0.12, t) \
            * (1.0 - nh.smoothstep(0.85, 1.0, t))
        half.append((x, y))
    half.append((0.0, 0.915))
    pts = half + [(-x, y) for x, y in reversed(half[1:-1])]
    th = [0.045 - 0.025 * min(1.0, abs(x) / 0.34) for x, _y in pts]
    return dd.fin_slab(pts, th, lambda u, v: (Vector((u, v, dd.zc(dd.Y_PED))), Vector((0.0, 0.0, 1.0))))


# ---------------------------------------------------------------- surface and colour

def groove_amount(p):
    """0..1 on the throat grooves: broad furrows from the chin back to the navel."""
    y = p.y
    if y > Y_NAVEL or y < -0.985:
        return 0.0
    r = dd.rel_z(p)
    if r > -0.28 or (y < Y_GAPE + 0.06 and r > lip_r(y) - 0.52):
        return 0.0
    xx = p.x / max(dd.w(y), 1e-3)
    g = 0.5 + 0.5 * math.cos(xx * 26.0)
    return nh.smoothstep(0.80, 0.97, g) * nh.smoothstep(-0.28, -0.42, r) * nh.smoothstep(Y_NAVEL, Y_NAVEL - 0.12, y)


def flipper_color(p, n):
    """White flippers (North Atlantic form), a little grey mottling near the root and on top."""
    mott = noise.noise(p * 16.0)
    root = 1.0 - nh.smoothstep(0.0, 0.10, abs(p.x) - dd.w(FLIP_ROOT[0]) * 0.62)
    col = nh.lerp(WHITE, SLATE, root * (0.8 if n.z > 0 else 0.35))
    return nh.lerp(col, MOTTLE, 0.35 * nh.smoothstep(0.3, 0.6, mott))


def is_flipper(p):
    return dd.outside(p) > 0.010 and FLIP_ROOT[0] - 0.05 < p.y < FLIP_ROOT[0] + 0.5 and p.z < dd.zc(p.y) \
        and abs(p.x) > dd.w(p.y) * 0.7


def body_color(p, n):
    y = p.y
    mott = noise.noise(p * 16.0)
    # flukes: black on top, white below with a black trailing rim and a few dark marks
    if y > dd.Y_PED + 0.02:
        if n.z >= -0.2:
            return BLACK
        rim = 1.0 - nh.smoothstep(0.012, 0.03, _fluke_edge_dist(p))
        col = nh.lerp(WHITE, BLACK, nh.smoothstep(0.35, 0.55, noise.noise(p * 9.0 + Vector((5, 2, 1)))))
        return nh.lerp(col, BLACK, max(rim, 1.0 - nh.smoothstep(0.82, 0.86, y)))
    # flippers: white, a little grey mottling near the root and on top
    if is_flipper(p):
        col = WHITE
        root = 1.0 - nh.smoothstep(0.0, 0.12, abs(p.x) - dd.w(FLIP_ROOT[0]) * 0.7)
        col = nh.lerp(col, SLATE, max(root * 0.8, 0.0) * (1.0 if n.z > 0 else 0.4))
        return nh.lerp(col, MOTTLE, 0.4 * nh.smoothstep(0.3, 0.6, mott))
    if dd.outside(p) > 0.010:   # dorsal fin and hump
        return BLACK
    r = dd.rel_z(p)
    col = nh.lerp(BLACK, SLATE, 0.35 * nh.smoothstep(0.0, 0.6, mott))
    # white mottled belly and throat; white reaches higher on the flanks round the flippers
    belly_b = -0.35 + 0.12 * math.exp(-((y + 0.35) / 0.25) ** 2) - 0.25 * nh.smoothstep(0.15, 0.5, y)
    belly_b += noise.noise(Vector((y * 6.0, p.x * 4.0, 1.3))) * 0.10
    belly_b -= 0.30 * nh.smoothstep(-0.50, -0.66, y)   # the jaws stay dark down past the lip
    if y < Y_GAPE + 0.08:   # the white throat starts below the bowed-out lower jaws
        t = nh.smoothstep(Y_GAPE + 0.08, Y_GAPE, y)
        belly_b = belly_b + (min(belly_b, lip_r(y) - 0.50) - belly_b) * t
    under = 1.0 - nh.smoothstep(belly_b - 0.06, belly_b + 0.06, r)
    under *= nh.smoothstep(-0.97, -0.90, y)                   # the chin stays dark round its knobs
    belly = nh.lerp(WHITE, MOTTLE, 0.45 * nh.smoothstep(0.1, 0.5, noise.noise(p * 22.0 + Vector((2, 7, 1)))))
    col = nh.lerp(col, belly, under)
    col = nh.lerp(col, GROOVE, groove_amount(p) * 0.6)
    # the lower jaw a paler, mottled slate under a dark lip line along the arched mouth
    if y < Y_GAPE + 0.03:
        lip = lip_r(y)
        jaw = nh.smoothstep(lip - 0.04, lip - 0.12, r) * nh.smoothstep(Y_GAPE + 0.03, Y_GAPE - 0.02, y) * (1.0 - under)
        pale = nh.lerp(JAW, MOTTLE, 0.40 * nh.smoothstep(0.0, 0.6, noise.noise(p * 26.0 + Vector((4, 1, 3)))))
        col = nh.lerp(col, pale, 0.9 * jaw)
        col = nh.lerp(col, (0.02, 0.02, 0.025), 1.0 - nh.smoothstep(0.02, 0.05, abs(r - lip)))
    return col


def _fluke_edge_dist(p):
    """Rough distance from a fluke point to the trailing edge (behind it)."""
    ax = min(abs(p.x), 0.33)
    t = (0.33 - ax) / (0.33 - 0.018)
    y_edge = 1.02 + (0.94 - 1.02) * (t ** 0.7) + 0.015 * math.sin(t * math.pi)
    return max(0.0, y_edge - p.y)


def skin_detail(bm):
    """Throat grooves pressed in, faint ripple on the flanks."""
    bm.normal_update()
    for v in bm.verts:
        p = v.co
        d = noise.noise(p * 30.0) * 0.0004 - groove_amount(p) * 0.004
        v.co = p + v.normal * d


# ---------------------------------------------------------------- tubercles, eyes, blowholes

def _on_skin(tree, y, u, r):
    """The point on the fused skin seen from the head's axis towards (u * half-width, r * height)
    at y, and the outward direction there."""
    zc = dd.zc(y)
    d = Vector((u * dd.w(y), 0.0, r * (dd.ht(y) if r >= 0 else dd.hb(y)))).normalized()
    hit = tree.ray_cast(Vector((0.0, y, zc)) + d * 0.6, -d, 1.0)
    if hit[0] is None:
        return Vector((0.0, y, zc)) + d * dd.w(y), d
    return hit[0], hit[1]


def _knob(mb, tree, y, u, r, rad):
    """A tubercle: a low rounded knob, half sunk in the skin (not a bead stuck on)."""
    c, n = _on_skin(tree, y, u, r)
    q = Vector((0.0, 0.0, 1.0)).rotation_difference(n)
    rad *= 0.72
    bm = nh.uv_ellipsoid((0, 0, 0), (rad, rad * 1.1, rad * 0.7), segments=8, rings=5)
    nh.transform(bm, q.to_matrix().to_4x4())
    nh.transform(bm, Matrix.Translation(c - n * rad * 0.50))
    mb.add(bm, KNOB)


def tubercles(mb, tree):
    rnd = lambda k: noise.noise(Vector((k * 1.37, 0.3, 2.1)))  # noqa: E731
    k = 0
    for sx in (1, -1):
        # a row each side of the median ridge, from near the tip back to the splash guard
        for i in range(7):
            y = -0.966 + i * 0.040 + rnd(k) * 0.008
            _knob(mb, tree, y, sx * (0.20 + 0.03 * rnd(k + 9)), 0.9, 0.0085 + 0.002 * rnd(k + 50)); k += 1
        # a row along the upper lip edge
        for i in range(8):
            y = -0.975 + i * 0.042 + rnd(k) * 0.008
            _knob(mb, tree, y, sx * 1.0, lip_r(y) + 0.20, 0.0085 + 0.002 * rnd(k + 50)); k += 1
        # a few scattered between
        for i in range(3):
            y = -0.93 + i * 0.07 + rnd(k) * 0.012
            _knob(mb, tree, y, sx * 0.55, 0.75, 0.008); k += 1
        # a row along the lower jaw, just under the lip
        for i in range(8):
            y = -0.972 + i * 0.044
            _knob(mb, tree, y, sx * 1.0, lip_r(y) - 0.16, 0.0085); k += 1
    # the knobbly cluster on the chin (the "chin knob")
    for i in range(7):
        a = math.radians(-55 - i * 12.0 + rnd(i + 200) * 6.0)
        y = -0.988 + 0.014 * (i % 2)
        _knob(mb, tree, y, math.cos(a), math.sin(a), 0.0105 + 0.002 * rnd(i + 400))


def eye(mb, at, out, r):
    """A small, dark whale eye set in a socket under a heavy upper lid (like nh.eye, lighter)."""
    up, fwd = Vector((0.0, 0.0, 1.0)), Vector((0.0, -1.0, 0.0))
    mb.add(nh.ellipsoid(tuple(at - out * r * 0.75), (r * 1.6, r * 1.8, r * 1.2), subdivisions=2), (0.03, 0.03, 0.035))
    mb.add(nh.ellipsoid(tuple(at - out * r * 0.3), (r, r * 1.15, r * 0.85), subdivisions=2), (0.10, 0.07, 0.05))
    look = (out * 0.8 + fwd * 0.4).normalized()
    mb.add(nh.ellipsoid(tuple(at - out * r * 0.3 + look * r * 0.6), (r * 0.5, r * 0.5, r * 0.45), subdivisions=2),
           (0.01, 0.01, 0.01))
    mb.add(nh.ellipsoid(tuple(at - out * r * 0.3 + (look + up * 0.5 + fwd * 0.2).normalized() * r * 0.93),
                        (r * 0.17, r * 0.17, r * 0.17), subdivisions=1), (0.9, 0.9, 0.88))
    mb.add(nh.ellipsoid(tuple(at + up * r * 0.80 - out * r * 0.30), (r * 1.3, r * 1.4, r * 0.40), subdivisions=2), BLACK)


def details(mb, tree):
    tubercles(mb, tree)
    for sx in (-1, 1):
        # small eye just above and behind the gape corner, on a low swelling, in a socket
        c, n = _on_skin(tree, Y_EYE, sx * 1.0, lip_r(Y_GAPE) + 0.20)
        eye(mb, c, n, 0.0080)
        # paired blowhole slits just behind the splash guard, converging forward
        y = -0.672
        c, n = _on_skin(tree, y, sx * 0.12, 1.0)
        bm = nh.ellipsoid((0, 0, 0), (0.0035, 0.017, 0.004), subdivisions=1)
        nh.transform(bm, Matrix.Rotation(sx * math.radians(14), 4, "Z"))
        nh.transform(bm, Matrix.Translation(c - n * 0.0015))
        mb.add(bm, (0.02, 0.02, 0.03))


def head_parts(parts):
    """Swellings fused into the skin: the splash guard ahead of the blowholes, the eye mounds."""
    grey = (0.5, 0.5, 0.5)
    y = -0.700
    parts.add(nh.ellipsoid((0, y, dd.zc(y) + dd.ht(y) - 0.004), (0.030, 0.020, 0.011), subdivisions=3), grey)
    for sx in (-1, 1):
        y = Y_EYE
        r = lip_r(Y_GAPE) + 0.20
        a = -math.asin(min(1.0, abs(r)) ** (2.25 / 2.0))
        c = head_section(y, a)
        parts.add(nh.ellipsoid((sx * (c.x - 0.009), y + 0.010, c.z + 0.004), (0.011, 0.060, 0.032), subdivisions=3),
                  grey)


def build():
    import nh_cre_core as cc
    from mathutils.bvhtree import BVHTree
    parts = nh.MeshBuilder()
    grey = (0.5, 0.5, 0.5)   # repainted after fusing
    parts.add(dd.loft(dd.Y_TIP, dd.Y_PED + 0.02, 170, 72, head_section), grey)
    head_parts(parts)
    parts.add(dorsal(), grey)
    parts.add(flukes(), grey)
    fused = parts.fuse(voxel=VOXEL, smooth=6, smooth_factor=0.5)
    skin_detail(fused)
    fused = cc.decimate(fused, MAX_TRIS)
    tree = BVHTree.FromBMesh(fused)
    mb = nh.MeshBuilder()
    mb.add(fused.copy(), body_color)
    for sg in (-1, 1):
        mb.add(flipper(sg), flipper_color)
    details(mb, tree)
    fused.free()
    return mb.to_object("MegapteraNovaeangliae", roughness=0.35)


if __name__ == "__main__":
    nh.run(build, "MegapteraNovaeangliae", background=(0.05, 0.18, 0.24),
           views=((35, 25), (-90, 4), (180, -40), (0, 70)))
