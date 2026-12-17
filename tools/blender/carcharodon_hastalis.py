"""
Procedural Carcharodon hastalis (the broad-toothed mako, Oligocene/Miocene to Pliocene seas
worldwide), the probable ancestor of the great white shark (Map: Swim style).

A big lamnid about 6 m long, built like a slimmer great white / enlarged mako: a
torpedo body (TL:depth ~5.5, egg-shaped cross-section), a conical pointed snout, a big
black eye above the front of the mouth, five long gill slits, long falcate pectorals
(~0.19 TL), a tall first dorsal (~0.09 TL), tiny second dorsal and anal fins, a lunate
tail with nearly equal lobes and a keel on each side of the caudal peduncle. The mouth
hangs slightly open over rows of broad, flat, smooth-edged triangular teeth. Colour
(inferred from the mako and great white): blue-grey above, sharply white below.

The body (with all fins) and the lower jaw are lofted sections and aerofoil fin slabs
fused into one surface (nh_model.MeshBuilder.fuse); the helpers are adapted from
otodus_megalodon.py (copied, not shared). Teeth and eyes are separate shells.

Usage:
  blender --background --python tools/blender/carcharodon_hastalis.py -- [--render out.png]
  blender --background --python tools/blender/carcharodon_hastalis.py -- --out DIR --render r.png --views side,top
  blender --background --python tools/blender/carcharodon_hastalis.py -- --quality

Output: Assets/Resources/Models/Species/CarcharodonHastalis.fbx
Pivot at the body centre, faces -Y, dorsal fin up (+Z). About 2.4 units long.
"""

import math
import sys
from pathlib import Path

import bpy
import bmesh
from mathutils import Vector, Matrix, noise
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_foil as nf  # noqa: E402

VOXEL = 0.013           # body remesh resolution (was 0.021: sawtooth on thin fin edges)
BODY_TRIS = 15500       # decimated to this after the fine remesh
JAW_VOXEL = 0.016
JAW_OPEN = math.radians(9)

BACK = (0.13, 0.19, 0.28)      # dark blue-slate along the spine (inferred, mako-like)
FLANK = (0.26, 0.33, 0.43)     # blue-grey flank
BELLY = (0.90, 0.91, 0.90)
FIN_TIP = (0.09, 0.12, 0.17)
GUM = (0.72, 0.43, 0.44)
THROAT = (0.26, 0.09, 0.10)
TOOTH = (0.95, 0.93, 0.86)
TOOTH_ROOT = (0.80, 0.74, 0.62)
EYE = (0.03, 0.03, 0.04)
GILL = (0.10, 0.12, 0.14)

Y_TIP, Y_PED = -1.22, 0.80     # snout tip, end of the caudal peduncle
Y_MOUTH, Y_HINGE = -1.075, -0.87   # mouth set back under a pointed snout; hinge ~14% TL (great white)


# ---------------------------------------------------------------- body profile

def _interp(table, y):
    """Monotone cubic (PCHIP) interpolation through (y, value) control points, so the
    profile stays smooth without ringing or flat steps at each control point."""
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


# Profile from great white / shortfin mako side and front photos (no body fossils of
# C. hastalis beyond teeth, vertebrae and a juvenile from Pisco): TL 2.42 units,
# max depth ~0.18 TL (TL:depth ~5.5, between the mako ~6 and the great white ~4.7),
# max width ~0.17 TL (body a little deeper than wide), conical snout, slender peduncle.
HALF_W = [(-1.22, 0.012), (-1.19, 0.040), (-1.14, 0.075), (-1.07, 0.112), (-0.98, 0.145), (-0.86, 0.172),
          (-0.70, 0.193), (-0.52, 0.205), (-0.32, 0.203), (-0.12, 0.188), (0.08, 0.160), (0.28, 0.120),
          (0.44, 0.084), (0.58, 0.058), (0.70, 0.042), (0.80, 0.036)]
HALF_H_TOP = [(-1.22, 0.012), (-1.19, 0.036), (-1.14, 0.062), (-1.07, 0.090), (-0.98, 0.118), (-0.86, 0.150),
              (-0.70, 0.185), (-0.52, 0.212), (-0.34, 0.226), (-0.14, 0.218), (0.08, 0.180), (0.28, 0.130),
              (0.44, 0.086), (0.58, 0.054), (0.70, 0.036), (0.80, 0.030)]
