"""
Procedural Purussaurus brasiliensis (Late Miocene of the western Amazon, Brazil
and Peru) for map colonies: a giant caiman, one of the largest crocodylians
ever, perhaps 10-12 m long.

A caiman build scaled up: a huge, broad, rounded snout (the skull alone was
about 1.4 m long), a heavy body covered in rows of bony scutes, short sprawling
legs and a long, deep, crested tail. Olive-brown above with darker bands, a
pale yellowish belly. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/purussaurus_brasiliensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/PurussaurusBrasiliensis.fbx
"""

import math
import sys

import bmesh  # noqa: E402
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

TOP = (0.29, 0.29, 0.20)
BAND = (0.13, 0.13, 0.09)
LIGHT = (0.46, 0.43, 0.28)
BELLY = (0.74, 0.70, 0.50)
EYE = (0.78, 0.64, 0.22)
PUPIL = (0.02, 0.02, 0.02)
TOOTH = (0.92, 0.88, 0.76)
CLAW = (0.15, 0.13, 0.10)
MOUTH = (0.10, 0.08, 0.06)

# Body loft, snout tip to tail tip (model faces -Y). Each row:
#   (y, centre z, half width, height above centre, depth below centre)
# Measured on the Scott Hartman-style scale chart (UFAC 1403) and a Caiman latirostris
# mount: head (skull) 0.13 of length, tail 0.45, back height 0.14 of length.
ROWS = [
    (-1.300, 0.108, 0.020, 0.022, 0.022),
    (-1.290, 0.113, 0.068, 0.038, 0.040),
    (-1.265, 0.117, 0.082, 0.045, 0.046),   # broad, rounded snout tip
    (-1.230, 0.119, 0.085, 0.046, 0.048),   # narial bulge
    (-1.180, 0.119, 0.085, 0.040, 0.050),
    (-1.110, 0.122, 0.087, 0.044, 0.054),   # parallel-sided rostrum, deep
    (-1.040, 0.128, 0.096, 0.052, 0.060),
    (-0.990, 0.135, 0.108, 0.062, 0.068),   # orbits
    (-0.950, 0.140, 0.120, 0.068, 0.076),   # skull table / jaw joint, widest part of the head
    (-0.915, 0.150, 0.112, 0.070, 0.082),
    (-0.860, 0.162, 0.100, 0.078, 0.086),   # thick neck, a little narrower than the skull
    (-0.780, 0.180, 0.116, 0.092, 0.094),
    (-0.700, 0.195, 0.140, 0.112, 0.104),   # shoulders
    (-0.580, 0.218, 0.162, 0.128, 0.124),
    (-0.420, 0.228, 0.176, 0.136, 0.140),
    (-0.250, 0.232, 0.180, 0.140, 0.146),   # mid trunk
    (-0.100, 0.230, 0.170, 0.140, 0.138),
    (0.020, 0.226, 0.148, 0.140, 0.124),   # hips
    (0.120, 0.215, 0.120, 0.128, 0.110),   # tail base
    (0.285, 0.192, 0.094, 0.118, 0.094),   # tail: about half the length, deep and flattened sideways
    (0.465, 0.165, 0.070, 0.104, 0.080),
    (0.650, 0.138, 0.051, 0.090, 0.068),
    (0.835, 0.112, 0.037, 0.074, 0.056),
    (1.020, 0.088, 0.026, 0.058, 0.044),
    (1.200, 0.066, 0.016, 0.040, 0.032),
    (1.370, 0.048, 0.009, 0.022, 0.018),
    (1.480, 0.040, 0.002, 0.004, 0.004),
]
SKULL_BACK = -0.93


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
    # raised orbits (caiman eyes sit in bony bosses on the skull roof) and the narial bulge
    for sx in (-1, 1):
        b.add(nh.ellipsoid((sx * 0.045, -0.990, top_z(-0.99, 0.045) - 0.004), (0.030, 0.034, 0.022)), TOP)
    b.add(nh.ellipsoid((0, -1.245, top_z(-1.245) - 0.004), (0.040, 0.034, 0.016)), TOP)
    # jaw-closing muscles bulge behind the jaw joint
    for sx in (-1, 1):
        b.add(nh.ellipsoid((sx * 0.092, -0.925, 0.115), (0.045, 0.055, 0.050)), TOP)
    # nuchal shield: four big keeled bosses behind the head, then paired dorsal scute rows
    for sx in (-1, 1):
        for y, x, r in ((-0.845, 0.035, 0.022), (-0.800, 0.040, 0.024)):
            b.add(nh.ellipsoid((sx * x, y, top_z(y, x) - 0.006), (r, r * 1.1, r * 0.9)), TOP)
    # tail crests: a double row of upright scutes that merge into one row halfway down the tail
    y = 0.08
    while y < 1.41:
        t = (y - 0.08) / 1.33
        hgt = 0.032 * (1 - 0.65 * t) + 0.004
        if y < 0.72:
            off = 0.026 * (1 - (y - 0.08) / 0.69) + 0.006
            xs = (-off, off)
        else:
            xs = (0.0,)
        for x in xs:
            z0 = top_z(y, x)
            b.add(nh.tube([(x, y - 0.018, z0 - 0.01), (x, y + 0.004, z0 + hgt), (x, y + 0.022, z0 - 0.01)],
                          [0.010, 0.006, 0.010], sides=6, scale_xy=(0.7, 1.0)), TOP)
        y += 0.052 - 0.012 * t
    # legs: sprawling upper arm/thigh, near-vertical forearm/shin (a walking pose)
    claws = []
    legs = (
        # (shoulder/hip, elbow/knee, wrist/ankle, radii, foot dir, toes, toe length)
        ((0.11, -0.62, 0.20), (0.245, -0.60, 0.150), (0.265, -0.64, 0.035), (0.078, 0.060, 0.044, 0.038), -0.35, 5, 0.072),
        ((0.11, 0.02, 0.20), (0.265, -0.06, 0.165), (0.285, 0.05, 0.040), (0.108, 0.078, 0.052, 0.044), -0.15, 4, 0.100),
    )
    for sh, el, wr, rr, fdir, ntoe, tl in legs:
        for sx in (-1, 1):
            S = Vector((sx * sh[0], sh[1], sh[2]))
            E = Vector((sx * el[0], el[1], el[2]))
            W = Vector((sx * wr[0], wr[1], wr[2]))
            b.add(nh.tube([tuple(S), tuple(E), tuple(W), tuple(W + Vector((sx * 0.01, -0.02, -0.018)))],
                          [rr[0], rr[1], rr[2], rr[3]], sides=12), TOP)
            # palm/sole
            ang0 = fdir * sx
            fwd = Vector((math.sin(ang0), -math.cos(ang0), 0))
            P = W + Vector((0, 0, -0.022)) + fwd * 0.02
            b.add(nh.ellipsoid(tuple(P), (0.045, 0.045, 0.017)), TOP)
            spread = 1.25 if ntoe == 5 else 0.9
            for i in range(ntoe):
                a = ang0 + sx * (-spread / 2 + spread * i / (ntoe - 1))
                d = Vector((math.sin(a), -math.cos(a), 0))
                L = tl * (0.75 + 0.25 * math.sin(math.pi * (i + 0.5) / ntoe))
                base = P + d * 0.012
                tip = P + d * L + Vector((0, 0, -0.008))
                b.add(nh.tube([tuple(base + Vector((0, 0, 0.004))), tuple(tip)], [0.014, 0.009], sides=6,
                              scale_xy=(1.0, 0.7)), TOP)
                if ntoe == 4 and i < 3 or ntoe == 5 and i < 3:
                    claws.append((tip, d))
            # webbing between the hind toes
            if ntoe == 4:
                pts = []
                for i in range(ntoe):
                    a = ang0 + sx * (-spread / 2 + spread * i / (ntoe - 1))
                    pts.append(P + Vector((math.sin(a), -math.cos(a), 0)) * tl * 0.55)
                for p0, p1 in zip(pts, pts[1:]):
                    b.add(nh.tube([tuple(p0 + Vector((0, 0, -0.006))), tuple(p1 + Vector((0, 0, -0.006)))],
                                  [0.006, 0.006], sides=5, scale_xy=(1.0, 0.5)), TOP)
    fused = b.fuse(voxel=0.0095, smooth=3, smooth_factor=0.45, max_tris=17500)
    fused.normal_update()
    # osteoderm rows on the back: keeled scutes in transverse rows, strongest on the paravertebral rows
    for v in fused.verts:
        p, n = v.co, v.normal
        if n.z < 0.45 or p.y < -0.78 or p.y > 0.15:
            continue
        _, cz, w, up, _ = row_at(p.y)
        if p.z < cz + up * 0.4:
            continue
        col_i = abs(p.x) / 0.034
        u = col_i - math.floor(col_i)
        vv = (p.y + 0.78) / 0.046
        vf = vv - math.floor(vv)
        keel = max(0.0, 1 - abs(u - 0.5) * 2.6) * max(0.0, 1 - abs(vf - 0.5) * 2.2)
        rowk = 1.0 if col_i < 2 else (0.7 if col_i < 4 else 0.35)
        v.co.z += 0.010 * keel * rowk * n.z
    fused.normal_update()
    col = fused.loops.layers.color.get("Col")
    for f in fused.faces:
        for l in f.loops:
            p, n = l.vert.co, l.vert.normal
            _, cz, w, up, dn = row_at(p.y)
            c = nh.lerp(BELLY, TOP, nh.smoothstep(-0.45, 0.15, n.z))
            # pale bands down the flanks and tail, as in broad-snouted and black caimans
            if p.y > -0.55 and n.z > -0.35:
                band = 0.5 + 0.5 * math.sin((p.y + 0.55) * 21)
                flank = nh.smoothstep(0.75, 0.2, n.z) * (0.6 if p.y < 0.1 else 1.0)
                c = nh.lerp(c, LIGHT, 0.55 * flank * nh.smoothstep(0.55, 0.9, band))
                c = nh.lerp(c, BAND, 0.35 * nh.smoothstep(0.3, 0.05, band) * (1 - flank * 0.5))
            # dark blotches on the jaws
            if p.y < SKULL_BACK and abs(n.z) < 0.6:
                c = nh.lerp(c, BAND, 0.35 * max(0.0, noise.noise(p * 30)))
            c = nh.lerp(c, BAND, 0.25 * max(0.0, noise.noise(p * 18)))
            # the mouth line along the jaws
            if p.y < SKULL_BACK + 0.02 and abs(n.z) < 0.75:
                gum = cz - dn * 0.18
                c = nh.lerp(c, MOUTH, 0.9 * nh.smoothstep(0.008, 0.002, abs(p.z - gum)))
            l[col] = (c[0], c[1], c[2], 1.0)
    mb = nh.MeshBuilder()
    mb.add(fused)
    # teeth: a few big upper teeth showing along the jaw margin (caimans show the 4th lower too)
    for i in range(11):
        y = -1.27 + 0.30 * i / 10
        _, cz, w, up, dn = row_at(y)
        gum = cz - dn * 0.18
        for sx in (-1, 1):
            x = sx * (w * 0.96)
            ln = 0.022 if i in (1, 3, 6) else 0.013
            mb.add(nh.tube([(x, y, gum + 0.006), (x * 1.03, y, gum - ln)], [0.0065, 0.0], sides=5), TOOTH)
    for sx in (-1, 1):
        x = sx * (row_at(-1.2)[2] * 0.97)
        mb.add(nh.tube([(x, -1.2, row_at(-1.2)[1] - 0.03), (x * 1.04, -1.2, row_at(-1.2)[1] + 0.008)], [0.007, 0.0], sides=5), TOOTH)
    for sx in (-1, 1):
        e = Vector((sx * 0.058, -0.992, top_z(-0.99, 0.045) + 0.004))
        mb.add(nh.ellipsoid(tuple(e), (0.016, 0.020, 0.012), subdivisions=2), EYE)
        mb.add(nh.ellipsoid((e.x + sx * 0.008, e.y - 0.002, e.z + 0.002), (0.006, 0.003, 0.011), subdivisions=1), PUPIL)
        # nostrils on the narial bulge
        mb.add(nh.ellipsoid((sx * 0.012, -1.255, top_z(-1.245) + 0.008), (0.007, 0.009, 0.004), subdivisions=1), MOUTH)
    for tip, d in claws:
        mb.add(nh.tube([tuple(tip), tuple(tip + d * 0.022 + Vector((0, 0, -0.008)))], [0.006, 0.0], sides=5), CLAW)
    obj = mb.to_object("PurussaurusBrasiliensis")
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, "PurussaurusBrasiliensis", ground=(0.35, 0.38, 0.28), views=((35, 25), (-90, 8), (10, 60)))
