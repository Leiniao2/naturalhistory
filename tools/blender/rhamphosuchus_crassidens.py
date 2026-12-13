"""
Procedural Rhamphosuchus crassidens (late Neogene Siwaliks of northern India) for
map colonies: a giant gavialoid, perhaps 8-11 m long (Head 2001).

Known only from skulls, jaws and teeth; the body is inferred from the false
gharial (Tomistoma) and the gharial. The rostrum is long but robust: its margins
diverge backwards so the snout broadens steadily towards the orbits (unlike the
parallel-sided gharial rostrum), the premaxilla is not expanded. Skull about
0.16 of total length, tail about half. Raised orbits on the skull roof, keeled
osteoderm rows, a double then single tail crest, short sprawling legs. Olive-brown
with dark cross-bands, pale belly (inferred from Tomistoma). Faces -Y, pivot on
the ground.

Usage:
  blender --background --python tools/blender/rhamphosuchus_crassidens.py -- [--render out.png]

Output: Assets/Resources/Models/Species/RhamphosuchusCrassidens.fbx
"""

import math
import sys
from pathlib import Path

import bmesh  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

TOP = (0.30, 0.28, 0.19)
BAND = (0.12, 0.11, 0.08)
LIGHT = (0.47, 0.41, 0.27)
BELLY = (0.76, 0.70, 0.52)
EYE = (0.74, 0.60, 0.22)
PUPIL = (0.02, 0.02, 0.02)
TOOTH = (0.92, 0.88, 0.76)
CLAW = (0.15, 0.13, 0.10)
MOUTH = (0.10, 0.08, 0.06)

# Body loft, snout tip to tail tip (model faces -Y). Each row:
#   (y, centre z, half width, height above centre, depth below centre)
# Skull 0.165 of length (Tomistoma skull/total ~0.16-0.18), rostrum ~0.68 of skull,
# skull-table width ~0.37 of skull length; tail ~0.49 of length; back ~0.11 of length.
ROWS = [
    (-1.450, 0.105, 0.012, 0.012, 0.012),
    (-1.442, 0.106, 0.030, 0.022, 0.024),
    (-1.420, 0.107, 0.036, 0.026, 0.028),   # premaxilla: no lateral expansion in R. crassidens
    (-1.390, 0.107, 0.034, 0.025, 0.027),
    (-1.330, 0.108, 0.036, 0.026, 0.029),
    (-1.250, 0.110, 0.042, 0.029, 0.032),   # margins diverge backwards: a robust, tapering rostrum
    (-1.170, 0.113, 0.051, 0.033, 0.037),
    (-1.100, 0.118, 0.064, 0.040, 0.045),
    (-1.050, 0.124, 0.078, 0.050, 0.054),   # orbits
    (-1.000, 0.131, 0.092, 0.058, 0.066),   # skull table / jaw joint, widest part of the head
    (-0.960, 0.140, 0.094, 0.062, 0.076),
    (-0.920, 0.150, 0.088, 0.066, 0.080),   # neck, a little narrower than the skull
    (-0.840, 0.165, 0.098, 0.080, 0.088),
    (-0.740, 0.185, 0.122, 0.098, 0.100),   # shoulders
    (-0.600, 0.205, 0.146, 0.114, 0.118),
    (-0.430, 0.214, 0.160, 0.120, 0.130),
    (-0.260, 0.216, 0.164, 0.122, 0.134),   # mid trunk
    (-0.100, 0.214, 0.154, 0.122, 0.126),
    (0.030, 0.208, 0.134, 0.120, 0.112),    # hips
    (0.140, 0.198, 0.108, 0.112, 0.098),    # tail base
    (0.320, 0.178, 0.084, 0.104, 0.084),    # tail: half the length, deep and flattened sideways
    (0.520, 0.153, 0.062, 0.092, 0.070),
    (0.720, 0.128, 0.046, 0.080, 0.058),
    (0.920, 0.104, 0.034, 0.066, 0.047),
    (1.120, 0.082, 0.024, 0.051, 0.036),
    (1.310, 0.062, 0.015, 0.035, 0.025),
    (1.480, 0.046, 0.008, 0.019, 0.014),
    (1.600, 0.038, 0.002, 0.004, 0.004),
]
SKULL_BACK = -0.975


def body_loft(sides=40):
    """Egg-shaped cross-sections (bulging sides, a slightly flatter back), never a rounded box."""
    bm = bmesh.new()
    rings = []
    for (y, cz, w, up, dn) in ROWS:
        ring = []
        for k in range(sides):
            a = k / sides * math.tau
            s, c = math.sin(a), math.cos(a)
            if s >= 0:   # upper half: superellipse 2.4 = flatter dorsal shield
                e = 2.0 / 2.4
                x = math.copysign(abs(c) ** e, c) * w
                z = (abs(s) ** e) * up
            else:        # lower half: plain ellipse, sides bulge into the belly
                x = c * w
                z = s * dn
            ring.append(bm.verts.new((x, y, cz + z)))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            bm.faces.new([a[k], a[j], b[j], b[k]])
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def row_at(y):
    for r0, r1 in zip(ROWS, ROWS[1:]):
        if r0[0] <= y <= r1[0]:
            t = (y - r0[0]) / (r1[0] - r0[0])
            return tuple(a + (b - a) * t for a, b in zip(r0, r1))
    return ROWS[0] if y < ROWS[0][0] else ROWS[-1]


