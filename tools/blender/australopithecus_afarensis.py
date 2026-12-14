"""
Procedural Australopithecus afarensis (Pliocene, 3.9-2.9 million years ago, East
Africa) for map colonies, the species of "Lucy" and the Laetoli footprints.

A small, fully bipedal hominin about 1.05-1.5 m tall, modelled on the Lucy
skeleton (AL 288-1) and museum restorations (Daynes / Prague, Gurche / Smithsonian):
  * short legs (hip joint at ~0.47 of stature) with knees angled inward
    (valgus) and human-like feet: arched, the big toe in line with the others;
  * long arms, fingertips just above the knee, with long curved fingers;
  * a bell- / funnel-shaped trunk: narrow, high, shrugged shoulders over a
    rib cage that widens down to very broad, flaring hips (Lucy's pelvis is
    ~27 cm across at 1.1 m tall), and a rounded belly;
  * a small low cranium on a short forward neck, a strongly projecting lower
    face (prognathic muzzle, protruding lips, no chin), flat nose, light brow,
    flaring cheekbones;
  * brown hair over the body (a reconstruction choice); bare dark face, ears,
    palms and feet.
Custom geometry in this script (lofted elliptical trunk, two-bone legs, hands
with fingers); shares only nh_model helpers. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/australopithecus_afarensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/AustralopithecusAfarensis.fbx
"""

import math
import sys
from pathlib import Path

import bmesh
from mathutils import Vector, noise

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402

NAME = "AustralopithecusAfarensis"
S = 1.2                       # stature (m); only proportions matter in game
HAIR = (0.13, 0.085, 0.055)   # dark brown
HAIR_TIP = (0.26, 0.17, 0.10)
SKIN = (0.50, 0.37, 0.29)     # bare face / hands / feet, lighter than the hair
LIP = (0.30, 0.19, 0.16)
VOXEL = 0.0055
HIP = 0.455                   # hip-joint height / stature (short legs)
MAX_TRIS = 10500


def V(x, y, z):
    return Vector((x * S, y * S, z * S))


def loft(rings, sides=28):
    """Closed tube through elliptical rings [(centre, rx, ry_front, ry_back)], ring planes
    horizontal; the front (-Y) and back halves can bulge differently (egg sections)."""
    bm = bmesh.new()
    vr = []
    for c, rx, ryf, ryb in rings:
        ring = []
        for k in range(sides):
            a = k / sides * math.tau
            cx, cy = math.cos(a), math.sin(a)
            ry = ryb if cy > 0 else ryf
            ring.append(bm.verts.new(c + Vector((cx * rx, cy * ry, 0))))
        vr.append(ring)
    for i in range(len(vr) - 1):
        a, b = vr[i], vr[i + 1]
        for k in range(sides):
            bm.faces.new((a[k], a[(k + 1) % sides], b[(k + 1) % sides], b[k]))
    for ring, flip in ((vr[0], True), (vr[-1], False)):
        c = bm.verts.new(sum((v.co for v in ring), Vector()) / len(ring))
        for k in range(sides):
            f = (ring[k], ring[(k + 1) % sides], c)
            bm.faces.new(f[::-1] if flip else f)
    bm.normal_update()
    return bm


def two_bone(a, c, la, lb, bend):
    """Joint between a and c for segment lengths la, lb, bending toward `bend`."""
    d = c - a
    L = d.length
    if L >= la + lb - 1e-6:
        return a.lerp(c, la / (la + lb))
    x = (la * la - lb * lb + L * L) / (2 * L)
    h = math.sqrt(max(la * la - x * x, 0.0))
    n = d.normalized()
    perp = (bend - n * bend.dot(n)).normalized()
    return a + n * x + perp * h


