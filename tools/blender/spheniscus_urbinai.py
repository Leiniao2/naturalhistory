"""
Procedural Spheniscus urbinai (Late Miocene to early Pliocene of Peru and Chile)
for map colonies: an extinct banded penguin 25-35% larger than the living
Humboldt penguin (Stucchi 2002), with a longer, bulkier bill than its living
relatives (Chavez Hoffmeister 2020, bill disparity among penguins).

Shown swimming: a smooth torpedo body (egg-shaped cross-sections, deepest at
about 55% of the body), the head held in line with the back, a thick neck with
no waist, a long stout bill with a slight hook, tapered aerofoil flippers swept
back and down, and webbed feet trailing beside the short wedge tail. Pattern of
the living banded penguins (inferred): black back, head and flipper tops,
a white stripe curving from the bill base over the eye and down behind the
cheek, pink bare skin before the eye, a black breast band running back along
the flanks under a thin white line, white belly and flipper undersides.

The body is one lofted surface (no voxel remesh) so the outline stays smooth;
bill, flippers, feet and eyes are separate shells sunk into it.
Faces -Y, pivot at the body centre (Swim).

Usage:
  blender --background --python tools/blender/spheniscus_urbinai.py -- [--render out.png]

Output: Assets/Resources/Models/Species/SpheniscusUrbinai.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh  # noqa: E402
from mathutils import Vector  # noqa: E402
import nh_model as nh  # noqa: E402

NAME = "SpheniscusUrbinai"
LB = 0.78            # body length, bill base to tail tip (m); bill adds ~0.11
Y0 = -LB * 0.5       # y of the head front (t = 0); the animal faces -Y
BILL = 0.13

DARK = (0.07, 0.07, 0.08)
WHITE = (0.93, 0.92, 0.89)
PINK = (0.78, 0.50, 0.46)
BILL_C = (0.12, 0.11, 0.11)
BILL_BAND = (0.55, 0.54, 0.50)
FOOT = (0.13, 0.11, 0.11)

# side profile knots (t along the body 0 = bill base .. 1 = tail tip)
RZ = [(0.0, 0.030), (0.04, 0.041), (0.09, 0.051), (0.15, 0.054), (0.22, 0.060), (0.30, 0.078),
      (0.40, 0.099), (0.52, 0.112), (0.62, 0.111), (0.72, 0.098), (0.82, 0.073), (0.90, 0.047),
      (0.96, 0.024), (1.0, 0.007)]
ZC = [(0.0, 0.036), (0.10, 0.035), (0.25, 0.022), (0.50, 0.0), (0.75, 0.0), (0.90, 0.010), (1.0, 0.018)]
KX = [(0.0, 0.80), (0.12, 0.88), (0.30, 0.90), (0.60, 0.92), (0.85, 1.0), (0.95, 1.25), (1.0, 1.6)]
# black breast band: centre line in (t, h) where h = (z - zc) / rz, -1 belly .. +1 back
BAND = [(0.235, -1.0), (0.265, -0.62), (0.31, -0.36), (0.38, -0.24), (0.55, -0.17), (0.80, -0.13), (0.90, -0.10)]


def interp(knots, t):
    """Piecewise cubic Hermite through (t, v) knots (finite-difference tangents)."""
    if t <= knots[0][0]:
        return knots[0][1]
    if t >= knots[-1][0]:
        return knots[-1][1]
    for i in range(len(knots) - 1):
        t0, v0 = knots[i]
        t1, v1 = knots[i + 1]
        if t0 <= t <= t1:
            break
    def slope(j):
        if j == 0:
            return (knots[1][1] - knots[0][1]) / (knots[1][0] - knots[0][0])
        if j == len(knots) - 1:
            return (knots[-1][1] - knots[-2][1]) / (knots[-1][0] - knots[-2][0])
        return (knots[j + 1][1] - knots[j - 1][1]) / (knots[j + 1][0] - knots[j - 1][0])
    h = t1 - t0
    s = (t - t0) / h
    m0, m1 = slope(i) * h, slope(i + 1) * h
    s2, s3 = s * s, s * s * s
    return (2 * s3 - 3 * s2 + 1) * v0 + (s3 - 2 * s2 + s) * m0 + (-2 * s3 + 3 * s2) * v1 + (s3 - s2) * m1


def body_point(t, a):
    """Point on the body surface at t and angle a (0 = +x side, pi/2 = back)."""
    rz, zc, kx = interp(RZ, t), interp(ZC, t), interp(KX, t)
    s = math.sin(a)
    egg = 0.96 if s > 0 else 1.05      # fuller belly, slightly flatter back
    return Vector((rz * kx * math.cos(a), Y0 + t * LB, zc + rz * s * egg))


def loft(rings, cap_start=None, cap_end=None):
    """Quad strip between equal-sized vertex rings (lists of Vectors), optional end points."""
    bm = bmesh.new()
    vr = [[bm.verts.new(p) for p in r] for r in rings]
    n = len(rings[0])
    for a, b in zip(vr, vr[1:]):
        for k in range(n):
            j = (k + 1) % n
            bm.faces.new([a[k], a[j], b[j], b[k]])
    if cap_start is not None:
        c = bm.verts.new(cap_start)
        for k in range(n):
            bm.faces.new([vr[0][(k + 1) % n], vr[0][k], c])
    if cap_end is not None:
        c = bm.verts.new(cap_end)
        for k in range(n):
            bm.faces.new([vr[-1][k], vr[-1][(k + 1) % n], c])
    return bm


def build_body(rings=62, sides=56):
    ts = [0.004 + 0.992 * (0.5 - 0.5 * math.cos(math.pi * i / (rings - 1))) for i in range(rings)]
    rr = [[body_point(t, 2 * math.pi * k / sides) for k in range(sides)] for t in ts]
    front = Vector((0, Y0 - 0.002, interp(ZC, 0.0)))
    back = Vector((0, Y0 + LB + 0.004, interp(ZC, 1.0)))
    return nh.outward(loft(rr, cap_start=front, cap_end=back))


def _band_dist(t, h):
    best = 9.0
    for (t0, h0), (t1, h1) in zip(BAND, BAND[1:]):
        p0, p1, p = Vector((t0 * 5, h0)), Vector((t1 * 5, h1)), Vector((t * 5, h))
        d = p1 - p0
        u = max(0.0, min(1.0, (p - p0).dot(d) / d.length_squared))
        best = min(best, (p - (p0 + d * u)).length)
    return best


def band_h(t):
    if t <= BAND[0][0]:
        return BAND[0][1]
    for (t0, h0), (t1, h1) in zip(BAND, BAND[1:]):
        if t <= t1:
            return h0 + (h1 - h0) * (t - t0) / (t1 - t0)
    return BAND[-1][1]


def _ss(e, x, w):
    return nh.smoothstep(e - w, e + w, x)


def body_colour(co, _n):
    """Soft-edged pattern (edges blend over about one face so they don't stair-step)."""
    t = (co.y - Y0) / LB
    tt = min(max(t, 0.0), 1.0)
    h = (co.z - interp(ZC, tt)) / interp(RZ, tt)
    # body: dark back above a thin white line, black breast band, white belly, black tail tip
    top = -0.22 if t < 0.20 else band_h(t) + 0.25 if t > 0.32 else -0.22 + (band_h(0.32) + 0.47) * (t - 0.20) / 0.12
    dark = _ss(top, h, 0.05)
    dark = max(dark, (1 - _ss(0.13, _band_dist(t, h), 0.035)) * _ss(0.225, t, 0.008))
    dark = max(dark, _ss(0.935, t, 0.01))
    col = nh.lerp(WHITE, DARK, dark)
    # head: white stripe from above the bill base, over the eye, down behind the cheek
    d = math.sqrt(((t - 0.075) / 0.118) ** 2 + ((h - 0.04) / 0.82) ** 2)
    chin = (1 - _ss(0.06, t, 0.01)) * (1 - _ss(0.22, h, 0.06))
    stripe = _ss(0.80, d, 0.035) * (1 - _ss(1.0, d, 0.035)) * (1 - chin)
    head = nh.lerp(DARK, WHITE, stripe)
    col = nh.lerp(col, head, (1 - _ss(0.985, d, 0.03)) * (1 - _ss(0.24, t, 0.01)))
    # pink bare skin from the bill base round the front of the eye
    e = ((t - 0.035) / 0.040) ** 2 + ((h - 0.24) / 0.26) ** 2
    return nh.lerp(col, PINK, 1 - _ss(1.0, e, 0.15))


def blade(root, span_dir, chord_dir, length, chords, thick, n_span=20, n_sec=20):
    """Tapered aerofoil (flipper or webbed foot): rounded thick leading edge, thin trailing
    edge, rounded tip. chords: knots (u, chord); thick: thickness / chord."""
    S, C = span_dir.normalized(), chord_dir.normalized()
    C = (C - S * C.dot(S)).normalized()
    N = S.cross(C).normalized()
    rings = []
    for i in range(n_span):
        u = i / (n_span - 1) * 0.985
        c = interp(chords, u)
        if u > 0.72:                                  # rounded tip
            c *= math.sqrt(max(0.0, 1 - ((u - 0.72) / 0.28) ** 2)) * 0.85 + 0.15 * (1 - (u - 0.72) / 0.28)
        c = max(c, 0.004)
        sweep = 0.20 * u * u * length                 # leading edge swept back towards the tip
        base = root + S * (u * length) + C * sweep
        ring = []
        for k in range(n_sec):
            a = 2 * math.pi * k / n_sec
            x = 0.5 - 0.5 * math.cos(a)               # 0 leading edge .. 1 trailing edge
            yt = 5 * thick * (0.2969 * math.sqrt(x) - 0.126 * x - 0.3516 * x * x + 0.2843 * x ** 3 - 0.1015 * x ** 4)
            yt = max(yt, 0.0012 / max(c, 1e-3))
            side = 1 if a < math.pi else -1
            ring.append(base + C * (x * c - 0.25 * c) + N * (side * yt * c))
        rings.append(ring)
    tip = root + S * length + C * (0.20 * length + 0.0)
    return nh.outward(loft(rings, cap_end=tip))


def flipper_colour(co, n):
    return WHITE if n.z < -0.35 else DARK


def build():
    mb = nh.MeshBuilder()
    mb.add(build_body(), body_colour)

    # bill: long, deep and bulky, a slight hook at the tip; buried in the head
    zb = interp(ZC, 0.0) - 0.003
    rings = []
    m = 18
    for i in range(m):
        u = i / (m - 1)
        y = Y0 + 0.04 - u * (BILL + 0.04)
        dz = -0.010 * max(0.0, (u - 0.80) / 0.20) ** 2
        d = interp([(0.0, 0.031), (0.25, 0.026), (0.55, 0.019), (0.80, 0.013), (0.93, 0.008), (1.0, 0.003)], u)
        w = interp([(0.0, 0.025), (0.25, 0.019), (0.55, 0.013), (0.80, 0.009), (0.93, 0.006), (1.0, 0.0025)], u)
        ring = []
        for k in range(16):
            a = 2 * math.pi * k / 16
            s = math.sin(a)
            ring.append(Vector((w * math.cos(a), y, zb + dz - 0.10 * (y - Y0) * 0 + d * s * (1.0 if s > 0 else 0.85))))
        rings.append(ring)
    tip = Vector((0, Y0 - BILL - 0.002, zb - 0.011))
    ybase = Y0 + 0.04

    def bill_colour(co, _n):
        u = (ybase - co.y) / (BILL + 0.04)
        return BILL_BAND if 0.80 < u < 0.86 else BILL_C
    mb.add(nh.outward(loft(rings, cap_end=tip)), bill_colour)

    # flippers: tapered aerofoils swept back ~40 deg and dipped ~18 deg, root on the upper flank
    for sx in (-1, 1):
        t = 0.30
        a = math.radians(28)
        rp = body_point(t, a if sx > 0 else math.pi - a)
        root = Vector((rp.x * 0.80, rp.y, rp.z))
        sweep, droop = math.radians(40), math.radians(18)
        S = Vector((sx * math.cos(sweep) * math.cos(droop), math.sin(sweep) * math.cos(droop), -math.sin(droop)))
        mb.add(blade(root, S, Vector((0, 1, 0)), 0.215,
                     [(0.0, 0.060), (0.22, 0.068), (0.55, 0.055), (0.80, 0.040), (1.0, 0.020)], 0.15),
               flipper_colour)

    # webbed feet trailing beside the tail, soles turned in and up
    for sx in (-1, 1):
        rp = body_point(0.80, -math.radians(55) if sx > 0 else math.pi + math.radians(55))
        root = Vector((rp.x * 0.75, rp.y, rp.z + 0.01))
        S = Vector((sx * 0.22, 1.0, 0.10))
        mb.add(blade(root, S, Vector((sx * 1.0, 0, -0.45)), 0.105,
                     [(0.0, 0.022), (0.40, 0.026), (0.75, 0.044), (1.0, 0.040)], 0.22, n_span=12, n_sec=12),
               FOOT)

    # eyes: small, mid-side on the head just behind the pink skin
    for sx in (-1, 1):
        t, a = 0.072, math.asin(0.30 / 0.96)
        p = body_point(t, a if sx > 0 else math.pi - a)
        out = Vector((sx * 0.92, -0.15, 0.36)).normalized()
        nh.eye(mb, tuple(p), tuple(out), 0.0072, DARK, iris=(0.42, 0.16, 0.09), lid=False,
               socket=(0.60, 0.36, 0.34))

    obj = mb.to_object(NAME)
    vs = obj.data.vertices
    lo = Vector((min(v.co.x for v in vs), min(v.co.y for v in vs), min(v.co.z for v in vs)))
    hi = Vector((max(v.co.x for v in vs), max(v.co.y for v in vs), max(v.co.z for v in vs)))
    c = (lo + hi) / 2
    for v in vs:
        v.co -= c
    return obj


if __name__ == "__main__":
    nh.run(build, NAME, background=(0.05, 0.22, 0.32), views=((35, 25), (-90, 5), (0, 80)))