def top_z(y, x=0.0):
    _, cz, w, up, _ = row_at(y)
    u = min(1.0, abs(x) / max(w, 1e-4))
    return cz + up * (1 - u ** 2.4) ** (1 / 2.4)


def build():
    b = nh.MeshBuilder()
    b.add(body_loft(), TOP)
    # raised orbits on the skull roof (gavialoid eyes look up and out)
    for sx in (-1, 1):
        b.add(nh.ellipsoid((sx * 0.042, -1.040, top_z(-1.04, 0.042) - 0.002), (0.028, 0.033, 0.020)), TOP)
    # small narial swelling at the snout tip (no ghara modelled: uncertain)
    b.add(nh.ellipsoid((0, -1.418, top_z(-1.418) - 0.004), (0.024, 0.022, 0.010)), TOP)
    # jaw-closing muscles bulge behind the jaw joint
    for sx in (-1, 1):
        b.add(nh.ellipsoid((sx * 0.078, -0.965, 0.118), (0.040, 0.050, 0.045)), TOP)
    # nuchal scutes, contiguous with the dorsal shield as in Tomistoma
    for sx in (-1, 1):
        for y, x, r in ((-0.880, 0.030, 0.019), (-0.840, 0.034, 0.021)):
            b.add(nh.ellipsoid((sx * x, y, top_z(y, x) - 0.006), (r, r * 1.1, r * 0.85)), TOP)
    # tail crests: double row of upright scutes, merging into one row halfway down the tail
    y = 0.10
    while y < 1.52:
        t = (y - 0.10) / 1.42
        hgt = 0.028 * (1 - 0.65 * t) + 0.004
        if y < 0.80:
            off = 0.024 * (1 - (y - 0.10) / 0.70) + 0.006
            xs = (-off, off)
        else:
            xs = (0.0,)
        for x in xs:
            z0 = top_z(y, x)
            b.add(nh.tube([(x, y - 0.018, z0 - 0.01), (x, y + 0.004, z0 + hgt), (x, y + 0.022, z0 - 0.01)],
                          [0.009, 0.0055, 0.009], sides=6, scale_xy=(0.7, 1.0)), TOP)
        y += 0.052 - 0.012 * t
    # legs: sprawling upper arm/thigh, near-vertical forearm/shin (a walking pose)
    claws = []
    legs = (
        # (shoulder/hip, elbow/knee, wrist/ankle, radii, foot dir, toes, toe length)
        ((0.10, -0.66, 0.19), (0.225, -0.64, 0.140), (0.245, -0.68, 0.033), (0.058, 0.044, 0.034, 0.030), -0.35, 5, 0.066),
        ((0.10, 0.02, 0.19), (0.245, -0.06, 0.155), (0.265, 0.05, 0.037), (0.084, 0.058, 0.041, 0.036), -0.15, 4, 0.092),
    )
    for sh, el, wr, rr, fdir, ntoe, tl in legs:
        for sx in (-1, 1):
            S = Vector((sx * sh[0], sh[1], sh[2]))
            E = Vector((sx * el[0], el[1], el[2]))
            W = Vector((sx * wr[0], wr[1], wr[2]))
            b.add(nh.tube([tuple(S), tuple(E), tuple(W), tuple(W + Vector((sx * 0.01, -0.02, -0.016)))],
                          [rr[0], rr[1], rr[2], rr[3]], sides=12), TOP)
            ang0 = fdir * sx
            fwd = Vector((math.sin(ang0), -math.cos(ang0), 0))
            P = W + Vector((0, 0, -0.020)) + fwd * 0.02
            b.add(nh.ellipsoid(tuple(P), (0.041, 0.041, 0.016)), TOP)
            spread = 1.25 if ntoe == 5 else 0.9
            for i in range(ntoe):
                a = ang0 + sx * (-spread / 2 + spread * i / (ntoe - 1))
                d = Vector((math.sin(a), -math.cos(a), 0))
                L = tl * (0.75 + 0.25 * math.sin(math.pi * (i + 0.5) / ntoe))
                base = P + d * 0.012
                tip = P + d * L + Vector((0, 0, -0.008))
                b.add(nh.tube([tuple(base + Vector((0, 0, 0.004))), tuple(tip)], [0.013, 0.008], sides=6,
                              scale_xy=(1.0, 0.7)), TOP)
                if i < 3:
                    claws.append((tip, d))
            if ntoe == 4:   # webbing between the hind toes
                pts = []
                for i in range(ntoe):
                    a = ang0 + sx * (-spread / 2 + spread * i / (ntoe - 1))
                    pts.append(P + Vector((math.sin(a), -math.cos(a), 0)) * tl * 0.55)
                for p0, p1 in zip(pts, pts[1:]):
                    b.add(nh.tube([tuple(p0 + Vector((0, 0, -0.006))), tuple(p1 + Vector((0, 0, -0.006)))],
                                  [0.006, 0.006], sides=5, scale_xy=(1.0, 0.5)), TOP)
    fused = b.fuse(voxel=0.0095, smooth=3, smooth_factor=0.45, max_tris=17500)
    fused.normal_update()
    # osteoderm rows on the back: keeled scutes in transverse rows, strongest near the midline
    for v in fused.verts:
        p, n = v.co, v.normal
        if n.z < 0.45 or p.y < -0.82 or p.y > 0.15:
            continue
        _, cz, w, up, _ = row_at(p.y)
        if p.z < cz + up * 0.4:
            continue
        col_i = abs(p.x) / 0.031
        u = col_i - math.floor(col_i)
        vv = (p.y + 0.82) / 0.044
        vf = vv - math.floor(vv)
        keel = max(0.0, 1 - abs(u - 0.5) * 2.6) * max(0.0, 1 - abs(vf - 0.5) * 2.2)
        rowk = 1.0 if col_i < 2 else (0.7 if col_i < 4 else 0.35)
        v.co.z += 0.009 * keel * rowk * n.z
    fused.normal_update()
    col = fused.loops.layers.color.get("Col")
    for f in fused.faces:
        for l in f.loops:
            p, n = l.vert.co, l.vert.normal
            _, cz, w, up, dn = row_at(p.y)
            c = nh.lerp(BELLY, TOP, nh.smoothstep(-0.45, 0.15, n.z))
            # dark cross-bands over the back and tail, paler flanks between (Tomistoma pattern)
            if p.y > -0.80 and n.z > -0.35:
                wob = 0.25 * noise.noise(Vector((p.x * 12, p.y * 3, 0)))
                band = 0.5 + 0.5 * math.sin((p.y + 0.80) * (17 if p.y < 0.1 else 21) + wob)
                flank = nh.smoothstep(0.75, 0.2, n.z) * (0.6 if p.y < 0.1 else 1.0)
                c = nh.lerp(c, LIGHT, 0.55 * flank * nh.smoothstep(0.5, 0.85, band))
                c = nh.lerp(c, BAND, 0.85 * nh.smoothstep(0.38, 0.12, band) * (1 - flank * 0.3))
            # dark spots on the jaws
            if p.y < SKULL_BACK and abs(n.z) < 0.7:
                c = nh.lerp(c, BAND, 0.5 * nh.smoothstep(0.15, 0.45, noise.noise(p * 40)))
            c = nh.lerp(c, BAND, 0.25 * max(0.0, noise.noise(p * 18)))
            # the mouth line along the jaws
            if p.y < SKULL_BACK + 0.02 and abs(n.z) < 0.75:
                gum = cz - dn * 0.15
                c = nh.lerp(c, MOUTH, 0.9 * nh.smoothstep(0.006, 0.0015, abs(p.z - gum)))
            l[col] = (c[0], c[1], c[2], 1.0)
    mb = nh.MeshBuilder()
    mb.add(fused)
    # teeth: many slender teeth along the long jaws, upper ones down and lower ones up (interlocking)
    n_t = 17
    for i in range(n_t):
        y = -1.432 + 0.40 * i / (n_t - 1)
        _, cz, w, up, dn = row_at(y)
        gum = cz - dn * 0.15
        big = i in (1, 3, 6)
        for sx in (-1, 1):
            x = sx * (w * 0.97)
            ln = 0.026 if big else 0.017 - 0.004 * i / n_t
            mb.add(nh.tube([(x, y, gum + 0.005), (x * 1.06, y, gum - ln)], [0.0055, 0.0], sides=5), TOOTH)
            if i < n_t - 2:
                yl = y + 0.012
                _, czl, wl, _, dnl = row_at(yl)
                xl = sx * (wl * 0.93)
                mb.add(nh.tube([(xl, yl, gum - 0.008), (xl * 1.08, yl, gum + 0.010 + 0.004 * (i % 2))],
                               [0.005, 0.0], sides=5), TOOTH)
    for sx in (-1, 1):
        e = Vector((sx * 0.050, -1.042, top_z(-1.04, 0.042) + 0.006))
        mb.add(nh.ellipsoid(tuple(e), (0.015, 0.019, 0.011), subdivisions=2), EYE)
        mb.add(nh.ellipsoid((e.x + sx * 0.007, e.y - 0.002, e.z + 0.002), (0.0055, 0.003, 0.010), subdivisions=1), PUPIL)
        mb.add(nh.ellipsoid((sx * 0.009, -1.425, top_z(-1.418) + 0.003), (0.006, 0.008, 0.004), subdivisions=1), MOUTH)
    for tip, d in claws:
        mb.add(nh.tube([tuple(tip), tuple(tip + d * 0.02 + Vector((0, 0, -0.008)))], [0.0055, 0.0], sides=5), CLAW)
    obj = mb.to_object("RhamphosuchusCrassidens")
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, "RhamphosuchusCrassidens", ground=(0.35, 0.38, 0.28), views=((35, 25), (-90, 8), (10, 60)))