def hand(b, wrist, sx, fwd, tag):
    """Palm and four long, curled fingers plus a short thumb, hanging from the wrist."""
    down = Vector((0, 0, -1))
    palm_c = wrist + down * S * 0.035 + fwd * S * 0.004
    b.add(nh.ellipsoid(tuple(palm_c), (S * 0.012, S * 0.026, S * 0.038)), tag)
    base_z = palm_c.z - S * 0.032
    for i, oy in enumerate((-0.017, -0.006, 0.005, 0.015)):
        ln = S * (0.050, 0.056, 0.052, 0.042)[i]
        p0 = Vector((palm_c.x, palm_c.y + oy * S, base_z))
        p1 = p0 + down * ln * 0.5 + fwd * ln * 0.06
        p2 = p0 + down * ln * 0.88 + fwd * ln * 0.28   # curved fingers (climbing)
        b.add(nh.tube([tuple(p0), tuple(p1), tuple(p2)], [S * 0.0072, S * 0.0064, S * 0.0052], sides=8), tag)
    t0 = palm_c + Vector((-sx * S * 0.004, -S * 0.022, -S * 0.012))
    t1 = t0 + Vector((-sx * S * 0.004, -S * 0.010, -S * 0.028))
    b.add(nh.tube([tuple(t0), tuple(t1)], [S * 0.0075, S * 0.0058], sides=8), tag)


def foot(b, ankle, sx, pitch, tag):
    """Arched human-like foot: heel, sole, ball, big toe in line with the others."""
    fwd = Vector((0, -math.cos(pitch), -math.sin(pitch)))
    up = Vector((0, -math.sin(pitch), math.cos(pitch)))
    heel = ankle + fwd * -S * 0.020 + up * -S * 0.024
    b.add(nh.ellipsoid(tuple(heel), (S * 0.020, S * 0.024, S * 0.020)), tag)
    mid = ankle + fwd * S * 0.028 + up * -S * 0.024
    b.add(nh.ellipsoid(tuple(mid), (S * 0.024, S * 0.044, S * 0.017)), tag)
    ball = ankle + fwd * S * 0.072 + up * -S * 0.034
    b.add(nh.ellipsoid(tuple(ball), (S * 0.027, S * 0.020, S * 0.011)), tag)
    for i, ox in enumerate((-0.015, -0.003, 0.006, 0.013, 0.019)):   # medial -> lateral
        r = S * (0.0078, 0.0058, 0.0054, 0.005, 0.0046)[i]
        ln = S * (0.024, 0.021, 0.019, 0.016, 0.014)[i]
        p0 = ball + Vector((sx * ox * S, 0, 0)) + fwd * S * 0.012
        p1 = p0 + fwd * ln + up * -S * 0.004
        b.add(nh.tube([tuple(p0), tuple(p1)], [r, r * 0.85], sides=8), tag)