HALF_H_BOT = [(-1.22, 0.010), (-1.19, 0.028), (-1.14, 0.050), (-1.07, 0.078), (-0.98, 0.108), (-0.86, 0.140),
              (-0.70, 0.172), (-0.52, 0.196), (-0.34, 0.206), (-0.14, 0.198), (0.08, 0.164), (0.28, 0.118),
              (0.44, 0.078), (0.58, 0.050), (0.70, 0.034), (0.80, 0.028)]
CENTER_Z = [(-1.22, 0.030), (-1.10, 0.020), (-0.9, 0.008), (-0.4, 0.0), (0.2, 0.0), (0.8, 0.01)]


def w(y): return _interp(HALF_W, y)
def ht(y): return _interp(HALF_H_TOP, y)
def hb(y): return _interp(HALF_H_BOT, y)
def zc(y): return _interp(CENTER_Z, y)


def palate(y):
    """0 outside the mouth, 1 where the head's underside is cut flat for the upper jaw."""
    return nh.smoothstep(Y_MOUTH - 0.03, Y_MOUTH + 0.05, y) * (1.0 - nh.smoothstep(Y_HINGE - 0.04, Y_HINGE + 0.08, y))


PALATE_HB = 0.48  # fraction of the full belly depth left under the head where the jaw sits


def hb_head(y):
    """Bottom half-height of the head/body shell (shallower where the lower jaw takes over)."""
    return hb(y) * (1.0 - palate(y) * (1.0 - PALATE_HB))


def section(y, a, wf=w, top=ht, bot=hb_head, n=2.6):
    """Superellipse cross-section point at angle a (0 = +x, pi/2 = up)."""
    c, s = math.cos(a), math.sin(a)
    x = wf(y) * math.copysign(abs(c) ** (2.0 / n), c)
    hz = top(y) if s >= 0 else bot(y)
    z = zc(y) + hz * math.copysign(abs(s) ** (2.0 / n), s)
    return Vector((x, y, z))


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
    # ear clipping keeps concave outlines (the lunate tail) watertight for the voxel remesh
    bmesh.ops.triangulate(bm, faces=bm.faces, ngon_method="EAR_CLIP")
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def curve(p0, p1, bulge, steps):
    """Points from p0 to p1 (exclusive of p1) bowed sideways by `bulge` (fraction of length)."""
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    side = Vector((-d.y, d.x))
    return [tuple(p0 + d * (i / steps) + side * bulge * math.sin(i / steps * math.pi)) for i in range(steps)]


def taper(outline, root_v, tip_v, t_root, t_tip, axis=1):
    """Thickness per outline point: thick at the root, thin toward the tip (along u or v)."""
    out = []
    for p in outline:
        t = (abs(p[axis]) - root_v) / (tip_v - root_v)
        t = max(0.0, min(1.0, t))
        out.append(t_root + (t_tip - t_root) * t)
    return out


# ---------------------------------------------------------------- fins

def midline_frame(u, v):  # u = y, v = z, fin in the x = 0 plane
    return Vector((0.0, u, v)), Vector((1.0, 0.0, 0.0))


def aerofoil(pts, n_lead, t_lead, t_trail, root_v=None, tip_v=None, t_tip=None, axis=1):
    """Per-point thickness for a fin outline: the first n_lead points (the leading edge) are thick,
    the rest (the trailing edge) thin, so the remeshed fin has a rounded front and a tapered
    back; optionally thinning toward the tip along `axis` as well."""
    out = []
    for i, p in enumerate(pts):
        t = t_lead if i < n_lead else t_trail
        if root_v is not None:
            k = max(0.0, min(1.0, (abs(p[axis]) - root_v) / (tip_v - root_v)))
            t = t + (min(t, t_tip) - t) * k
        out.append(t)
    return out


def first_dorsal():
    """Tall lamnid first dorsal (~0.10 TL above the back): convex leading edge, rounded apex near
    the rear of the base, concave trailing edge ending in a short free rear tip."""
    base_z = lambda y: zc(y) + ht(y) - 0.04  # noqa: E731
    root_front, root_back = (-0.38, base_z(-0.38)), (-0.09, base_z(-0.09))
    apex = (-0.15, zc(-0.22) + ht(-0.22) + 0.225)
    notch = (-0.05, base_z(-0.05) + 0.035)
    lead = [root_front] + curve(root_front, apex, -0.07, 10)
    pts = lead + curve(apex, notch, 0.10, 8) + [notch, root_back]
    pts += curve(root_back, root_front, 0.0, 4)[1:]
    th = aerofoil(pts, len(lead), 0.054, 0.036, base_z(-0.2) + 0.03, apex[1], 0.032)
    return fin_slab(pts, th, midline_frame)


