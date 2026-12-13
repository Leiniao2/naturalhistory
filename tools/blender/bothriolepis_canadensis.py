"""
Procedural Bothriolepis canadensis for the map: an antiarch placoderm from the Late
Devonian (Frasnian, about 380 million years ago) Escuminac Formation at Miguasha, Quebec;
usually about 30-40 cm long. Bothriolepis is the most species-rich placoderm genus, found
on every continent in Middle and Late Devonian rivers, lakes and estuaries.

The front half is a box of bony plates: a small head shield with the eyes and nostrils
together in a single opening on top, and a long, high-backed trunk armour with a flat
belly. From its sides stick out the antiarch "arms": jointed, armour-plated pectoral
appendages with serrated edges, perhaps used to prop itself up, dig or push off from the
bottom. Behind the armour the body was naked and scaleless, with one dorsal fin and a
heterocercal tail. It probably grubbed for food in the mud.

Lofted armour and skin (nh_dev_fish), tube-built arms. Colours are unknown: pale grey-
brown, tuberculate armour, olive body.

Usage:
  blender --background --python tools/blender/bothriolepis_canadensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Bothriolepis.fbx (Swim: pivot at the body
centre, facing -Y). About 1.6 units long.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from mathutils import Vector  # noqa: E402

import nh_model as nh  # noqa: E402
import nh_early_fish as ef  # noqa: E402
import nh_dev_fish as df  # noqa: E402

NAME = "Bothriolepis"

ARMOUR = (0.68, 0.62, 0.50)
ARMOUR_DARK = (0.44, 0.39, 0.30)
TUBERCLE = (0.82, 0.78, 0.66)
SUTURE = (0.17, 0.14, 0.10)
BACK = (0.26, 0.26, 0.17)
FLANK = (0.42, 0.42, 0.29)
BELLY = (0.76, 0.72, 0.58)
FIN = (0.32, 0.32, 0.22)
FIN_EDGE = (0.56, 0.54, 0.40)
RAY = (0.17, 0.17, 0.11)
EYE_PIT = (0.10, 0.08, 0.06)

# boxy armour (high superellipse power) then a slim naked tail
PROF = ef.Profile([
    (-0.80, 0.040, 0.030, 0.025, -0.040),
    (-0.77, 0.100, 0.060, 0.045, -0.040),
    (-0.68, 0.140, 0.090, 0.060, -0.035),
    (-0.56, 0.155, 0.130, 0.070, -0.030),
    (-0.40, 0.165, 0.175, 0.075, -0.025),
    (-0.24, 0.160, 0.170, 0.075, -0.025),
    (-0.10, 0.130, 0.130, 0.072, -0.020),
    (0.02, 0.080, 0.090, 0.060, -0.010),
    (0.20, 0.050, 0.060, 0.045, 0.000),
    (0.40, 0.030, 0.034, 0.026, 0.020),
    (0.60, 0.014, 0.015, 0.012, 0.055),
    (0.80, 0.002, 0.002, 0.002, 0.090),
], power=lambda y: 3.6 if y < -0.1 else 2.1)

Y_ARMOUR = -0.06
Y_HEAD = -0.60


def armour_color(co, u, v):
    c = nh.lerp(ARMOUR, ARMOUR_DARK, 0.3 * nh.smoothstep(-0.2, -0.9, v))
    c = nh.lerp(c, TUBERCLE, 0.45 * nh.smoothstep(0.15, 0.45, ef.mottle(co, 55.0, 1.0)))
    phi = ef.phi_of(PROF, co)
    seeds = [(-0.72, 0.0), (-0.66, 0.9), (-0.44, 0.0), (-0.20, 0.0), (-0.40, 1.1), (-0.18, 1.1),
             (-0.40, 2.2), (-0.18, 2.2), (-0.30, 3.0)]
    c = nh.lerp(c, SUTURE, 0.7 * ef.plates(seeds, co.y, phi, sy=1.0, sphi=0.07, width=0.012))
    return nh.lerp(c, SUTURE, 0.9 * (1.0 - nh.smoothstep(0.004, 0.012, abs(co.y - Y_HEAD))))


def skin_color(co, u, v):
    return ef.countershade(v, BACK, FLANK, BELLY)


def arm(mb, s):
    """Jointed, plated pectoral appendage: proximal segment out and back, distal segment back."""
    root = Vector((s * PROF.W(-0.50) * 0.95, -0.50, PROF.CZ(-0.50) - 0.01))
    elbow = root + Vector((s * 0.16, 0.10, -0.03))
    tip = elbow + Vector((s * 0.06, 0.24, -0.02))
    seg = lambda co, n: nh.lerp(ARMOUR, ARMOUR_DARK, 0.5 * (1 - n.z) * 0.5)  # noqa: E731
    mb.add(nh.tube([root, root.lerp(elbow, 0.5), elbow], [0.030, 0.032, 0.026], sides=7, scale_xy=(1.0, 0.6)), seg)
    mb.add(nh.ellipsoid(elbow, (0.028, 0.028, 0.02), 1), SUTURE)
    mb.add(nh.tube([elbow, elbow.lerp(tip, 0.5), tip], [0.026, 0.022, 0.0], sides=7, scale_xy=(1.0, 0.55)), seg)
    # serrated outer edge
    for k in range(5):
        p = elbow.lerp(tip, 0.1 + 0.17 * k) + Vector((s * 0.022 * (1 - 0.15 * k), 0, 0))
        mb.add(nh.tube([p, p + Vector((s * 0.018, 0.012, 0))], [0.006, 0.0], sides=4), ARMOUR_DARK)


def build():
    mb = nh.MeshBuilder()
    df.skin(mb, PROF, PROF.y0, Y_ARMOUR, armour_color, ny=36, na=32, grow=0.003, cap1=False)
    df.skin(mb, PROF, Y_ARMOUR - 0.03, PROF.y1, skin_color, ny=30, na=20, cap0=False)
    rays = lambda n: ef.ray_color(FIN, RAY, FIN_EDGE, n)  # noqa: E731
    df.web(mb, PROF, 0.02, 0.18, lambda u: (0.06 * u + 0.04, 0.11 * df.bump(u, 0.6, 0.15) + 0.006), rays(5),
           side=1, n=ef.ray_cols(5), rows=2)
    df.web(mb, PROF, 0.36, 0.80, lambda u: (0.08 * u, -(0.12 * df.bump(u, 0.8, 0.05) * (1 - 0.3 * u) + 0.004)),
           rays(7), side=-1, n=ef.ray_cols(7), rows=3)
    df.web(mb, PROF, 0.40, 0.80, lambda u: (0.02, 0.03 * df.bump(u, 0.6) + 0.003), rays(3),
           side=1, n=ef.ray_cols(3), rows=2)
    for s in (1, -1):
        arm(mb, s)
    # single orbital opening on top of the head with both eyes in it
    top = PROF.top(-0.70)
    mb.add(nh.uv_ellipsoid((0, -0.70, top - 0.004), (0.050, 0.035, 0.010), 10, 5), EYE_PIT)
    for s in (1, -1):
        ef.eye(mb, (s * 0.024, -0.70, top + 0.002), (s * 0.3, -0.2, 0.9), 0.016, iris=(0.65, 0.55, 0.30))
    return df.finish(mb, NAME)


# ---------------------------------------------------------------- B. canadensis shape (2026-12)
# Used only when this script runs as main: silurolepis_platydorsalis.py imports build()/arm()
# above and must not change.
#
# Proportions (Béchard et al. 2014 3D reconstruction, Commons "Bothriolepis canadensis based on
# 2014 reconstruction" and "(2024)"; Arsenault et al. 2004): head + trunk armour ~0.45 of the
# total length; trunk armour ~0.6 as wide as long, its section a low tent - flat belly,
# sloping sides meeting in a rounded median dorsal crest, all edges rounded; small semicircular
# head shield with the single orbital opening on top; arm-like pectoral appendages about as
# long as the trunk armour, two plated segments held out and back; long naked tapering tail
# with one dorsal fin and a heterocercal caudal fin with a long ventral fringe.

import math  # noqa: E402

import bmesh  # noqa: E402
import titanichthys_agassizi as ta  # noqa: E402  (aerofoil fins)

# Béchard et al. 2014 (Palaeontologia Electronica 17.1.2A, figs 2-3): dermal armour 35.6% of
# total length (dorsal), ventral armour 1.25x longer; head shield 26.5% of the armour, skull
# roof steep (64 deg); thoracic armour height 15.25% of TL, highest at the posterior median
# dorsal crest; armour ~0.75 as wide as long; pentagonal section: flat belly, slightly
# inward-leaning sides, dorsolateral keels, convex roof up to a median crest (rounded here).
_AW = [(-0.80, 0.060), (-0.775, 0.115), (-0.72, 0.150), (-0.66, 0.172), (-0.62, 0.192), (-0.50, 0.215),
       (-0.38, 0.215), (-0.28, 0.200), (-0.16, 0.170), (-0.08, 0.150)]
_AT = [(-0.80, -0.035), (-0.77, 0.020), (-0.72, 0.060), (-0.66, 0.095), (-0.60, 0.120), (-0.48, 0.140),
       (-0.36, 0.155), (-0.27, 0.165), (-0.20, 0.150), (-0.08, 0.100)]
_AB = [(-0.80, -0.055), (-0.77, -0.070), (-0.72, -0.080), (-0.66, -0.088), (-0.50, -0.092), (-0.08, -0.090)]
_AK = [(-0.80, -0.045), (-0.72, -0.010), (-0.62, 0.025), (-0.40, 0.045), (-0.08, 0.025)]   # dorsolateral keel z
# posterior margin: dorsal crest at -0.23, notched flank, ventral plates back to -0.09
_END = [(0.0, -0.09), (0.30, -0.12), (0.55, -0.27), (0.80, -0.27), (1.0, -0.23)]
Y_JOINT = -0.65
Z0 = 0.0


def _chaikin(pts, it=3):
    for _ in range(it):
        out = [pts[0]]
        for p, q in zip(pts, pts[1:]):
            out += [p.lerp(q, 0.25), p.lerp(q, 0.75)]
        out.append(pts[-1])
        pts = out
    return pts


def _resample(pts, n):
    d = [0.0]
    for p, q in zip(pts, pts[1:]):
        d.append(d[-1] + (q - p).length)
    out, j = [], 0
    for i in range(n + 1):
        t = d[-1] * i / n
        while j < len(d) - 2 and d[j + 1] < t:
            j += 1
        f = (t - d[j]) / max(d[j + 1] - d[j], 1e-9)
        out.append(pts[j].lerp(pts[j + 1], f))
    return out


def half_section(y, m, grow=0.0):
    """Right half of the armour section, bottom midline -> crest, as m+1 (x, z) points."""
    w, hb, ht, zk = ef.pchip(_AW, y) + grow, ef.pchip(_AB, y) - grow, ef.pchip(_AT, y) + grow, ef.pchip(_AK, y)
    head = 1.0 - nh.smoothstep(-0.70, -0.60, y)
    V = lambda x, z: Vector((x, z))  # noqa: E731
    poly = [V(0, hb), V(w * 0.90, hb), V(w, hb + 0.25 * (zk - hb)), V(w * (0.90 + 0.05 * head), zk),
            V(w * 0.50, zk + (ht - zk) * (0.60 + 0.30 * head)), V(w * 0.14, ht - 0.006 * (1 - head)), V(0, ht)]
    return _resample(_chaikin(poly, 4), m)


def armour_point(y, a, grow=0.0):
    """Surface point at angle a (0 = +x flank, pi/2 = top) - for placing parts."""
    m = 24
    hs = half_section(y, m, grow)
    k = int(round((a + math.pi / 2) / math.pi * m))
    p = hs[max(0, min(m, k))]
    return Vector((p.x, y, p.y))


C_ARM = (0.50, 0.38, 0.26)
C_ARM_DARK = (0.34, 0.25, 0.17)
C_TUB = (0.66, 0.54, 0.40)
C_BACK = (0.36, 0.27, 0.19)
C_FLANK = (0.52, 0.40, 0.29)
C_BELLY = (0.78, 0.70, 0.56)
C_FIN = (0.60, 0.47, 0.34)
C_FIN_EDGE = (0.72, 0.60, 0.46)
C_RAY = (0.44, 0.33, 0.24)


def armour_color2(co, n):
    w = max(ef.pchip(_AW, co.y), 1e-6)
    u = co.x / w
    up = co.z > ef.pchip(_AK, co.y) - 0.01
    c = nh.lerp(C_ARM, C_ARM_DARK, 0.0 if up else 0.30)
    c = nh.lerp(c, C_TUB, 0.45 * nh.smoothstep(0.15, 0.45, ef.mottle(co, 55.0, 1.0)))
    # plate sutures: head/trunk joint, transverse trunk sutures, the anterior median dorsal
    # plate outline and the mixilateral boundary along the keel
    lines = [abs(co.y - Y_JOINT), abs(co.y + 0.45) if up else 1.0, abs(co.y + 0.30) if not up else 1.0,
             abs(abs(u) - 0.42) if (up and co.y > Y_JOINT) else 1.0, abs(co.z - ef.pchip(_AK, co.y)) * 1.5]
    c = nh.lerp(c, SUTURE, 0.75 * (1.0 - nh.smoothstep(0.004, 0.011, min(lines))))
    return c


def armour_shell(mb, ny=46, m=22):
    """Loft with an oblique posterior margin (each ring vertex has its own end y)."""
    bm = bmesh.new()
    rings = []
    ends = [ef.pchip(_END, j / m) for j in range(m + 1)]
    for i in range(ny + 1):
        t = (1 - math.cos(math.pi * i / ny)) / 2
        t = t ** 0.85
        ring_r = []
        for j in range(m + 1):
            y = -0.80 + (ends[j] + 0.80) * t
            g = -0.005 if abs(y - Y_JOINT) < 0.007 else 0.0
            p = half_section(y, m, g)[j]
            ring_r.append(Vector((p.x, y, p.y)))
        full = ring_r + [Vector((-q.x, q.y, q.z)) for q in reversed(ring_r[1:-1])]
        rings.append([bm.verts.new(q) for q in full])
    na = len(rings[0])
    for ra, rb in zip(rings, rings[1:]):
        for k in range(na):
            j = (k + 1) % na
            bm.faces.new([ra[k], ra[j], rb[j], rb[k]])
    tip = bm.verts.new(sum((v.co for v in rings[0]), Vector()) / na - Vector((0, 0.004, 0)))
    for k in range(na):
        bm.faces.new([rings[0][(k + 1) % na], rings[0][k], tip])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mb.add(bm, armour_color2)


TAIL = ef.Profile([
    (-0.32, 0.160, 0.110, 0.080, 0.010),
    (-0.18, 0.135, 0.100, 0.076, 0.012),
    (0.00, 0.095, 0.080, 0.060, 0.015),
    (0.20, 0.060, 0.055, 0.042, 0.022),
    (0.40, 0.034, 0.032, 0.025, 0.032),
    (0.60, 0.016, 0.016, 0.012, 0.046),
    (0.80, 0.002, 0.002, 0.002, 0.062),
], power=2.0)


def tail_and_fins(mb):
    df.skin(mb, TAIL, TAIL.y0, TAIL.y1, lambda co, u, v: ef.countershade(v, C_BACK, C_FLANK, C_BELLY), ny=34, na=22, cap0=False)
    rays = lambda n: ef.ray_color(C_FIN, C_RAY, C_FIN_EDGE, n, ray_amount=0.3)  # noqa: E731
    fpaint = lambda n: (lambda s_, c, co: rays(n)(c, s_, co))  # noqa: E731
    up = Vector((0, 0, 1))
    # single dorsal fin just behind the armour: rounded, swept triangle
    y0, y1 = -0.15, 0.05
    lead, trail = ta.crescent(0.13, 0.04, -0.01, y1 - y0, 0.15)
    ta.foil(mb, Vector((0, y0, TAIL.top(y0) - 0.008)), Vector((0, y1 - y0, TAIL.top(y1) - TAIL.top(y0))), up,
            lead, trail, lambda q: 0.018 * (1 - q) + 0.003, fpaint(5), ns=9, nc=8)
    # heterocercal caudal: long low ventral (hypochordal) fringe, narrow dorsal fringe
    for sgn, y0, h, sw in ((-1, 0.30, 0.085, 0.40), (1, 0.46, 0.035, 0.28)):
        y1 = 0.79
        z0 = TAIL.top(y0) - 0.004 if sgn > 0 else TAIL.bot(y0) + 0.004
        z1 = TAIL.top(y1) - 0.001 if sgn > 0 else TAIL.bot(y1) + 0.001
        lead, trail = ta.crescent(h, 0.02, -0.02, y1 - y0, sw)
        ta.foil(mb, Vector((0, y0, z0)), Vector((0, y1 - y0, z1 - z0)), up * sgn + Vector((0, 0.5, 0)),
                lead, trail, lambda q: 0.012 * (1 - q) + 0.003, fpaint(8), ns=10, nc=10)


def arm2(mb, s):
    """Antiarch pectoral appendage: a robust proximal segment out and back from the
    ventrolateral corner of the armour, a joint, then a longer, flattened distal segment
    tapering to a point; both plated with a serrated outer margin. Flattened (wing-like)
    sections via ta.foil, chord across the arm."""
    # Béchard et al. 2014: pectoral fin 30.5% of TL, proximal segment 63.6% of it
    y_root = -0.62
    root = Vector((s * ef.pchip(_AW, y_root) * 0.97, y_root, ef.pchip(_AB, y_root) + 0.035))
    d1 = Vector((s * 0.52, 0.85, -0.04)).normalized()
    elbow = root + d1 * 0.30
    d2 = Vector((s * 0.22, 0.97, -0.02)).normalized()
    tip = elbow + d2 * 0.18
    paint = lambda s_, c, co: nh.lerp(nh.lerp(C_ARM, C_TUB, 0.35 * nh.smoothstep(0.15, 0.45, ef.mottle(co, 70.0, 2.0))),  # noqa: E731
                                       SUTURE, 0.6 * nh.smoothstep(0.92, 1.0, c))
    for a, d, L, w0, w1, th in ((root - d1 * 0.02, d1, 0.33, 0.078, 0.064, 0.040), (elbow - d2 * 0.015, d2, 0.19, 0.064, 0.0, 0.030)):
        chord = Vector((0, 0, 1)).cross(d).normalized()     # horizontal, across the arm
        if chord.y < 0:
            chord = -chord
        st = lambda q, w0=w0, w1=w1: (-0.5 * (w0 + (w1 - w0) * q ** 1.3), 0.0)  # noqa: E731
        lead = lambda q, L=L, w0=w0, w1=w1: (-0.5 * (w0 + (w1 - w0) * q ** 1.6) * (1 - 0.6 * q ** 6), L * q)  # noqa: E731
        trail = lambda q, L=L, w0=w0, w1=w1: (0.5 * (w0 + (w1 - w0) * q ** 1.6) * (1 - 0.6 * q ** 6), L * q)  # noqa: E731
        ta.foil(mb, a, chord, d, lead, trail, lambda q, th=th: th * (1 - 0.7 * q), paint, ns=10, nc=8)
    mb.add(nh.ellipsoid(elbow, (0.028, 0.028, 0.019), 2), C_ARM)
    # serrated outer (leading) margin of both segments
    for a, d, L, n in ((root, d1, 0.29, 6), (elbow, d2, 0.16, 4)):
        out = Vector((0, 0, 1)).cross(d).normalized()
        if out.x * s < 0:
            out = -out
        for k in range(n):
            q = (k + 0.7) / (n + 0.4)
            w = 0.5 * (0.072 if L > 0.2 else 0.064 * (1 - q))
            p = a + d * (L * q) + out * (w * 0.9)
            mb.add(nh.tube([p, p + out * 0.016 + d * 0.012], [0.006, 0.0], sides=4), C_ARM_DARK)


def build_canadensis():
    mb = nh.MeshBuilder()
    armour_shell(mb)
    tail_and_fins(mb)
    for s in (1, -1):
        arm2(mb, s)
    # single orbital opening on top of the head with both eyes in it
    y = -0.735
    top = ef.pchip(_AT, y)
    mb.add(nh.uv_ellipsoid((0, y, top - 0.004), (0.040, 0.030, 0.010), 12, 6), EYE_PIT)
    for s in (1, -1):
        ef.eye(mb, (s * 0.019, y, top + 0.001), (s * 0.35, -0.2, 0.9), 0.013, iris=(0.65, 0.55, 0.30))
    return df.finish(mb, NAME)


if __name__ == "__main__":
    nh.run(build_canadensis, NAME, **df.PREVIEW)