def build():
    b = nh.MeshBuilder()
    TH, TS, TL = (1, 0, 0), (0, 1, 0), (0, 0, 1)   # tags: hair, skin, lip; painted after fusing
    lean = math.radians(6)
    # ---------------- trunk: bell-shaped, widest at the flaring hips, egg sections
    rows = [  # z, rx, ry front, ry back, y offset   (fractions of stature)
        (0.415, 0.088, 0.055, 0.060, 0.010),
        (0.465, 0.118, 0.064, 0.074, 0.010),   # buttocks
        (0.510, 0.134, 0.068, 0.072, 0.004),
        (0.555, 0.142, 0.088, 0.064, -0.002),  # iliac flare (widest)
        (0.600, 0.134, 0.098, 0.058, -0.006),  # rounded pot belly, lumbar hollow
        (0.645, 0.124, 0.094, 0.060, -0.006),  # lower ribs, wide (funnel chest)
        (0.690, 0.106, 0.084, 0.064, -0.003),
        (0.735, 0.088, 0.072, 0.064, 0.000),   # conical upper chest
        (0.770, 0.072, 0.060, 0.060, 0.002),
        (0.800, 0.064, 0.046, 0.050, 0.004),   # high, shrugged shoulder line / neck base
    ]
    base = 0.415
    rings = []
    for z, rx, ryf, ryb, oy in rows:
        dz = z - base
        rings.append((V(0, oy - math.sin(lean) * dz, base + math.cos(lean) * dz), rx * S, ryf * S, ryb * S))
    b.add(loft(rings), TH)
    sh_y = -math.sin(lean) * (0.775 - base)
    # trapezius slope and rounded deltoids (narrow shoulders, narrower than the hips)
    for sx in (-1, 1):
        b.add(nh.tube([tuple(V(0, sh_y + 0.012, 0.835)), tuple(V(sx * 0.050, sh_y + 0.008, 0.805)),
                       tuple(V(sx * 0.086, sh_y, 0.748))], [S * 0.040, S * 0.034, S * 0.026], sides=12), TH)
        b.add(nh.ellipsoid(tuple(V(sx * 0.090, sh_y, 0.730)), (S * 0.026, S * 0.032, S * 0.040)), TH)
        b.add(nh.ellipsoid(tuple(V(sx * 0.060, 0.050, 0.450)), (S * 0.058, S * 0.040, S * 0.055)), TH)  # buttock
    # ---------------- neck (short, forward) and head
    n0 = V(0, sh_y + 0.012, 0.785)
    n1 = V(0, sh_y - 0.018, 0.862)
    b.add(nh.tube([tuple(n0), tuple(n0.lerp(n1, 0.5)), tuple(n1)], [S * 0.050, S * 0.047, S * 0.044], sides=14), TH)
    hc = V(0, sh_y + 0.000, 0.895)        # cranium centre
    HS = 1.12                              # head a bit large for the body, as in Lucy restorations
    piv = V(0, sh_y - 0.02, 0.84)

    pitch = math.radians(12)               # face tipped down a little, not gazing upward

    def hmap(p):
        q = (p - piv) * HS
        c, s_ = math.cos(pitch), math.sin(pitch)
        return piv + Vector((q.x, q.y * c - q.z * s_, q.y * s_ + q.z * c))

    def hadd(bm, tag):
        for v in bm.verts:
            v.co = hmap(v.co)
        b.add(bm, tag)
    hx = hc / S
    cx, cy, cz = hx.x, hx.y, hx.z
    hadd(nh.ellipsoid(tuple(hc), (S * 0.054, S * 0.066, S * 0.052)), TH)                     # small low vault
    hadd(nh.ellipsoid(tuple(V(cx, cy + 0.030, cz - 0.020)), (S * 0.050, S * 0.040, S * 0.042)), TH)  # occiput
    hadd(nh.ellipsoid(tuple(V(cx, cy - 0.046, cz - 0.020)), (S * 0.044, S * 0.032, S * 0.038)), TS)  # upper face
    hadd(nh.ellipsoid(tuple(V(cx, cy - 0.072, cz - 0.056)), (S * 0.037, S * 0.031, S * 0.030)), TS)  # muzzle (prognathic)
    hadd(nh.ellipsoid(tuple(V(cx, cy - 0.054, cz - 0.080)), (S * 0.035, S * 0.036, S * 0.021)), TS)  # chinless jaw
    hadd(nh.ellipsoid(tuple(V(cx, cy - 0.022, cz - 0.086)), (S * 0.036, S * 0.032, S * 0.026)), TH)  # throat to neck
    hadd(nh.tube([tuple(V(cx + sx * 0.026, cy - 0.088 - 0.012 * (1 - abs(sx)), cz - 0.062)) for sx in (-1, -0.5, 0, 0.5, 1)],
                  [S * 0.006, S * 0.0085, S * 0.009, S * 0.0085, S * 0.006], sides=8), TL)          # upper lip
    hadd(nh.tube([tuple(V(cx + sx * 0.022, cy - 0.084 - 0.010 * (1 - abs(sx)), cz - 0.075)) for sx in (-1, -0.5, 0, 0.5, 1)],
                  [S * 0.005, S * 0.0075, S * 0.008, S * 0.0075, S * 0.005], sides=8), TL)          # lower lip
    hadd(nh.ellipsoid(tuple(V(cx, cy - 0.094, cz - 0.037)), (S * 0.016, S * 0.009, S * 0.009)), TS)  # flat broad nose
    for sx in (-1, 1):  # light, arched brow over each orbit
        hadd(nh.tube([tuple(V(cx + sx * 0.006, cy - 0.079, cz + 0.002)), tuple(V(cx + sx * 0.022, cy - 0.077, cz + 0.008)),
                       tuple(V(cx + sx * 0.038, cy - 0.066, cz + 0.002)), tuple(V(cx + sx * 0.046, cy - 0.050, cz - 0.006))],
                      [S * 0.0048, S * 0.0058, S * 0.005, S * 0.004], sides=8), TS)
    for sx in (-1, 1):
        hadd(nh.ellipsoid(tuple(V(cx + sx * 0.044, cy - 0.050, cz - 0.034)), (S * 0.016, S * 0.020, S * 0.016)), TS)  # cheekbones
        hadd(nh.ellipsoid(tuple(V(cx + sx * 0.054, cy + 0.006, cz - 0.012)), (S * 0.006, S * 0.011, S * 0.014)), TS)  # ears
    # ---------------- arms: long, fingertips just above the knee; right arm swings forward
    for sx, sw in ((-1, -1), (1, 1)):
        sh = V(sx * 0.092, sh_y, 0.736)
        el = sh + V(sx * 0.040, -0.040 * sw - 0.010, -0.205)
        wr = el + V(sx * 0.006, -0.075 * sw - 0.030, -0.170)
        fwd = Vector((0, -1, 0))
        b.add(nh.tube([tuple(sh), tuple(sh.lerp(el, 0.45)), tuple(el), tuple(el.lerp(wr, 0.35)), tuple(wr)],
                      [S * 0.042, S * 0.037, S * 0.029, S * 0.030, S * 0.020], sides=12), TH)
        hand(b, wr, sx, fwd, TS)
    # ---------------- legs: short, knees in (valgus), left leg forward
    for sx, sw in ((-1, 1), (1, -1)):
        hp = V(sx * 0.074, 0.000, HIP)
        st = 0.13 * sw
        ank = V(sx * 0.050, -st, 0.048 + (0.012 if sw < 0 else 0.0))
        kn = two_bone(hp, ank, S * 0.232, S * 0.198, Vector((-sx * 0.25, -1, 0)))
        b.add(nh.tube([tuple(hp + V(0, 0, 0.02)), tuple(hp.lerp(kn, 0.45)), tuple(kn)],
                      [S * 0.078, S * 0.060, S * 0.040], sides=14), TH)
        b.add(nh.ellipsoid(tuple(kn + V(0, -0.006, 0)), (S * 0.036, S * 0.036, S * 0.042)), TH)  # knee
        calf = kn.lerp(ank, 0.32) + V(0, 0.010, 0)
        b.add(nh.tube([tuple(kn), tuple(calf), tuple(kn.lerp(ank, 0.75)), tuple(ank)],
                      [S * 0.039, S * 0.044, S * 0.028, S * 0.022], sides=12), TH)
        foot(b, ank, sx, math.radians(14) if sw < 0 else 0.0, TS)
    fused = b.fuse(voxel=VOXEL, smooth=14, smooth_factor=0.6, max_tris=MAX_TRIS)
    fused.normal_update()
    col = fused.loops.layers.color.get("Col")
    face_c = V(cx, cy - 0.06, cz - 0.04)
    # a little shag on the hair only
    for v in fused.verts:
        if v.co.z < 0.09 * S or (v.co - face_c).length < 0.065 * S:
            continue
        a = 0.007 * max(0.0, noise.noise(Vector((v.co.x * 60, v.co.y * 60, v.co.z * 20))))
        v.co += v.normal * a
    fused.normal_update()
    for f in fused.faces:
        for l in f.loops:
            t = l[col]
            p = l.vert.co
            hair_w = t[0] / max(t[0] + t[1] + t[2], 1e-6)
            if t[2] > 0.4:
                c = LIP
            else:
                h = nh.lerp(HAIR, HAIR_TIP, 0.5 + 0.5 * noise.noise(p * 40))
                c = nh.lerp(SKIN, h, min(1.0, max(0.0, (hair_w - 0.3) / 0.4)))
            c = nh.lerp(c, nh.lerp(c, (0, 0, 0), 0.3), 0.3 * max(0.0, noise.noise(p * 25)))
            l[col] = (c[0], c[1], c[2], 1.0)
    mb = nh.MeshBuilder()
    mb.add(fused)
    for sx in (-1, 1):
        e = hmap(V(cx + sx * 0.021, cy - 0.077, cz - 0.010))
        out = Vector((sx * 0.3, -1, -0.15)).normalized()
        nh.eye(mb, e, out, S * 0.0085 * HS, SKIN, iris=(0.20, 0.12, 0.06), forward=(0, -1, 0))
    obj = mb.to_object(NAME)
    nh.ground_to_zero(obj)
    top = max(v.co.z for v in obj.data.vertices)
    print(f"{NAME}: hip at {HIP * S:.3f}, height {top:.3f}, mapHip ~ {HIP * S / top:.2f}")
    return obj


if __name__ == "__main__":
    kw = dict(ground=(0.45, 0.42, 0.30), views=((35, 15), (-90, 5), (0, 5)))
    if "--face" in sys.argv:  # a close-up of the head for comparing with restorations
        kw["focus"] = (V(0, -0.07, 0.85), S * 0.11)
    nh.run(build, NAME, **kw)
