"""
Procedural Schistocerca gregaria (desert locust, mature gregarious adult) for map colonies: at
rest on the ground (DesertLocust: the map shows it so, hopping now and then) and in flight
(--flight: DesertLocustFlight, swapped in when it takes off to fly to another tile).

A large grasshopper, 6-8 cm long; swarming adults turn bright lemon yellow when mature, mottled
here and there with a deeper yellow-brown.
  - Head: blunt and vertical-faced (hypognathous) under a rounded vertex, with big oval brown
    compound eyes banded with dark vertical stripes, three small ocelli, short thread-like
    antennae of many segments (about as long as head and pronotum together) and the mouthparts
    below: clypeus, labrum, dark-tipped mandibles and the little palps.
  - Pronotum: a saddle reaching back over the thorax, its back narrow in the front half (the
    prozona, crossed by three sulci that notch the low median keel) and widening behind into a
    rounded hind margin; the lateral lobes hang down the sides. Between the front legs the
    prosternal peg of the Cyrtacanthacridinae.
  - Abdomen: long, cylindrical, tapering, ringed by the overlapping hind margins of its tergites,
    with a pleural fold low on the flanks; small cerci at the tip.
  - Legs: front and middle legs tucked up; the big jumping hind legs trail folded along the
    abdomen, the femur deep at the base and tapering to the knee, its outer face carved with the
    herringbone (chevron) ridges of the jumping muscle, the slender tibia below it with two rows
    of black-tipped spines, the tarsus trailing.
  - Wings: the forewings (tegmina) long, narrow and leathery, opaque light brown speckled with
    dark brown spots, finely net-veined (nh_venation "tegmen"); behind them the broad clear
    fan-shaped hindwings that do most of the work, faintly tinted and drawn see-through by the
    map shader (WING_ALPHA), with fine grey radiating veins and uneven crossveins ("fan").
At rest: standing on its front and middle legs, the hind legs cocked for the jump (femur raised
behind, tibia folded down to the ground), the tegmina folded back over the abdomen like a roof
and reaching past its tip, the hindwings folded away under them. In flight: front and middle
legs tucked up, hind legs trailing, all four wings spread.
Faces -Y; at rest the pivot is on the ground (feet at z = 0), in flight at the body centre.

Usage:
  blender --background --python tools/blender/schistocerca_gregaria.py -- [--flight] [--quality] [--render out.png]

Output: Assets/Resources/Models/Species/DesertLocust.fbx (DesertLocustFlight.fbx with --flight)
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_jur_kit as kit  # noqa: E402
import nh_b3_insects_living_kit as ik  # noqa: E402
import bmesh  # noqa: E402
from mathutils import Matrix, Vector, noise  # noqa: E402

YELLOW = (0.93, 0.78, 0.13)        # mature gregarious lemon yellow
YELLOW_DEEP = (0.74, 0.54, 0.10)   # the darker yellow-brown mottling
CREAM = (0.95, 0.88, 0.52)         # paler underside
SUTURE = (0.50, 0.34, 0.08)
BROWN = (0.36, 0.22, 0.08)
DARK = (0.10, 0.06, 0.03)
EYE_BROWN = (0.50, 0.33, 0.15)
EYE_STRIPE = (0.17, 0.10, 0.05)
TEGMEN = (0.66, 0.54, 0.32)
TEGMEN_PALE = (0.80, 0.70, 0.46)
SPOT = (0.26, 0.16, 0.07)
TEG_VEIN = (0.44, 0.33, 0.18)
HIND = (0.90, 0.90, 0.84)
HIND_BASE = (0.90, 0.84, 0.56)
HIND_VEIN = (0.44, 0.42, 0.37)

HEAD_C = Vector((0.0, -0.414, 0.000))
HEAD_R = (0.056, 0.050, 0.080)


# ---------------------------------------------------------------- helpers

def fbm(p, octaves=3):
    total, amp, norm = 0.0, 1.0, 0.0
    for k in range(octaves):
        total += amp * noise.noise(p * (2.1 ** k))
        norm += amp
        amp *= 0.5
    return total / norm


def key(co):
    return (round(co.x, 5), round(co.y, 5), round(co.z, 5))


def lit(c, n, gloss=0.22, under=0.38, power=12):
    """Darker underneath and a baked highlight (the map shader is diffuse only)."""
    c = nh.lerp(c, ik.darker(c, 0.55), max(0.0, -n.z) * under)
    return nh.lerp(c, nh.lerp(c, (1.0, 1.0, 0.95), 0.7), max(0.0, n.dot(ik.LIGHT_DIR)) ** power * gloss)


def surface(P, us, nv, pole0=False, pole1=False):
    """A tube-like surface through P(u, v) -> Vector: u over `us` (along), v 0..1 around (closed).
    Ends either close in a pole (P's ring has collapsed there) or are capped. Returns the bmesh
    and {position key: (u, v)} for painting."""
    bm = bmesh.new()
    uvm = {}
    rows = []
    for i, u in enumerate(us):
        if (i == 0 and pole0) or (i == len(us) - 1 and pole1):
            vt = bm.verts.new(P(u, 0.0))
            uvm[key(vt.co)] = (u, 0.0)
            rows.append([vt])
            continue
        row = []
        for j in range(nv):
            vt = bm.verts.new(P(u, j / nv))
            uvm[key(vt.co)] = (u, j / nv)
            row.append(vt)
        rows.append(row)
    for a, b in zip(rows, rows[1:]):
        n = max(len(a), len(b))
        for k in range(n):
            k2 = (k + 1) % n
            if len(a) == 1:
                bm.faces.new([a[0], b[k], b[k2]])
            elif len(b) == 1:
                bm.faces.new([a[k], a[k2], b[0]])
            else:
                bm.faces.new([a[k], a[k2], b[k2], b[k]])
    if not pole0:
        bm.faces.new(list(reversed(rows[0])))
    if not pole1:
        bm.faces.new(rows[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm, uvm


def thick_sheet(P, nu, nt, th):
    """A thin shell over P(u, t) -> (point, outward normal), u, t in 0..1, `th` thick, with
    rims round its edge. Returns the bmesh and {key: (u, t, outer?)}."""
    bm = bmesh.new()
    uvm = {}
    outer, inner = [], []
    for i in range(nu + 1):
        ro, ri = [], []
        for j in range(nt + 1):
            u, t = i / nu, j / nt
            p, n = P(u, t)
            a = bm.verts.new(p)
            b = bm.verts.new(p - n * th)
            uvm[key(a.co)] = (u, t, True)
            uvm[key(b.co)] = (u, t, False)
            ro.append(a)
            ri.append(b)
        outer.append(ro)
        inner.append(ri)
    for i in range(nu):
        for j in range(nt):
            bm.faces.new([outer[i][j], outer[i + 1][j], outer[i + 1][j + 1], outer[i][j + 1]])
            bm.faces.new([inner[i][j + 1], inner[i + 1][j + 1], inner[i + 1][j], inner[i][j]])
    edge = [(i, 0) for i in range(nu + 1)] + [(nu, j) for j in range(1, nt + 1)] + \
           [(i, nt) for i in range(nu - 1, -1, -1)] + [(0, j) for j in range(nt - 1, 0, -1)]
    for (i, j), (k, m) in zip(edge, edge[1:] + edge[:1]):
        bm.faces.new([outer[i][j], inner[i][j], inner[k][m], outer[k][m]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm, uvm


def interp(rows, x):
    """Linear interpolation in a dense [(x, a, b, ...)] table."""
    if x <= rows[0][0]:
        return rows[0][1:]
    for r0, r1 in zip(rows, rows[1:]):
        if r1[0] >= x:
            t = (x - r0[0]) / max(r1[0] - r0[0], 1e-9)
            return tuple(a + (b - a) * t for a, b in zip(r0[1:], r1[1:]))
    return rows[-1][1:]


def smooth_table(ctrl, steps=6):
    return kit.catmull([tuple(c) for c in ctrl], steps)


def frame(d, hint=Vector((0, 0, 1))):
    d = d.normalized()
    side = d.cross(hint)
    side = side.normalized() if side.length > 1e-5 else Vector((1, 0, 0))
    up = side.cross(d).normalized()
    return d, side, up


def cone_col(base, tip, c0, c1, start=0.45):
    axis = Vector(tip) - Vector(base)
    ll = axis.length_squared

    def fn(co, n):
        t = (Vector(co) - Vector(base)).dot(axis) / ll
        return nh.lerp(c0, c1, nh.smoothstep(start, 0.9, t))
    return fn


# ---------------------------------------------------------------- body

AB0, SEG, NSEG = -0.035, 0.054, 10      # abdomen start, segment length, segments

BODY = smooth_table([
    (-0.410, 0.000, 0.000, 0.000),
    (-0.400, 0.000, 0.026, 0.030),
    (-0.360, 0.002, 0.040, 0.046),
    (-0.300, 0.004, 0.045, 0.052),
    (-0.220, 0.006, 0.050, 0.058),
    (-0.140, 0.006, 0.056, 0.062),
    (-0.070, 0.002, 0.054, 0.060),
    (0.000, -0.004, 0.047, 0.053),
    (0.120, -0.010, 0.045, 0.049),
    (0.260, -0.016, 0.041, 0.044),
    (0.380, -0.018, 0.034, 0.036),
    (0.460, -0.015, 0.025, 0.026),
    (0.500, -0.010, 0.014, 0.016),
    (0.516, -0.008, 0.000, 0.000),
])


def seg_phase(y):
    return (y - AB0) / SEG


def body_P(u, v):
    y = u
    zc, hw, hh = interp(BODY, y)
    a = v * math.tau
    ca, sa = math.cos(a), math.sin(a)
    k = 1.0
    if y > AB0 + 0.01:
        p = seg_phase(y) % 1.0
        k *= 0.955 + 0.045 * nh.smoothstep(0.0, 0.85, p)          # tergites overlapping backwards
        k *= 1.0 - 0.035 * math.exp(-((math.asin(max(-1, min(1, sa))) + 0.40) / 0.22) ** 2)  # pleural fold
    zs = hh * (0.86 if sa < 0 else 1.0)                                   # flatter sternites
    return Vector((ca * hw * k, y, zc + sa * zs * k))


def body_col(uvm):
    def fn(co, n):
        y, v = uvm.get(key(co), (co.y, 0.25))
        sa = math.sin(v * math.tau)
        f = fbm(co * 22.0 + Vector((1.3, 0.2, 4.1)))
        c = nh.lerp(YELLOW, YELLOW_DEEP, max(0.0, f) * 1.1)
        c = nh.lerp(c, CREAM, nh.smoothstep(-0.25, -0.85, sa) * 0.7)
        if y > AB0 + 0.01:
            p = seg_phase(y) % 1.0
            c = nh.lerp(c, SUTURE, nh.smoothstep(0.80, 1.0, p) * 0.35 + (1.0 - nh.smoothstep(0.0, 0.12, p)) * 0.45)
            if abs(math.asin(max(-1, min(1, sa))) + 0.40) < 0.12:
                c = nh.lerp(c, SUTURE, 0.35)                                  # the pleural fold
            if 0.25 < p < 0.42 and -0.15 < sa < 0.10 and y < 0.42:
                c = nh.lerp(c, DARK, 0.55)                                    # spiracle
        else:
            for ys in (-0.150, -0.085):                                       # thoracic sutures
                if abs(co.y - ys - 0.02 * sa) < 0.006 and sa < 0.4:
                    c = nh.lerp(c, SUTURE, 0.55)
        return lit(c, n)
    return fn


def build_body(mb):
    ys = [-0.410 + 0.010 * i for i in range(38)]                 # thorax, coarser
    ys += [-0.030 + 0.0072 * i for i in range(1, 76)]            # abdomen: ~7 rings per segment
    ys = [y for y in ys if y < 0.512] + [0.516]
    bm, uvm = surface(body_P, ys, 24, pole0=True, pole1=True)
    mb.add(bm, body_col(uvm))
    # cerci and the male's upturned subgenital plate
    for s in (-1, 1):
        a = Vector((s * 0.010, 0.500, -0.004))
        mb.add(nh.tube([a, a + Vector((s * 0.010, 0.022, 0.004))], [0.0045, 0.0015], sides=5), YELLOW_DEEP)
    mb.add(nh.uv_ellipsoid((0, 0.505, -0.016), (0.010, 0.016, 0.008), 8, 5), YELLOW_DEEP)
    # prosternal peg between the front legs
    a = Vector((0, -0.322, -0.040))
    mb.add(nh.tube([a, a + Vector((0, 0.004, -0.026))], [0.007, 0.002], sides=6), lambda co, n: lit(YELLOW, n))


# ---------------------------------------------------------------- pronotum

def pronotum_shape(u, t):
    """u 0 front margin .. 1 hind margin, t 0 left lobe .. 1 right lobe."""
    a = (t * 2 - 1) * 2.05
    sa, ca = math.sin(a), math.cos(a)
    # hind margin rounded: the middle reaches furthest back; the lobes' hind corners are cut away
    y_f = -0.376 + 0.010 * (a / 2.05) ** 2
    y_b = -0.165 - 0.030 * abs(a / 2.05) - 0.030 * (a / 2.05) ** 2
    y = y_f + (y_b - y_f) * u
    W = 0.056 + 0.016 * nh.smoothstep(0.40, 1.0, u) - 0.004 * math.sin(math.pi * min(1.0, u / 0.6))
    H = 0.060 + 0.014 * nh.smoothstep(0.40, 1.0, u) - 0.006 * math.sin(math.pi * min(1.0, u / 0.6))  # saddle
    zc = 0.008 + 0.004 * u
    r = 1.0
    r += 0.10 * math.exp(-(a / 0.075) ** 2) * (1.0 - 0.6 * nh.smoothstep(0.55, 1.0, u))           # median keel
    for us, d in ((0.20, 0.030), (0.36, 0.035), (0.56, 0.06)):                                       # sulci
        r -= d * math.exp(-((u - us) / 0.022) ** 2) * (0.4 + 0.6 * math.exp(-(a / 0.9) ** 2))
    r += 0.020 * math.exp(-(abs(a) - 1.15) ** 2 / 0.02) * nh.smoothstep(0.5, 1.0, u)                 # lateral shoulders
    pw = 2.0 / 3.0
    x = math.copysign(abs(sa) ** pw, sa) * W * r
    z = zc + math.copysign(abs(ca) ** pw, ca) * H * r
    return Vector((x, y, z))


def pronotum_P(u, t):
    e = 1e-3
    p = pronotum_shape(u, t)
    du = pronotum_shape(min(1, u + e), t) - pronotum_shape(max(0, u - e), t)
    dt = pronotum_shape(u, min(1, t + e)) - pronotum_shape(u, max(0, t - e))
    n = dt.cross(du).normalized()
    if n.dot(Vector((p.x, 0, p.z - 0.01))) < 0:
        n = -n
    return p, n


def build_pronotum(mb):
    bm, uvm = thick_sheet(pronotum_P, 24, 30, 0.004)

    def col(co, n):
        u, t, out = uvm.get(key(co), (0.5, 0.5, True))
        a = (t * 2 - 1) * 2.05
        f = fbm(co * 20.0 + Vector((7.1, 3.3, 0.4)))
        c = nh.lerp(YELLOW, YELLOW_DEEP, max(0.0, f) * 1.2)
        for us in (0.20, 0.36, 0.56):
            c = nh.lerp(c, SUTURE, math.exp(-((u - us) / 0.025) ** 2) * 0.55)
        c = nh.lerp(c, CREAM, math.exp(-(a / 0.08) ** 2) * 0.5)              # pale keel
        c = nh.lerp(c, SUTURE, nh.smoothstep(1.75, 2.05, abs(a)) * 0.35)      # lobe margins
        c = nh.lerp(c, SUTURE, nh.smoothstep(0.93, 1.0, u) * 0.3)             # hind margin
        if not out:
            c = ik.darker(c, 0.6)
        return lit(c, n, gloss=0.28)
    mb.add(bm, col)


def antenna(mb, pts, r0, r1, col, segs=26, sides=6):
    """Filiform antenna: one smooth tapering thread through pts, each of its `segs` segments a
    slight swelling with a fine constriction at the joint (not a string of beads)."""
    path = [Vector(p) for p in kit.catmull([tuple(p) for p in pts], 8)]
    cum = [0.0]
    for a, b in zip(path, path[1:]):
        cum.append(cum[-1] + (b - a).length)
    L = cum[-1]

    def at(t):
        d = t * L
        for i in range(len(cum) - 1):
            if cum[i + 1] >= d:
                k = 0 if cum[i + 1] == cum[i] else (d - cum[i]) / (cum[i + 1] - cum[i])
                return path[i].lerp(path[i + 1], k)
        return path[-1]
    P, R = [], []
    n = segs * 3
    for i in range(n + 1):
        t = i / n
        ph = (i % 3) / 3.0
        r = r0 + (r1 - r0) * t
        if t < 0.06:
            r *= 1.35                                     # scape and pedicel
        r *= 0.86 if ph == 0 else 1.0
        P.append(at(t))
        R.append(r)
    R[-1] = r1 * 0.5
    mb.add(nh.tube(P, R, sides=sides), col)


# ---------------------------------------------------------------- head

def head_P(u, v):
    phi, th = u * math.pi, v * math.tau
    nx, ny, nz = math.sin(phi) * math.cos(th), math.sin(phi) * math.sin(th), math.cos(phi)
    rx, ry, rz = HEAD_R
    x = nx * rx * (1.0 - 0.30 * nh.smoothstep(0.0, 0.9, -nz))           # narrowing to the mouth
    fy = -abs(ny) ** (2.0 / 3.4) if ny < 0 else ny                       # flat vertical face
    y = fy * ry + 0.006 * max(0.0, -nz) + 0.010 * max(0.0, nz) ** 2     # face slightly retreating below
    z = nz * rz
    if ny < 0:                                                           # frontal costa: a low median ridge
        y -= 0.0035 * math.exp(-(x / 0.008) ** 2) * nh.smoothstep(0.7, -0.2, nz) * nh.smoothstep(-0.7, -0.2, nz)
    return HEAD_C + Vector((x, y, z))


def build_head(mb):
    us = [i / 22 for i in range(23)]
    bm, uvm = surface(head_P, us, 32, pole0=True, pole1=True)

    def col(co, n):
        f = fbm(co * 24.0 + Vector((2.0, 5.0, 1.0)))
        c = nh.lerp(YELLOW, YELLOW_DEEP, max(0.0, f) * 1.0)
        d = co - HEAD_C
        if d.y < -0.02:
            c = nh.lerp(c, CREAM, 0.30)                                      # paler face
            if 0.006 < abs(d.x) < 0.013 and -0.05 < d.z < 0.03:
                c = nh.lerp(c, SUTURE, 0.45)                                 # edges of the frontal costa
        if abs(abs(d.x) - 0.038) < 0.007 and d.z < -0.018 and d.y < 0.0:
            c = nh.lerp(c, SUTURE, 0.5)                                      # subocular furrow
        if d.z > 0.05:
            c = nh.lerp(c, YELLOW_DEEP, 0.25)                                # vertex
        return lit(c, n, gloss=0.3)
    mb.add(bm, col)
    # compound eyes: big ovals with dark vertical stripes
    for s in (-1, 1):
        ec = HEAD_C + Vector((s * 0.047, -0.006, 0.024))
        er = (0.018, 0.031, 0.045)

        def eye_col(co, n, ec=ec, er=er):
            d = co - ec
            band = math.sin((d.y / er[1]) * math.pi * 4.0 + 0.5 * noise.noise(co * 60))
            c = EYE_STRIPE if band > 0.05 else nh.lerp(EYE_BROWN, (0.62, 0.46, 0.24), max(0.0, d.z / er[2]) * 0.4)
            return nh.lerp(c, (0.92, 0.90, 0.84), max(0.0, n.dot(ik.LIGHT_DIR)) ** 18 * 0.75)
        mb.add(nh.uv_ellipsoid(ec, er, 28, 14,
                               deform=lambda q: 1.0 - 0.10 * max(0.0, -q.y) * max(0.0, -q.z)), eye_col)  # a hint of kidney
        # antenna socket ring
        sk = HEAD_C + Vector((s * 0.019, -0.050, 0.030))
        mb.add(nh.uv_ellipsoid(sk, (0.008, 0.004, 0.008), 8, 5), SUTURE)
        # lateral ocelli
        mb.add(nh.uv_ellipsoid(HEAD_C + Vector((s * 0.026, -0.044, 0.046)), (0.0035, 0.003, 0.0035), 6, 4), (0.95, 0.92, 0.70))
        # filiform antennae, ~24 segments, forward and spreading
        pts = [sk + Vector((0, -0.002, 0)), sk + Vector((s * 0.010, -0.040, 0.030)),
               sk + Vector((s * 0.032, -0.100, 0.052)), sk + Vector((s * 0.064, -0.170, 0.056)),
               sk + Vector((s * 0.096, -0.225, 0.044))]

        def ant_col(co, n, base=sk):
            t = nh.smoothstep(0.02, 0.24, (co - base).length)
            return lit(nh.lerp((0.80, 0.62, 0.18), (0.38, 0.26, 0.12), t), n, gloss=0.15)
        antenna(mb, pts, 0.0056, 0.0030, ant_col, segs=26)
    mb.add(nh.uv_ellipsoid(HEAD_C + Vector((0, -0.058, -0.004)), (0.0035, 0.003, 0.0035), 6, 4), (0.95, 0.92, 0.70))  # median ocellus
    # mouthparts below the face
    mb.add(nh.uv_ellipsoid(HEAD_C + Vector((0, -0.030, -0.060)), (0.026, 0.008, 0.011), 12, 6),
           lambda co, n: lit(nh.lerp(YELLOW, CREAM, 0.4), n))  # clypeus
    mb.add(nh.uv_ellipsoid(HEAD_C + Vector((0, -0.032, -0.077)), (0.021, 0.009, 0.015), 12, 7),
           lambda co, n: lit(nh.lerp((0.86, 0.70, 0.30), (0.62, 0.42, 0.14), nh.smoothstep(-0.07, -0.09, co.z - HEAD_C.z)), n))  # labrum
    for s in (-1, 1):
        mc = HEAD_C + Vector((s * 0.019, -0.020, -0.078))

        def mand_col(co, n, mc=mc):
            return lit(nh.lerp((0.78, 0.60, 0.20), DARK, nh.smoothstep(-0.004, -0.015, co.z - mc.z)), n, gloss=0.4)
        mb.add(nh.uv_ellipsoid(mc, (0.010, 0.009, 0.016), 10, 7,
                               deform=lambda q, s=s: 1.0 - 0.25 * max(0.0, -q.z) * max(0.0, -s * q.x)), mand_col)
        # maxillary palps hanging down and back
        p0 = HEAD_C + Vector((s * 0.030, -0.016, -0.080))
        pal = [p0, p0 + Vector((s * 0.006, -0.008, -0.020)), p0 + Vector((s * 0.008, -0.002, -0.036)),
               p0 + Vector((s * 0.008, 0.010, -0.046))]
        for a, b in zip(pal, pal[1:]):
            mb.add(nh.tube([a, b], [0.0032, 0.0028], sides=5), lambda co, n: lit(CREAM, n))
    # labium and its short palps
    mb.add(nh.uv_ellipsoid(HEAD_C + Vector((0, -0.006, -0.088)), (0.016, 0.010, 0.010), 8, 5), lambda co, n: lit(CREAM, n))


# ---------------------------------------------------------------- legs

def tube_leg(points, radii, sides=8, flat=1.0):
    """A smooth limb segment; flat < 1 squashes it sideways (insect leg segments are compressed)."""
    vals = [tuple(p) + (r,) for p, r in zip(points, radii)]
    rows = kit.catmull(vals, 3)
    return nh.tube([r[:3] for r in rows], [max(0.0, r[3]) for r in rows], sides=sides, scale_xy=(flat, 1.0))


def tarsus(mb, ankle, foot, r, col):
    ankle, foot = Vector(ankle), Vector(foot)
    lens = (0.42, 0.22, 0.36)
    p, acc = ankle, 0.0
    for k, l in enumerate(lens):
        acc += l
        q = ankle.lerp(foot, acc)
        rr = r * (1.0 - 0.12 * k)
        mb.add(nh.tube([p, p.lerp(q, 0.5), q], [rr * 0.8, rr, rr * 0.75], sides=6), col)
        if k < 2:  # the pale pads underneath
            mb.add(nh.uv_ellipsoid(p.lerp(q, 0.5) + Vector((0, 0, -rr * 0.7)), (rr * 0.8, (q - p).length * 0.35, rr * 0.45), 6, 4),
                   (0.86, 0.80, 0.56))
        p = q
    d = (foot - ankle).normalized()
    _, side, up = frame(d)
    for s in (-1, 1):
        tip = foot + d * r * 2.6 + side * s * r * 1.3 - up * r * 1.4
        mb.add(kit.cone(foot, tip, r * 0.45, sides=4), cone_col(foot, tip, BROWN, DARK, 0.2), smooth=False)


def small_leg(mb, s, hip, knee, ankle, foot, rf, rt):
    """Front / middle leg: femur, tibia (a row of tiny spines), 3-segment tarsus with claws."""
    hip, knee, ankle, foot = (Vector(p) for p in (hip, knee, ankle, foot))
    fcol = lambda co, n: lit(nh.lerp(YELLOW, YELLOW_DEEP, max(0.0, fbm(co * 30)) * 0.8), n)
    tcol = lambda co, n: lit(nh.lerp((0.86, 0.70, 0.20), (0.66, 0.50, 0.16), 0.3), n)
    mid = hip.lerp(knee, 0.5) + Vector((s * 0.004, 0, 0.003))
    mb.add(tube_leg([hip, mid, knee], [rf * 0.9, rf * 1.1, rf * 0.75], sides=8, flat=0.8), fcol)
    mb.add(nh.uv_ellipsoid(knee, (rf * 0.8,) * 3, 6, 4), lambda co, n: lit((0.70, 0.52, 0.16), n))
    mb.add(tube_leg([knee, knee.lerp(ankle, 0.5), ankle], [rt * 0.95, rt, rt * 0.85], sides=7), tcol)
    d, side, up = frame(ankle - knee)
    for k in range(5):
        b = knee.lerp(ankle, 0.3 + 0.14 * k)
        tip = b - up * rt * 1.9 + d * rt * 1.2
        mb.add(kit.cone(b, tip, rt * 0.3, sides=3), cone_col(b, tip, (0.85, 0.75, 0.45), DARK), smooth=False)
    tarsus(mb, ankle, foot, rt * 0.75, lambda co, n: lit((0.84, 0.70, 0.30), n))


def femur_P(hip, knee, s_):
    axis = knee - hip
    d, side, up = frame(axis)
    hh = smooth_table([(0.0, 0.017), (0.07, 0.031), (0.22, 0.041), (0.45, 0.034), (0.70, 0.023), (0.90, 0.0155), (1.0, 0.0150)])
    ww = smooth_table([(0.0, 0.015), (0.10, 0.020), (0.30, 0.0215), (0.60, 0.016), (0.90, 0.0115), (1.0, 0.0115)])

    def P(u, v):
        s = u
        h, = interp(hh, s)
        w, = interp(ww, s)
        end = 1.0
        if s > 0.955:
            end = math.sqrt(max(0.0, 1 - ((s - 0.955) / 0.045) ** 2))
        if s < 0.03:
            end = math.sqrt(max(0.0, 1 - ((0.03 - s) / 0.03) ** 2))
        a = v * math.tau
        ca, sa = math.cos(a), math.sin(a)
        pw = 2.0 / 2.4
        x = math.copysign(abs(ca) ** pw, ca) * w
        z = math.copysign(abs(sa) ** pw, sa) * h
        z += 0.12 * h * math.exp(-((a - math.pi / 2) / 0.18) ** 2)                 # dorsal carina
        z -= 0.08 * h * math.exp(-((a - 1.5 * math.pi) / 0.18) ** 2)               # ventral carina
        z -= 0.25 * h * (1.0 - s) * max(0.0, -sa) * 0.6                            # the deep belly of the muscle
        # herringbone: oblique ridges from both margins meeting along the middle of the faces
        if abs(ca) > 0.35 and 0.06 < s < 0.90:
            g = s * 10.0 + abs(sa) * 1.1
            ridge = 0.5 + 0.5 * math.cos(math.tau * g)
            x += math.copysign(1.0, ca) * w * 0.07 * (ridge ** 2) * nh.smoothstep(0.35, 0.6, abs(ca))
        x *= end
        z *= end
        sweep = 0.010 * math.sin(math.pi * s)                                       # slightly bowed
        return hip + axis * s + side * x + up * (z + sweep)
    return P


# hind leg joints (right side; x is mirrored): in flight trailing folded along the abdomen, at
# rest cocked for the jump, the femur raised behind and the tibia folded down to the ground
HIND_FLIGHT = ((0.050, -0.115, -0.040), (0.112, 0.262, -0.040), (0.102, -0.015, -0.090), (0.098, 0.075, -0.108))
HIND_REST = ((0.050, -0.115, -0.040), (0.116, 0.200, 0.150), (0.126, 0.010, -0.150), (0.124, 0.100, -0.166))  # knee cocked high above the wing roof


def build_hind_leg(mb, s, joints=HIND_FLIGHT):
    hip, knee, ankle, foot = (Vector((s * x, y, z)) for x, y, z in joints)
    us = [i / 76 for i in range(77)]
    P = femur_P(hip, knee, s)
    bm, uvm = surface(P, us, 24, pole0=True, pole1=True)
    axis = knee - hip

    def fcol(co, n):
        s_, v = uvm.get(key(co), (0.5, 0.0))
        a = v * math.tau
        ca, sa = math.cos(a), math.sin(a)
        f = fbm(co * 26.0 + Vector((0.3, 9.0, 2.0)))
        c = nh.lerp(YELLOW, YELLOW_DEEP, max(0.0, f) * 0.9)
        if abs(ca) > 0.35 and 0.06 < s_ < 0.90:
            g = s_ * 10.0 + abs(sa) * 1.1
            ridge = 0.5 + 0.5 * math.cos(math.tau * g)
            c = nh.lerp(c, SUTURE, nh.smoothstep(0.55, 0.95, 1.0 - ridge) * 0.6)                    # grooves between the chevrons
            if abs(sa) < 0.12:
                c = nh.lerp(c, CREAM, 0.35)                                       # the mid-line where they meet
        if sa > 0.85:
            c = nh.lerp(c, YELLOW_DEEP, 0.30)                                     # dorsal carina
        if s_ > 0.90:
            c = nh.lerp(c, (0.58, 0.38, 0.12), nh.smoothstep(0.90, 0.97, s_) * 0.8)  # knee lobes
        if sa < -0.5:
            c = nh.lerp(c, CREAM, 0.35)
        return lit(c, n, gloss=0.3)
    mb.add(bm, fcol)
    # tibia folded under the femur, two rows of black-tipped spines
    tcol = lambda co, n: lit(nh.lerp((0.90, 0.76, 0.24), (0.74, 0.56, 0.16), max(0.0, fbm(co * 30)) * 0.8), n)
    kb = knee + Vector((0, -0.006, -0.012))
    mb.add(tube_leg([kb, kb.lerp(ankle, 0.08) + Vector((0, 0, -0.004)), kb.lerp(ankle, 0.5), ankle],
                    [0.0105, 0.0085, 0.0078, 0.0080], sides=8, flat=0.85), tcol)
    d, side, up = frame(ankle - kb)
    outward = side if side.x * s > 0 else -side
    for row, tilt in ((0, 0.35), (1, -0.35)):
        for k in range(9):
            t = 0.22 + 0.085 * k + 0.02 * row
            b = kb.lerp(ankle, t)
            sd = (outward * tilt - up * 0.95).normalized()
            base = b + sd * 0.0065
            tip = base + (sd * 0.85 + d * 0.55).normalized() * 0.018
            mb.add(kit.cone(base, tip, 0.0024, sides=4), cone_col(base, tip, (0.92, 0.86, 0.62), DARK, 0.35), smooth=False)
    for sgn in (-1, 1):  # apical spurs
        base = ankle - d * 0.004
        tip = base + (d * 0.8 - up * 0.5 + outward * sgn * 0.4).normalized() * 0.016
        mb.add(kit.cone(base, tip, 0.0028, sides=4), cone_col(base, tip, (0.92, 0.86, 0.62), DARK, 0.35), smooth=False)
    tarsus(mb, ankle, foot, 0.0075, lambda co, n: lit((0.86, 0.72, 0.30), n))
    # coxa / trochanter joining the body
    mb.add(nh.uv_ellipsoid(hip + Vector((-s * 0.006, 0.0, 0.002)), (0.022, 0.026, 0.020), 10, 6), lambda co, n: lit(YELLOW, n))


def build_legs_rest(mb):
    """Standing: front and middle legs splayed down to the ground, hind legs cocked."""
    for s in (-1, 1):
        small_leg(mb, s, (s * 0.032, -0.300, -0.042), (s * 0.078, -0.348, -0.080),
                  (s * 0.090, -0.330, -0.150), (s * 0.094, -0.284, -0.166), 0.0105, 0.0072)
        small_leg(mb, s, (s * 0.040, -0.205, -0.048), (s * 0.104, -0.214, -0.078),
                  (s * 0.124, -0.168, -0.150), (s * 0.130, -0.116, -0.166), 0.0115, 0.0078)
        build_hind_leg(mb, s, HIND_REST)


def build_legs(mb):
    for s in (-1, 1):
        # front legs tucked under the head
        small_leg(mb, s, (s * 0.032, -0.300, -0.042), (s * 0.058, -0.366, -0.090),
                  (s * 0.050, -0.288, -0.108), (s * 0.046, -0.236, -0.104), 0.0105, 0.0072)
        # middle legs folded back
        small_leg(mb, s, (s * 0.040, -0.205, -0.048), (s * 0.080, -0.236, -0.098),
                  (s * 0.074, -0.140, -0.112), (s * 0.070, -0.086, -0.108), 0.0115, 0.0078)
        build_hind_leg(mb, s)


# ---------------------------------------------------------------- wings

def hind_chord(u):
    """Broad fan: a straight leading edge, the anal fan sweeping round behind."""
    f = -0.030 + 0.026 * u
    g = 0.22 + 0.78 * math.sin(min(1.0, u / 0.50) * math.pi / 2) ** 1.4
    e = max(0.0, 1.0 - (max(0.0, u - 0.28) / 0.72) ** 2) ** 0.5
    w = 0.42 * g * e
    return (f, f + max(w, 0.008))


def hind_col(u, v):
    c = nh.lerp(HIND, HIND_BASE, (1.0 - nh.smoothstep(0.0, 0.25, u)) * 0.6)
    return nh.lerp(c, (0.80, 0.80, 0.76), nh.smoothstep(0.7, 1.0, v) * 0.3)


def tegmen_col(u, v):
    c = nh.lerp(TEGMEN, TEGMEN_PALE, 0.5 + 0.5 * noise.noise(Vector((u * 6, v * 3, 4.2))))
    c = nh.lerp(c, (0.86, 0.74, 0.40), (1.0 - nh.smoothstep(0.0, 0.25, u)) * 0.5)     # yellowish base
    c = nh.lerp(c, (0.84, 0.72, 0.42), nh.smoothstep(0.25, 0.0, v) * 0.4)             # pale costal strip
    # dark brown spots: blotches strung along the middle, small dots all over the outer two thirds
    blot = noise.noise(Vector((u * 16.0, v * 5.0, 1.7)))
    dots = noise.noise(Vector((u * 34.0, v * 11.0, 8.3)))
    m = nh.smoothstep(0.10, 0.30, u)
    if blot > 0.30 - 0.12 * math.exp(-((v - 0.5) / 0.25) ** 2):
        c = nh.lerp(c, SPOT, m * nh.smoothstep(0.30, 0.45, blot + 0.12) * 0.95)
    if dots > 0.40:
        c = nh.lerp(c, SPOT, m * 0.75)
    return nh.lerp(c, ik.darker(c, 0.85), nh.smoothstep(0.85, 1.0, u) * 0.4)


def build_wings(mb):
    # hindwings: clear fans, faintly tinted, fine grey radiating veins
    ik.place_wing(mb, lambda: ik.wing(0.72, hind_chord, hind_col, nu=22, nv=16, thickness=0.003,
                                      bend=lambda u, v: -0.030 * v ** 1.6 * (0.4 + 0.6 * u) + 0.004 * math.sin(math.pi * u),
                                      clear=True, venation=dict(n_long=13, forks=0.4, cross=0.052, open_cells=3.2, depth=1, wobble=0.014, fan=True, samples=20, max_cross=400), seed=7,
                                      vein_col=HIND_VEIN, vein_w=0.0014),
                  hinge=(0.040, -0.115, 0.050), sweep=5, lift=5, pitch=2)
    # tegmina: long, narrow, leathery, opaque and speckled, held ahead of the hindwings
    ik.place_wing(mb, lambda: ik.wing(0.80, ik.ellipse_chord(0.122, offset=0.32, tip_round=0.20, root=0.50, skew=0.08),
                                      tegmen_col, nu=48, nv=9, thickness=0.004,
                                      bend=lambda u, v: 0.006 * math.sin(math.pi * v) + 0.010 * u * u,
                                      venation=dict(n_long=7, forks=0.7, cross=0.034, open_cells=2.4, depth=2, wobble=0.010, samples=20, max_cross=400), seed=3,
                                      vein_col=TEG_VEIN, vein_w=0.0014),
                  hinge=(0.042, -0.180, 0.060), sweep=-5, lift=7, pitch=4)


def build_wings_rest(mb):
    """The tegmina folded back over the abdomen, meeting along the back and sloping down the
    flanks like a roof, drooping a little toward the tips, which reach past the abdomen; the
    hindwings lie folded under them, out of sight."""
    for mirror in (False, True):
        bm = ik.wing(0.80, ik.ellipse_chord(0.122, offset=0.32, tip_round=0.20, root=0.50, skew=0.08),
                     tegmen_col, nu=48, nv=9, thickness=0.004,
                     bend=lambda u, v: 0.006 * math.sin(math.pi * v) + 0.004 * u * u,
                     venation=dict(n_long=7, forks=0.7, cross=0.034, open_cells=2.4, depth=2, wobble=0.010, samples=20, max_cross=400), seed=3,
                     vein_col=TEG_VEIN, vein_w=0.0014)
        m = (Matrix.Translation(Vector((0.020, -0.175, 0.066)))
             @ Matrix.Rotation(math.radians(-5.0), 4, "X")      # droop toward the tips (they point back, +y)
             @ Matrix.Rotation(math.radians(86.0), 4, "Z")      # swept right back along the body
             @ Matrix.Rotation(math.radians(38.0), 4, "X"))     # rolled so the costal edge hangs down the flank
        nh.transform(bm, m)
        if mirror:
            nh.transform(bm, Matrix.Scale(-1, 4, Vector((1, 0, 0))))
            bmesh.ops.reverse_faces(bm, faces=bm.faces)
        mb.add(bm, None, smooth=False)


def build():
    """At rest on the ground (the map's model)."""
    mb = nh.MeshBuilder()
    build_body(mb)
    build_pronotum(mb)
    build_head(mb)
    build_legs_rest(mb)
    build_wings_rest(mb)
    return ik.ground_finish(mb, "DesertLocust", hip=-0.045, roughness=0.45)


def build_flight():
    mb = nh.MeshBuilder()
    build_body(mb)
    build_pronotum(mb)
    build_head(mb)
    build_legs(mb)
    build_wings(mb)
    return ik.flier_finish(mb, "DesertLocustFlight", roughness=0.45)


if __name__ == "__main__":
    if "--flight" in sys.argv:
        nh.run(build_flight, "DesertLocustFlight", **ik.FLIER_VIEWS)
    else:
        nh.run(build, "DesertLocust", **ik.GROUND_VIEWS)