def small_fin(y0, y1, z_root, height, rake, up=True):
    """Second dorsal / anal fin: a small raked triangle on the midline."""
    s = 1 if up else -1
    a, b = (y0, z_root), (y1, z_root)
    apex = (y0 + (y1 - y0) * 0.45 + rake, z_root + s * height)
    trail = (y1 + rake * 0.6, z_root + s * height * 0.25)
    lead = [a] + curve(a, apex, -0.12 * s, 4)
    pts = lead + curve(apex, trail, 0.1 * s, 3) + [trail, b]
    th = aerofoil(pts, len(lead), 0.034, 0.028)
    return fin_slab(pts, th, midline_frame)


def caudal():
    """Lunate (crescent) tail ~0.28 TL tall: upper lobe slightly longer, both lobes falcate.
    Built as two overlapping lobe slabs (each nearly convex) so the triangulation stays clean."""
    y_root = 0.70
    top_root, bot_root = (y_root, zc(y_root) + 0.034), (y_root + 0.02, zc(y_root) - 0.032)
    up_tip, lo_tip = (1.20, 0.38), (1.12, -0.32)
    fork = (0.935, 0.012)
    mid = (y_root + 0.01, zc(y_root))

    def lobe(lead, trail, back):
        pts = lead + trail + back
        th = []
        for i, (u, v) in enumerate(pts):
            k = min(1.0, (Vector((u, v)) - Vector((y_root, 0.0))).length / 0.45)
            t0 = 0.072 if i < len(lead) else 0.058
            th.append(t0 + (0.042 - t0) * k)
        return fin_slab(pts, th, midline_frame)

    upper = lobe(curve(top_root, up_tip, -0.10, 10), curve(up_tip, fork, 0.14, 8),
                 curve(fork, mid, 0.0, 4))
    lower = lobe(curve(lo_tip, bot_root, -0.09, 9), curve(bot_root, mid, 0.0, 2) + curve(mid, fork, 0.0, 4),
                 curve(fork, lo_tip, 0.14, 7))
    me = bpy.data.meshes.new("_lobe")
    lower.to_mesh(me)
    upper.from_mesh(me)
    bpy.data.meshes.remove(me)
    lower.free()
    return upper


def pectoral(sign):
    """Long falcate pectoral (~0.17 TL) drooping ~25 deg, tip swept back, aerofoil section."""
    droop, sweep = math.radians(22), 0.50
    y_front, y_back = -0.56, -0.37

    def frame(u, v):
        y = u + v * sweep
        z_root = zc(u) - hb(u) * 0.50
        x = sign * (w(u) * 0.80 + v * math.cos(droop))
        z = z_root - v * math.sin(droop) - 0.10 * v * v
        n = Vector((sign * math.sin(droop), 0.0, math.cos(droop)))
        return Vector((x, y, z)), n
    root_a, root_b = (y_front, 0.0), (y_back, 0.0)
    tip = (y_front + 0.13, 0.47)
    lead = [root_a] + curve(root_a, tip, 0.10, 10)
    pts = lead + curve(tip, root_b, -0.04, 9) + [root_b]
    th = aerofoil(pts, len(lead), 0.058, 0.036, 0.0, 0.47, 0.030)
    return fin_slab(pts, th, frame)


def pectoral_foil(sign):
    """The same falcate pectoral as a smooth aerofoil loft (nh_foil), added after the body fuse:
    the voxel remesh left a sawtooth on its thin trailing edge. Root sunk into the flank."""
    droop = math.radians(24)
    y0 = -0.56
    o = Vector((sign * w(y0) * 0.62, y0, zc(y0) - hb(y0) * 0.50))
    span = Vector((sign * math.cos(droop), 0.0, -math.sin(droop)))
    L = 0.50
    st = []
    n = 12
    for i in range(n + 1):
        s = i / n
        le = 0.365 * s - 0.035 * math.sin(math.pi * s)                 # convex leading edge, swept
        te = 0.19 + (0.365 - 0.19) * s + 0.025 * math.sin(math.pi * s)  # falcate trailing edge
        c = (te - le) * math.sqrt(max(0.0, 1.0 - s ** 5))               # rounded tip
        st.append((L * s, le, le + max(c, 0.004)))
    return nf.foil(o, (0, 1, 0), span, st, 0.05, rows=18, nc=10)


