"""
Procedural Laophis crotaloides (Early Pliocene, MN 15, ~4.2-3.2 Ma, Megalo Emvolon near
Thessaloniki, northern Greece) for map colonies: a giant viper known only from vertebrae,
estimated at 3-4 m long and ~26 kg (Georgalis et al. 2016), the largest viper known.

Built like an outsized Macrovipera / Daboia (the large Old World vipers of the region):
one continuous loft from snout to tail tip, so there are no fused blobs.
  - 3.0 m long (sizeCm 300). Body peak 0.155 m wide x 0.115 m high (width/length 0.052),
    which gives ~26-28 kg at snake density.
  - Cross-section an egg: a rounded spine, sides that slope out to a broad, flat belly.
  - Head a flat-topped spade from above, 0.16 m long and 0.132 m wide at the jaw corners
    (the venom glands), short rounded snout, raised supraocular brows over side-set eyes
    with vertical pupils; a slim neck (0.06 m) behind it.
  - Short tail (12% of length) that tapers abruptly from the vent.
Keeled scales are in the baked normal map. Colour pattern (unknown in life; Macrovipera /
Vipera-like): a dark zigzag band down the back on grey-brown, dark flank blotches, a dark
stripe from the eye to the jaw corner, a pale belly.
Straight along Y so the map shader can bend it (Slither gait).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/laophis_crotaloides.py -- [--render out.png]

Output: Assets/Resources/Models/Species/LaophisCrotaloides.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh  # noqa: E402
import nh_model as nh  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

BASE = (0.50, 0.45, 0.37)
DARK = (0.20, 0.15, 0.11)
BELLY = (0.78, 0.74, 0.62)
EYE = (0.62, 0.38, 0.17)
PUPIL = (0.02, 0.02, 0.02)

LENGTH = 3.0
SIDES = 36

# stations along the snake, s = distance from the snout tip (m):
# (s, width, height, lift of the belly off the ground, superellipse exponent, belly flare)
KEYS = [
    (0.000, 0.000, 0.000, 0.022, 2.0, 0.0),
    (0.004, 0.040, 0.026, 0.016, 2.2, 0.0),
    (0.014, 0.058, 0.035, 0.011, 2.5, 0.0),
    (0.040, 0.074, 0.045, 0.008, 2.7, 0.0),   # rounded snout
    (0.080, 0.100, 0.056, 0.006, 2.8, 0.0),   # eyes
    (0.125, 0.132, 0.066, 0.004, 2.8, 0.0),   # jaw corners, venom glands
    (0.150, 0.112, 0.060, 0.003, 2.5, 0.0),
    (0.180, 0.062, 0.052, 0.002, 2.2, 0.05),  # neck
    (0.240, 0.062, 0.052, 0.001, 2.1, 0.08),
    (0.450, 0.100, 0.078, 0.0, 2.0, 0.14),
    (0.800, 0.145, 0.108, 0.0, 2.0, 0.16),
    (1.200, 0.155, 0.115, 0.0, 2.0, 0.16),   # thickest through mid-body
    (1.900, 0.150, 0.112, 0.0, 2.0, 0.16),
    (2.400, 0.118, 0.090, 0.0, 2.0, 0.15),
    (2.640, 0.084, 0.066, 0.0, 2.0, 0.12),   # vent: the tail starts here (12%)
    (2.800, 0.044, 0.036, 0.0, 2.0, 0.08),
    (2.940, 0.012, 0.012, 0.0, 2.0, 0.0),
    (3.000, 0.000, 0.000, 0.004, 2.0, 0.0),
]
HEAD_END = 0.165
EYE_S = 0.082


def station(s):
    """Interpolated (w, h, lift, exponent, flare) at s (cosine between keys)."""
    s = max(0.0, min(LENGTH, s))
    for k0, k1 in zip(KEYS, KEYS[1:]):
        if s <= k1[0]:
            t = (s - k0[0]) / max(k1[0] - k0[0], 1e-9)
            if k0[0] == 0.0 or k1[0] == LENGTH:  # elliptical caps at both ends
                if k0[0] == 0.0:
                    f = math.sqrt(max(0.0, 1 - (1 - t) ** 2))
                else:
                    f = math.sqrt(max(0.0, 1 - t ** 2))
                lo, hi = (k0, k1) if k0[0] == 0.0 else (k1, k0)
                w = hi[1] * f if k0[0] == 0.0 else k0[1] * f
                h = hi[2] * f if k0[0] == 0.0 else k0[2] * f
            else:
                f = 0.5 - 0.5 * math.cos(t * math.pi)
                w = k0[1] + (k1[1] - k0[1]) * f
                h = k0[2] + (k1[2] - k0[2]) * f
            f = 0.5 - 0.5 * math.cos(t * math.pi)
            rest = [k0[i] + (k1[i] - k0[i]) * f for i in (3, 4, 5)]
            return (w, h, *rest)
    return KEYS[-1][1:]


def section_point(s, a):
    """Point on the surface at station s and angle a (0 = right side, pi/2 = spine)."""
    w, h, lift, ex, flare = station(s)
    ca, sa = math.cos(a), math.sin(a)
    sx = math.copysign(abs(ca) ** (2.0 / ex), ca)
    sz = math.copysign(abs(sa) ** (2.0 / ex), sa)
    top, bot = 0.58 * h, 0.42 * h
    x = 0.5 * w * sx * (1.0 + flare * max(0.0, -sa) - 0.10 * flare * max(0.0, sa))
    z = lift + bot + (top * sz if sz > 0 else bot * sz)
    if s < HEAD_END:  # head: raised brows over the eyes, a gentle canthus ridge
        bump = math.exp(-((s - EYE_S + 0.006) / 0.022) ** 2) * math.exp(-((abs(a - math.pi / 2) - 0.75) / 0.28) ** 2)
        x += math.copysign(0.006 * bump, ca)
        z += 0.009 * bump
    return Vector((x, s - LENGTH / 2, z))


def stations():
    ss, s = [], 0.0
    while s < LENGTH:
        ss.append(s)
        if s < 0.03:
            s += 0.003
        elif s < 0.30:
            s += 0.0055
        elif s < 2.60:
            s += 0.013
        else:
            s += 0.012
    ss.append(LENGTH)
    return ss


def loft():
    bm = bmesh.new()
    ss = stations()
    rings = []
    for s in ss[1:-1]:
        rings.append([bm.verts.new(section_point(s, k / SIDES * math.tau)) for k in range(SIDES)])
    tip = bm.verts.new(Vector((0, -LENGTH / 2, 0.028)))
    end = bm.verts.new(Vector((0, LENGTH / 2, station(LENGTH)[2] + 0.004)))
    for r0, r1 in zip(rings, rings[1:]):
        for k in range(SIDES):
            bm.faces.new((r0[k], r0[(k + 1) % SIDES], r1[(k + 1) % SIDES], r1[k]))
    for k in range(SIDES):
        bm.faces.new((tip, rings[0][(k + 1) % SIDES], rings[0][k]))
        bm.faces.new((end, rings[-1][k], rings[-1][(k + 1) % SIDES]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def zig(u):
    f = u % 1.0
    return abs(f - 0.5) * 4 - 1


def paint(co, nrm):
    s = co.y + LENGTH / 2
    w, h, lift, _ex, _fl = station(s)
    zc = lift + 0.42 * h
    ang = math.atan2(co.x, co.z - zc + 1e-5)  # 0 = spine, +-pi/2 = flanks
    c = nh.lerp(BASE, (0.42, 0.38, 0.31), 0.5 + 0.5 * noise.noise(co * 12))
    if s > HEAD_END + 0.02:
        u = (s - HEAD_END) / 0.13
        fade = nh.smoothstep(HEAD_END, HEAD_END + 0.12, s)
        off = 0.45 * zig(u)
        band = 1.0 - nh.smoothstep(0.30, 0.42, abs(ang - off))
        c = nh.lerp(c, DARK, 0.9 * band * fade)
        # rounded flank blotches, alternating with the zigzag peaks
        ph = (u + (0.5 if ang > 0 else 0.0)) % 1.0
        d = math.hypot((ph - 0.5) / 0.24, (abs(ang) - 1.45) / 0.32)
        c = nh.lerp(c, DARK, 0.7 * fade * (1 - nh.smoothstep(0.65, 1.0, d)))
    elif s <= HEAD_END:
        # crown: a dark inverted V between and behind the eyes
        crown = nh.smoothstep(0.55, 0.8, nrm.z) * (1 - nh.smoothstep(0.010, 0.018, abs(abs(co.x) - (s - 0.075) * 0.55)))
        c = nh.lerp(c, DARK, 0.85 * crown * (s > 0.085))
        # postocular stripe: from the eye back and down to the jaw corner
        zs = zc + 0.18 * h - (s - EYE_S) * 0.35
        stripe = (abs(nrm.z) < 0.6) * (1 - nh.smoothstep(0.004, 0.009, abs(co.z - zs))) * (s > EYE_S + 0.008)
        c = nh.lerp(c, DARK, 0.9 * stripe)
        # pale upper lip and a thin dark mouth line
        lip = (abs(nrm.z) < 0.75) * (co.z < zc - 0.05 * h)
        c = nh.lerp(c, BELLY, 0.6 * lip)
        mouth = (1 - nh.smoothstep(0.0015, 0.003, abs(co.z - (zc - 0.12 * h - max(0.0, s - 0.10) * 0.25)))) \
            * (abs(nrm.z) < 0.8) * (s < 0.14)
        c = nh.lerp(c, DARK, 0.9 * mouth)
    c = nh.lerp(c, BELLY, nh.smoothstep(-0.25, -0.6, nrm.z))
    return c


def build():
    mb = nh.MeshBuilder()
    mb.add(loft(), color=paint)
    for sx in (-1, 1):
        a = math.pi / 2 - sx * 1.0  # upper flank of the head, under the brow
        p = section_point(EYE_S, a)
        q = section_point(EYE_S, a + 0.02)
        n = Vector((p.x, 0, p.z - (station(EYE_S)[2] + 0.42 * station(EYE_S)[1]))).normalized()
        n = (n + Vector((sx * 0.6, 0, 0))).normalized()
        e = p - n * 0.0035
        mb.add(nh.ellipsoid(tuple(e), (0.0095, 0.0105, 0.0095), subdivisions=3), EYE)
        mb.add(nh.ellipsoid(tuple(e + n * 0.0088), (0.0016, 0.0018, 0.0068), subdivisions=2), PUPIL)
        del q
        # nostril near the tip of the snout
        nos = section_point(0.012, math.pi / 2 - sx * 0.7)
        mb.add(nh.ellipsoid(tuple(nos + Vector((-sx * 0.002, 0, -0.001))), (0.0035, 0.003, 0.003), subdivisions=1), PUPIL)
    obj = mb.to_object("LaophisCrotaloides")
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, "LaophisCrotaloides", ground=(0.45, 0.42, 0.30), views=((35, 30), (-90, 8), (0, 75), (20, 20)))