def pelvic(sign):
    droop = math.radians(35)

    def frame(u, v):
        x = sign * (w(u) * 0.35 + v * math.cos(droop))
        z = zc(u) - hb(u) * 0.85 - v * math.sin(droop)
        return Vector((x, u + v * 0.35, z)), Vector((sign * math.sin(droop), 0.0, math.cos(droop)))
    pts = [(0.22, 0.0), (0.24, 0.07), (0.30, 0.13), (0.37, 0.05), (0.36, 0.0)]
    return fin_slab(pts, [0.044, 0.040, 0.032, 0.032, 0.036], frame)


def keel(sign):
    """Lateral keel on the caudal peduncle (a horizontal ridge)."""
    def frame(u, v):
        return Vector((sign * (w(u) * 0.85 + v), u, zc(u))), Vector((0.0, 0.0, 1.0))
    pts = [(0.56, 0.0), (0.64, 0.018), (0.74, 0.030), (0.84, 0.020), (0.90, 0.0)]
    return fin_slab(pts, [0.032, 0.034, 0.036, 0.034, 0.030], frame)


# ---------------------------------------------------------------- lower jaw

def jaw_top(y):
    """z of the palate / jaw line (bottom of the head shell over the mouth)."""
    return zc(y) - hb_head(y)


RIM_FRONT, RIM_BACK = Y_MOUTH + 0.035, Y_HINGE + 0.07  # tooth row from the front of the U to the corners


def _u_sin(y, front):
    """sin(phi) of the U-shaped jaw outline at y (0 at the front of the U, 1 at the sides)."""
    t = max(0.0, min(1.0, (y - front) / (RIM_BACK - front)))
    c = 1.0 - t ** (1.0 / 1.15)
    return math.sqrt(max(0.0, 1.0 - c * c))


def lower_jaw_point(y, a):
    """U-shaped chin: rounded in plan, a raised lip along the tooth row and a sunken mouth floor."""
    c, s = math.cos(a), math.sin(a)
    n = 2.2
    back = nh.smoothstep(Y_HINGE - 0.2, Y_HINGE + 0.06, y)
    half_w = w(y) * 0.97 * _u_sin(y, RIM_FRONT - 0.03) ** 0.5 * (1.0 - 0.2 * back) + 0.004
    x = half_w * math.copysign(abs(c) ** (2.0 / n), c)
    top = jaw_top(y) + 0.012
    depth = zc(y) - hb(y) * (1.0 - 0.12 * back) - 0.004
    mid = (top + depth) * 0.5
    half = (top - depth) * 0.5
    z = mid + half * math.copysign(abs(s) ** (2.0 / n), s)
    if s > 0:  # mouth floor sinks between the lips
        z -= 0.025 * max(0.0, 1.0 - (abs(x) / max(half_w * 0.72, 1e-4)) ** 2) * (1.0 - back)
    return Vector((x, y, z))


HINGE = None  # set in build(): (y, z) the lower jaw rotates about


def jaw_open_matrix():
    hy, hz = HINGE
    return (Matrix.Translation(Vector((0, hy, hz))) @ Matrix.Rotation(JAW_OPEN, 4, "X")
            @ Matrix.Translation(Vector((0, -hy, -hz))))


# ---------------------------------------------------------------- surface detail

GILL_YS = [-0.775, -0.73, -0.685, -0.64, -0.595]


def gill_amount(p):
    """0..1 groove strength for the five gill slits on the flank."""
    y, z = p.y, p.z
    if abs(p.x) < w(y) * 0.55:
        return 0.0
    rel = (z - zc(y)) / max(hb(y), 1e-3)
    if not -0.75 < rel < 0.45:
        return 0.0
    best = 0.0
    for k, gy in enumerate(GILL_YS):
        # slits curve back toward the bottom and get slightly shorter toward the rear
        lo = -0.75 + k * 0.03
        if rel < lo:
            continue
        cy = gy + 0.03 * (rel - 0.45) ** 2
        d = abs(y - cy)
        ends = nh.smoothstep(lo, lo + 0.12, rel) * (1.0 - nh.smoothstep(0.3, 0.45, rel))
        best = max(best, (1.0 - nh.smoothstep(0.004, 0.013, d)) * ends)
    return best


def boundary_z(y, x):
    """Counter-shading line: a little below the flank midline, wavy and slightly blotchy."""
    wav = noise.noise(Vector((y * 3.2, 0.0, 1.3))) * 0.035 + noise.noise(Vector((y * 9.0, x * 4.0, 7.7))) * 0.012
    return zc(y) - hb(y) * 0.18 + wav


def fin_distance(p):
    """How far a point sits outside the body envelope (0 on the body)."""
    y = max(min(p.y, Y_PED), Y_TIP)
    ww, hz = max(w(y), 1e-3), max(ht(y) if p.z >= zc(y) else hb(y), 1e-3)
    r = math.sqrt((p.x / ww) ** 2 + ((p.z - zc(y)) / hz) ** 2)
    extra = max(0.0, p.y - Y_PED) * 1.2
    return max(0.0, r - 1.0) * min(ww, hz) + extra


def body_color(p, n):
    y = p.y
    bz = boundary_z(y, p.x)
    belly = 1.0 - nh.smoothstep(bz - 0.012, bz + 0.012, p.z)
    belly *= 1.0 - nh.smoothstep(Y_PED - 0.12, Y_PED, y)  # tail and caudal fin stay grey
    # paired fins (pectorals, pelvics): grey on top, white underneath
    if abs(p.x) > w(max(min(y, Y_PED), Y_TIP)) * 1.02 and -0.65 < y < 0.5 and fin_distance(p) > 0.02:
        belly = nh.smoothstep(0.1, -0.25, n.z) if y < 0.0 else nh.smoothstep(-0.35, -0.75, n.z)
    up = nh.smoothstep(zc(y), zc(y) + ht(y) + 0.1, p.z)
    grey = nh.lerp(FLANK, BACK, up)
    mott = noise.noise(p * 6.0) * 0.5 + 0.5
    grey = nh.lerp(grey, (grey[0] * 0.82, grey[1] * 0.85, grey[2] * 0.88), mott * 0.5)
    col = nh.lerp(grey, BELLY, belly)
    # darker fin tips and trailing edges
    fd = fin_distance(p)
    col = nh.lerp(col, FIN_TIP, nh.smoothstep(0.22, 0.48, fd) * (0.85 if belly < 0.5 else 0.6))
    # lateral line: a thin pale streak along the flank
    if Y_HINGE < y < 0.70 and abs(p.x) > w(y) * 0.6:
        lz = zc(y) + ht(y) * 0.22 - 0.05 * (y + 0.6) ** 2
        line = 1.0 - nh.smoothstep(0.003, 0.010, abs(p.z - lz))
        col = nh.lerp(col, (0.52, 0.56, 0.60), line * 0.6)
    # gill slits
    g = gill_amount(p)
    col = nh.lerp(col, GILL, g * 0.32)
    # roof of the mouth: gums along the tooth row, dark further in
    if palate(y) > 0.2 and n.z < -0.2 and p.z < jaw_top(y) + 0.04:
        inner = 1.0 - nh.smoothstep(0.62, 0.9, abs(p.x) / max(w(y), 1e-3))
        mouth = nh.lerp(GUM, THROAT, inner * 0.8)
        col = nh.lerp(col, mouth, nh.smoothstep(-0.2, -0.6, n.z) * palate(y))
    # a hint of the ampullae dots on the snout underside
    if y < -1.02 and belly > 0.5:
        dots = noise.noise(p * 40.0)
        col = nh.lerp(col, (0.70, 0.71, 0.72), nh.smoothstep(0.45, 0.6, dots) * 0.5)
    return col


def jaw_color(p, n):
    """Lower jaw, painted in its open pose: skin outside, gums on the lip, dark mouth floor."""
    col = body_color(p, n)
    if n.z > 0.2:
        q = jaw_open_matrix().inverted() @ p      # back to the closed pose to measure the lip
        half_w = max(w(q.y) * 0.97 * _u_sin(q.y, RIM_FRONT - 0.03) ** 0.5, 1e-3)
        inner = 1.0 - nh.smoothstep(0.55, 0.85, abs(q.x) / half_w)
        mouth = nh.lerp(GUM, THROAT, inner * 0.85)
        col = nh.lerp(col, mouth, nh.smoothstep(0.2, 0.55, n.z))
    return col


def skin_detail(bm, with_gills=True):
    """Fine dermal-denticle grain, subtle myomere bulges and gill-slit grooves."""
    bm.normal_update()
    for v in bm.verts:
        p = v.co
        d = noise.noise(p * 55.0) * 0.0012 + noise.noise(p * 23.0 + Vector((3, 1, 2))) * 0.0014
        if with_gills:
            d -= gill_amount(p) * 0.009
        d *= 1.0 - nh.smoothstep(0.005, 0.03, fin_distance(p))  # no grain on the thin fins (edge jitter)
        v.co = p + v.normal * d


# ---------------------------------------------------------------- teeth

def tooth(base, down, side, out, height, width, thick, curve_back=0.0, serrated=False):
    """Triangular blade (smooth-edged unless serrated). base: root centre; down: tip direction; side: along the jaw."""
    bm = bmesh.new()
    serr = 4
    outline = []
    # left edge up to tip, then right edge back down; small zigzag serrations
    for i in range(serr + 1):
        t = i / serr
        wv = (1.0 - t) * width * 0.5
        zig = (0.06 * width) * (1 if i % 2 else -1) * (1.0 - t) if serrated and 0 < i < serr else 0.0
        outline.append((-wv - zig, t * height))
    for i in range(serr - 1, -1, -1):
        t = i / serr
        wv = (1.0 - t) * width * 0.5
        zig = (0.06 * width) * (1 if i % 2 else -1) * (1.0 - t) if serrated and 0 < i < serr else 0.0
        outline.append((wv + zig, t * height))
    front, back = [], []
    for sx, h in outline:
        t = h / height
        p = base + side * sx + down * h + out * (curve_back * t * t * height)
        tt = thick * (1.0 - 0.75 * t)
        front.append(bm.verts.new(p + out * tt * 0.5))
        back.append(bm.verts.new(p - out * tt * 0.5))
    bm.faces.new(front)
    bm.faces.new(list(reversed(back)))
    m = len(outline)
    for i in range(m):
        j = (i + 1) % m
        bm.faces.new([front[i], back[i], back[j], front[j]])
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def tooth_color(base, down, height):
    def fn(co, n):
        t = max(0.0, min(1.0, (co - base).dot(down) / height))
        return nh.lerp(TOOTH_ROOT, TOOTH, nh.smoothstep(0.0, 0.35, t))
    return fn


def rim_points(count, inset, z_of, open_m=None):
    """Points along the U-shaped jaw rim (front to back on both sides) with tangent/outward dirs."""
    pts = []
    for i in range(count):
        s = -1.0 + 2.0 * (i + 0.5) / count            # -1 .. 1 (left .. right)
        phi = s * math.pi / 2
        y = RIM_FRONT + (RIM_BACK - RIM_FRONT) * (1.0 - math.cos(phi)) ** 1.15
        x = math.copysign(w(y) * inset * abs(math.sin(phi)) ** 0.75, s)
        p = Vector((x, y, z_of(y)))
        pts.append((p, s))
    out = []
    for k, (p, s) in enumerate(pts):
        a = pts[max(k - 1, 0)][0]
        b = pts[min(k + 1, len(pts) - 1)][0]
        tang = (b - a).normalized()
        outward = Vector((p.x, p.y - (Y_MOUTH + 0.25), 0.0))
        outward = (outward - tang * outward.dot(tang)).normalized()
        if open_m is not None:
            p = open_m @ p
            tang = (open_m.to_3x3() @ tang).normalized()
            outward = (open_m.to_3x3() @ outward).normalized()
        out.append((p, tang, outward, s))
    return out


def add_teeth(mb, upper):
    open_m = None if upper else jaw_open_matrix()
    if upper:
        z_of = lambda y: jaw_top(y) + 0.006  # noqa: E731
        down = Vector((0, 0, -1))
    else:
        z_of = lambda y: jaw_top(y) - 0.022  # noqa: E731  (on the lip, below the closed jaw line)
        down = Vector((0, 0, 1))
    n_teeth = 20 if upper else 18
    rows = ((0.86, 1.0, 0.0), (0.74, 0.62, 0.55)) if upper else ((0.80, 0.9, 0.0), (0.68, 0.6, 0.55))
    for row, (inset, scale, tilt) in enumerate(rows):
        for p, tang, outward, s in rim_points(n_teeth - row * 4, inset, z_of, open_m):
            if abs(s) > 0.9:  # the last ones would poke out past the mouth corners
                continue
            front = 1.0 - abs(s)
            h = (0.017 + 0.019 * front ** 1.5) * scale
            wdt = h * (0.95 if upper else 0.62)   # broad flat uppers, narrower lowers
            d = down if open_m is None else (open_m.to_3x3() @ down).normalized()
            # second row folds inward (backward into the mouth)
            d = (d * math.cos(tilt) - outward * math.sin(tilt)).normalized()
            base = p - d * h * 0.18
            # upper teeth rake slightly outward, lower teeth stand more upright and inward
            mb.add(tooth(base, d, tang, outward, h, wdt, h * 0.16, curve_back=-0.08 if upper else 0.05),
                   tooth_color(base, d, h), smooth=False)


# ---------------------------------------------------------------- build

def build_body():
    parts = nh.MeshBuilder()
    grey = (0.5, 0.5, 0.5)  # everything is repainted after fusing
    parts.add(loft(Y_TIP, Y_PED + 0.12, 96, 56, lambda y, a: section(y, a)), grey)
    parts.add(first_dorsal(), grey)
    parts.add(small_fin(0.50, 0.57, zc(0.53) + ht(0.53) - 0.02, 0.050, 0.03), grey)
    parts.add(small_fin(0.53, 0.60, zc(0.56) - hb(0.56) + 0.02, 0.048, 0.03, up=False), grey)
    parts.add(caudal(), grey)
    for sg in (-1, 1):
        parts.add(pelvic(sg), grey)
        parts.add(keel(sg), grey)
    # finer remesh then decimate: the thin fin trailing edges no longer come out sawtoothed
    fused = parts.fuse(voxel=VOXEL, smooth=7, smooth_factor=0.5, max_tris=BODY_TRIS)
    skin_detail(fused)
    return fused


def build_lower_jaw():
    parts = nh.MeshBuilder()
    parts.add(loft(RIM_FRONT - 0.03, Y_HINGE + 0.06, 44, 48, lower_jaw_point), (0.5, 0.5, 0.5))
    fused = parts.fuse(voxel=JAW_VOXEL, smooth=4, smooth_factor=0.5)
    skin_detail(fused, with_gills=False)
    nh.transform(fused, jaw_open_matrix())
    fused.normal_update()
    return fused


def eye(sign):
    y = -1.02                      # ~8% TL back, over the front of the mouth
    z = zc(y) + ht(y) * 0.28
    bm = nh.ellipsoid((0, 0, 0), (0.016, 0.021, 0.018), subdivisions=2)
    # place on the flank surface (pushed slightly in so it sits in a socket)
    x = sign * (w(y) * 0.93)
    nh.transform(bm, Matrix.Translation(Vector((x, y, z))))
    return bm


def build():
    global HINGE
    HINGE = (Y_HINGE + 0.04, jaw_top(Y_HINGE) - 0.02)
    mb = nh.MeshBuilder()

    body = build_body()
    mb.add(body, body_color)
    jaw = build_lower_jaw()
    mb.add(jaw, jaw_color)

    add_teeth(mb, upper=True)
    add_teeth(mb, upper=False)

    for sg in (-1, 1):
        mb.add(eye(sg), EYE)
        mb.add(pectoral_foil(sg), body_color)

    obj = mb.to_object("CarcharodonHastalis", roughness=0.45)
    return obj


def closeup(obj, path, cam_loc, target, lens=55):
    scene = bpy.context.scene
    cam = scene.camera
    cam.data.lens = lens
    cam.location = Vector(cam_loc)
    cam.rotation_euler = (Vector(target) - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if "--views" in argv:  # model-iterate renders: named views, --out/--quality via nh.export_fbx
        nh.run(build, "CarcharodonHastalis", background=(0.05, 0.18, 0.24))
        return
    bpy.ops.wm.read_factory_settings(use_empty=True)
    obj = build()
    nh.export_fbx(obj, "CarcharodonHastalis")
    if "--render" in argv:
        out = Path(argv[argv.index("--render") + 1])
        nh.render_preview(obj, out, views=((35, 25), (90, 4), (30, 62)), background=(0.05, 0.18, 0.24))
        closeup(obj, out.with_name(f"{out.stem}_head.png"), (0.9, -1.9, 0.15), (0.0, -0.95, -0.05), lens=50)
        closeup(obj, out.with_name(f"{out.stem}_mouth.png"), (0.5, -1.9, -0.20), (0.0, -1.0, -0.1), lens=60)


if __name__ == "__main__":
    main()
