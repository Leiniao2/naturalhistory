"""
Procedural Mourasuchus arendsi (Middle-Late Miocene of the Amazon and Orinoco basins,
Brazil and Venezuela), the "duck-faced" caiman.

A caimanine with an extremely long, broad and very flat skull: the snout tapers only
slightly from the flared back of the skull to the broadly rounded, spatulate tip, paper-thin in side
view and lined with ~40 small uniform teeth a side; small eyes sit on the flat skull table at
the back; the slender U-shaped lower jaws enclose a soft throat (a possible gular pouch). The
body is a typical caiman's: wide, resting on its belly, short sprawling legs, rows of keeled
osteoderms, and a long, deep, double-crested tail about half the total length.

Proportions from the skeletal reconstructions of CIAAP-1297 (holotype of M. arendsi) and
IVIC-P-2907 (Wikimedia "Mourasuchus specimens") and Reindl 2022: skull ~0.22 of total
length, forelimb at 0.30, hip at 0.51, tail ~0.49. In dorsal view (M. pattersoni holotype
skull) the skull is a long trapezoid: ~0.27 of its length wide near the rounded tip, ~0.33
mid-snout and ~0.45 across the flared back corners, with small orbits close together on the
skull table.

Built as one lofted tube from snout to tail with fused legs, sculpted osteoderms and crisp
teeth, eyes and claws (lofting and sculpting adapted from american_alligator.py).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/mourasuchus_arendsi.py -- [--render out.png --views side,top]

Output: Assets/Resources/Models/Species/MourasuchusArendsi.fbx
"""

import math
import sys
from pathlib import Path

import bmesh
from mathutils import Vector, noise
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402

NAME = "MourasuchusArendsi"
VOXEL = 0.019

# Body profile along Y (snout at -Y): centre height, half-width, half-height.
#        tip    bill                         skull table  neck   shoulder      hip           tail
KEY_Y = [-1.55, -1.42, -1.28, -1.14, -1.02, -0.93, -0.85, -0.765, -0.56, -0.30, -0.02, 0.18, 0.42, 0.75, 1.08, 1.38, 1.62]
KEY_W = [0.094, 0.100, 0.108, 0.115, 0.125, 0.150, 0.162, 0.128, 0.225, 0.285, 0.290, 0.250, 0.165, 0.102, 0.062, 0.034, 0.016]
KEY_H = [0.022, 0.024, 0.027, 0.031, 0.038, 0.050, 0.064, 0.078, 0.120, 0.140, 0.142, 0.134, 0.118, 0.098, 0.072, 0.046, 0.022]
KEY_Z = [0.078, 0.080, 0.084, 0.088, 0.093, 0.100, 0.108, 0.115, 0.128, 0.132, 0.132, 0.128, 0.116, 0.096, 0.074, 0.056, 0.040]
SNOUT_TIP = -1.55
TIP_DEPTH = 0.70          # the bill ends in a broad, slightly flattened curve
HEAD_BACK = -0.84         # back of the skull table

# Palette: caiman olive-grey above with dark cross-bands, pale yellowish below (inferred from Caiman)
BACK = (0.215, 0.225, 0.160)
BACK_LIGHT = (0.380, 0.380, 0.280)
GROOVE = (0.070, 0.075, 0.055)
FLANK = (0.330, 0.330, 0.235)
LOW_FLANK = (0.530, 0.505, 0.370)
BELLY = (0.780, 0.740, 0.580)
BELLY_LINE = (0.550, 0.515, 0.390)
JAW = (0.620, 0.590, 0.440)
BAND = (0.140, 0.145, 0.100)
TOOTH = (0.880, 0.840, 0.700)
CLAW = (0.110, 0.095, 0.075)


def interp(ys, vs, y):
    if y <= ys[0]:
        return vs[0]
    if y >= ys[-1]:
        return vs[-1]
    for i in range(len(ys) - 1):
        if ys[i] <= y <= ys[i + 1]:
            t = (y - ys[i]) / (ys[i + 1] - ys[i])
            t = t * t * (3 - 2 * t) * 0.5 + t * 0.5  # soften the kinks
            return vs[i] + (vs[i + 1] - vs[i]) * t
    return vs[-1]


def cx(y):
    """Lateral S-curve of the spine; the tail sweeps off to one side."""
    s = max(0.0, (y - 0.15) / 1.5)
    return 0.03 * math.sin(2.0 * (y + 1.6)) + 0.22 * s * s


def W(y):
    return interp(KEY_Y, KEY_W, y)


def H(y):
    return interp(KEY_Y, KEY_H, y)


def CZ(y):
    return interp(KEY_Y, KEY_Z, y)


def belly_factor(y):
    # flat-bottomed torso and head, round tail
    return 0.85 + 0.15 * nh.smoothstep(0.25, 0.65, y)


def section_power(y):
    if y < -0.86:
        return 2.6   # flat duck-bill: a thin, wide ellipse with a gently domed top
    if y > 0.45:
        return 2.0   # oval, laterally flattened tail
    return 2.3


def ring_point(y, a, w, h, z, p):
    u, v = math.cos(a), math.sin(a)
    ex = 2.0 / p
    px = cx(y) + w * math.copysign(abs(u) ** ex, u)
    pz = z + h * math.copysign(abs(v) ** ex, v) * (belly_factor(y) if v < 0 else 1.0)
    return Vector((px, y, pz))


def body_loft(sides=48):
    """One closed tube from the rounded snout tip to the tail tip."""
    bm = bmesh.new()
    rings = []
    r = W(SNOUT_TIP)
    # U-shaped snout: a semicircle in top view
    tip_y = SNOUT_TIP - TIP_DEPTH * r
    rings.append([bm.verts.new(Vector((cx(tip_y), tip_y, CZ(SNOUT_TIP) - 0.004)))])
    for phi_deg in (78, 64, 50, 36, 22, 10):
        phi = math.radians(phi_deg)
        y = SNOUT_TIP - TIP_DEPTH * r * math.sin(phi)
        w = r * math.cos(phi)
        h = H(SNOUT_TIP) * math.cos(phi) ** 0.45
        rings.append([bm.verts.new(ring_point(y, k / sides * math.tau, w, h, CZ(SNOUT_TIP), section_power(y)))
                      for k in range(sides)])
    y = SNOUT_TIP
    while y < 1.60:
        rings.append([bm.verts.new(ring_point(y, k / sides * math.tau, W(y), H(y), CZ(y), section_power(y)))
                      for k in range(sides)])
        y += 0.014
    rings.append([bm.verts.new(Vector((cx(1.66), 1.66, CZ(1.62))))])

    for a, b in zip(rings, rings[1:]):
        if len(a) == 1:
            for k in range(sides):
                bm.faces.new([a[0], b[(k + 1) % sides], b[k]])
        elif len(b) == 1:
            for k in range(sides):
                bm.faces.new([a[k], a[(k + 1) % sides], b[0]])
        else:
            for k in range(sides):
                j = (k + 1) % sides
                bm.faces.new([a[k], a[j], b[j], b[k]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def foot(body, s, palm, toes, toe_len, toe_r, webbed):
    """Flat palm with toes fanned out from it (angles in degrees from -Y toward the outside)."""
    px, py, pz = palm
    body.add(nh.ellipsoid((px, py, pz), (0.052, 0.058, 0.022), subdivisions=3), FLANK)
    tips = []
    for ang, length in zip(toes, toe_len):
        a = math.radians(ang)
        d = Vector((s * math.sin(a), -math.cos(a), 0.0))
        base = Vector((px, py, pz)) + d * 0.025
        mid = base + d * length * 0.55 + Vector((0, 0, -0.004))
        tip = base + d * length + Vector((0, 0, -0.008))
        body.add(nh.tube([base, mid, tip], [toe_r, toe_r * 0.85, toe_r * 0.62], sides=10), FLANK)
        tips.append((tip, d))
    if webbed:
        # webbing between the toes, a little over half way out
        pts = [Vector((px, py, pz))]
        for ang, length in zip(toes, toe_len):
            a = math.radians(ang)
            d = Vector((s * math.sin(a), -math.cos(a), 0.0))
            pts.append(Vector((px, py, pz)) + d * (0.025 + length * 0.62))
        outline = [(p.x, p.y, pz - 0.004) for p in pts]
        if s < 0:
            outline = [outline[0]] + list(reversed(outline[1:]))
        body.add(nh.flat_panel(outline, thickness=0.036), FLANK)
    return tips


def local(co):
    y = co.y
    w, h, z = max(W(y), 1e-3), max(H(y), 1e-3), CZ(y)
    u = (co.x - cx(y)) / w
    v = (co.z - z) / h
    return u, v


def frac(x):
    return x - math.floor(x)


def plate(phase, gap=0.16):
    """1 inside a scute, 0 in the groove between scutes (phase 0..1 along the row)."""
    d = 0.5 - abs(phase - 0.5)
    return nh.smoothstep(0.0, gap, d)


def scute_field(co, u, v):
    """Returns (height 0..1, groove 0..1) of the dorsal armour at this point."""
    y = co.y
    if v < 0.25 or abs(u) > 0.95:
        return 0.0, 0.0
    top = nh.smoothstep(0.25, 0.55, v)
    # nuchal scutes: two pairs of big ones just behind the skull
    if -0.82 < y < -0.66:
        best = 0.0
        for yc, rows in ((-0.775, (0.17, 0.42)), (-0.705, (0.16, 0.40))):
            for u0 in rows:
                for sgn in (-1, 1):
                    d = ((u - sgn * u0) / 0.13) ** 2 + ((y - yc) / 0.028) ** 2
                    best = max(best, math.exp(-d * 1.6) * 1.3)
        return best * top, 0.0
    if y < -0.66 or y > 1.64:
        return 0.0, 0.0
    if y < 0.40:
        period = 0.07
        phase = frac((y + 0.66) / period)
        rows = (0.08, 0.25, 0.42, 0.58, 0.73)
        width = 0.058
        along = plate(phase)
        best, cover = 0.0, 0.0
        for i, u0 in enumerate(rows):
            for sgn in (-1, 1):
                du = (u - sgn * u0) / width
                across = math.exp(-du * du)
                keel = math.exp(-(du / 0.4) ** 2)
                amp = 1.0 - 0.13 * i
                best = max(best, amp * along * (0.45 * across + 0.8 * keel))
                cover = max(cover, across)
        # dark seams both between transverse rows and between neighbouring scutes in a row
        groove = max(1.0 - along, 0.7 * nh.smoothstep(0.55, 0.15, cover))
        return best * top, groove * top
    # tail: tall crest scutes, a double row then a single row toward the tip
    period = 0.058
    phase = frac((y - 0.40) / period)
    along = plate(phase, gap=0.2)
    shrink = 1.0 - 0.6 * nh.smoothstep(0.40, 1.62, y)
    if y < 1.05:
        rows = (0.42,)
        best = 0.0
        for sgn in (-1, 1):
            du = (u - sgn * rows[0]) / 0.16
            best = max(best, math.exp(-du * du))
    else:
        du = u / 0.22
        best = math.exp(-du * du)
    # pointed plates: highest at the back edge of each scute
    point = 0.55 + 0.45 * phase
    return 2.5 * shrink * best * along * point * top, (1.0 - along) * top


def lip_line(co, u, v):
    """Distance-ish to the jaw line on the side of the head (0 = on the line)."""
    y = co.y
    if y > HEAD_BACK or abs(u) < 0.45:
        return 1.0, 0.0
    h = H(min(max(y, SNOUT_TIP), HEAD_BACK))
    zj = jaw_z(y)
    d = abs(co.z - zj) / max(0.25 * h, 0.006)
    return d, zj


def jaw_z(y):
    yy = min(max(y, SNOUT_TIP - 0.08), HEAD_BACK)
    z = CZ(min(max(yy, SNOUT_TIP), HEAD_BACK))
    h = H(min(max(yy, SNOUT_TIP), HEAD_BACK))
    # the line curves up slightly at the back of the jaw (the "smile")
    back = nh.smoothstep(-1.02, -0.88, yy)
    return z - 0.10 * h + back * 0.25 * h


def sculpt(bm):
    """Displace the fused body along its normals and paint it."""
    bm.normal_update()
    col = bm.loops.layers.color.get("Col") or bm.loops.layers.color.new("Col")
    disp = {}
    paint = {}
    for vert in bm.verts:
        co = vert.co.copy()
        n = vert.normal.copy()
        u, v = local(co)
        y = co.y
        on_body = abs(u) < 1.12 and -1.3 < v < 1.4
        sc, groove = scute_field(co, u, v) if on_body else (0.0, 0.0)
        pebble = noise.noise(co * 42.0)
        coarse = noise.noise(co * 9.0 + Vector((3.1, 1.7, 0.4)))
        d = 0.0
        d += 0.017 * sc
        d -= 0.004 * groove
        d += 0.0035 * pebble
        # lip line groove on the side of the head
        ld, _ = lip_line(co, u, v)
        if ld < 1.0:
            d -= 0.007 * (1.0 - ld)
        # rectangular belly scales
        belly_t = nh.smoothstep(-0.25, -0.6, v) if on_body else (nh.smoothstep(-0.2, -0.7, n.z))
        line = 0.0
        if belly_t > 0.0 and y > -0.76:
            gx = frac((co.x - cx(y)) / 0.042)
            gy = frac(y / 0.034)
            line = max(1.0 - nh.smoothstep(0.0, 0.12, min(gx, 1 - gx)),
                       1.0 - nh.smoothstep(0.0, 0.12, min(gy, 1 - gy)))
            d -= 0.0025 * line * belly_t
        # head: bumpy skin and pressure-receptor dots on the snout
        if y < HEAD_BACK:
            d += 0.0025 * noise.noise(co * 28.0)
        disp[vert] = n * d

        # ---- colour
        if on_body:
            t_back = nh.smoothstep(-0.05, 0.5, v + 0.08 * coarse)
            t_low = nh.smoothstep(0.05, -0.28, v + 0.08 * coarse)
            t_belly = nh.smoothstep(-0.26, -0.52, v + 0.06 * coarse)
        else:
            t_back = nh.smoothstep(0.0, 0.7, n.z)
            t_low = nh.smoothstep(0.1, -0.3, n.z)
            t_belly = nh.smoothstep(-0.3, -0.75, n.z)
        c = nh.lerp(nh.lerp(FLANK, LOW_FLANK, t_low), BACK, t_back)
        c = nh.lerp(c, BACK_LIGHT, min(1.0, sc * 0.55) * t_back)
        c = nh.lerp(c, GROOVE, 0.75 * groove * t_back)
        # irregular darker blotches on the back
        c = nh.lerp(c, GROOVE, 0.35 * nh.smoothstep(0.2, 0.6, coarse) * t_back)
        # tail: faint pale bands on the sides and top
        if y > -0.6:
            band = 0.5 + 0.5 * math.sin((y - 0.3) / 0.21 * math.tau)
            c = nh.lerp(c, BAND, 0.35 * nh.smoothstep(0.65, 1.0, band) * (1.0 - t_belly))
        # lower jaw is paler
        if y < HEAD_BACK and on_body:
            zj = jaw_z(y)
            below = nh.smoothstep(zj + 0.004, zj - 0.012, co.z)
            c = nh.lerp(c, JAW, below)
            if ld < 1.0:
                c = nh.lerp(c, GROOVE, 0.85 * (1.0 - ld))
            # tiny dark sensory dots along the snout
            if noise.noise(co * 60.0) > 0.42:
                c = nh.lerp(c, GROOVE, 0.5)
        c = nh.lerp(c, BELLY, t_belly)
        c = nh.lerp(c, BELLY_LINE, 0.7 * line * t_belly)
        k = 0.88 + 0.22 * (0.5 + 0.5 * pebble) * (1.0 - 0.5 * t_belly)
        paint[vert] = (c[0] * k, c[1] * k, c[2] * k)

    for vert, dv in disp.items():
        vert.co += dv
    bm.normal_update()
    for f in bm.faces:
        f.smooth = True
        for l in f.loops:
            c = paint[l.vert]
            l[col] = (c[0], c[1], c[2], 1.0)
    return bm


def drop_islands(bm, min_verts=200):
    """Removes stray voxel fragments (e.g. where the tail tip gets thinner than a voxel)."""
    seen = set()
    for start in bm.verts:
        if start in seen:
            continue
        part, stack = [], [start]
        seen.add(start)
        while stack:
            v = stack.pop()
            part.append(v)
            for e in v.link_edges:
                o = e.other_vert(v)
                if o not in seen:
                    seen.add(o)
                    stack.append(o)
        if len(part) < min_verts:
            bmesh.ops.delete(bm, geom=part, context="VERTS")


# ---------------------------------------------------------------- crisp details

class Surface:
    def __init__(self, bm):
        self.tree = BVHTree.FromBMesh(bm)

    def hit(self, origin, direction):
        loc, normal, _i, _d = self.tree.ray_cast(Vector(origin), Vector(direction).normalized())
        return loc, normal


def cone(base, tip, r, sides=8):
    return nh.tube([base, tip], [r, 0.0], sides=sides)


def claws(mb, tips):
    for tip, d in tips:
        base = tip - d * 0.008 + Vector((0, 0, 0.004))
        end = tip + d * 0.026 + Vector((0, 0, -0.007))
        mb.add(nh.tube([base, base + d * 0.014, end], [0.0085, 0.0065, 0.0], sides=8), CLAW)


# ---------------------------------------------------------------- build / preview



def limbs(body):
    """Short sprawling caiman legs: elbows and knees out to the side, feet flat."""
    claw_tips = []
    for s in (-1, 1):
        y0 = -0.58
        c = cx(y0)
        sh = Vector((c + s * 0.16, y0, 0.125))
        el = Vector((c + s * 0.35, y0 - 0.04, 0.082))
        wr = Vector((c + s * 0.40, y0 - 0.14, 0.035))
        body.add(nh.tube([sh, (sh + el) / 2 + Vector((0, 0, 0.012)), el], [0.074, 0.060, 0.050], sides=16), FLANK)
        body.add(nh.ellipsoid(el, (0.050, 0.048, 0.046), subdivisions=2), FLANK)
        body.add(nh.tube([el, (el + wr) / 2, wr], [0.048, 0.041, 0.034], sides=14), FLANK)
        palm = (wr.x + s * 0.012, wr.y - 0.045, 0.022)
        claw_tips += foot(body, s, palm, toes=(-30, -10, 10, 32, 56), toe_len=(0.066, 0.080, 0.085, 0.078, 0.058),
                          toe_r=0.022, webbed=False)[:3]

        y1 = 0.15
        c = cx(y1)
        hip = Vector((c + s * 0.15, y1, 0.120))
        kn = Vector((c + s * 0.40, y1 - 0.09, 0.100))
        an = Vector((c + s * 0.46, y1 + 0.07, 0.035))
        body.add(nh.tube([hip, (hip + kn) / 2 + Vector((0, 0, 0.018)), kn], [0.102, 0.085, 0.064], sides=16), FLANK)
        body.add(nh.ellipsoid(kn, (0.060, 0.058, 0.056), subdivisions=2), FLANK)
        body.add(nh.tube([kn, (kn + an) / 2, an], [0.058, 0.048, 0.040], sides=14), FLANK)
        palm = (an.x + s * 0.025, an.y - 0.03, 0.022)
        claw_tips += foot(body, s, palm, toes=(-5, 18, 40, 62), toe_len=(0.100, 0.115, 0.108, 0.086),
                          toe_r=0.023, webbed=True)[:3]
    return claw_tips


def head_parts(body):
    for s in (-1, 1):
        # small, low orbits on the flat skull table, close to its back edge
        y = -0.965
        top = CZ(y) + H(y)
        body.add(nh.ellipsoid((cx(y) + s * 0.058, y, top - 0.006), (0.030, 0.038, 0.020), subdivisions=3), BACK)
        # the squamosal corners of the skull table
        y = -0.865
        body.add(nh.ellipsoid((cx(y) + s * 0.135, y, CZ(y) + H(y) - 0.022), (0.042, 0.040, 0.026), subdivisions=2), BACK)
    # the big external naris at the bill tip, a low dome
    y = -1.535
    body.add(nh.ellipsoid((cx(y), y, CZ(y) + H(y) - 0.006), (0.048, 0.030, 0.010), subdivisions=3), BACK)
    # soft throat between the slender lower jaws (possible gular pouch), sagging a little
    y = -0.98
    body.add(nh.ellipsoid((cx(y), y, CZ(y) - 0.030), (0.088, 0.200, 0.030), subdivisions=3), JAW)


def teeth(mb, surf):
    """~40 small, uniform, conical teeth a side show along the closed bill."""
    spots = []
    c = Vector((cx(SNOUT_TIP), SNOUT_TIP, 0.0))
    for beta in (-70, -52, -35, -18, -6, 6, 18, 35, 52, 70):
        b = math.radians(beta)
        d = Vector((math.sin(b), -math.cos(b) * TIP_DEPTH, 0.0)).normalized()
        spots.append((c + d * 0.4, -d, SNOUT_TIP - 0.03))
    y = -1.54
    while y < -1.0:
        for s in (-1, 1):
            spots.append((Vector((cx(y) + s * 0.5, y, 0.0)), Vector((-s, 0.0, 0.0)), y))
        y += 0.0145
    for origin, direction, yy in spots:
        z = jaw_z(yy) + 0.002
        o = Vector((origin.x, origin.y, z))
        loc, normal = surf.hit(o, direction)
        if loc is None:
            continue
        length = 0.0105 + 0.002 * noise.noise(loc * 50.0)
        out = Vector((normal.x, normal.y, 0.0))
        out = out.normalized() if out.length > 1e-4 else Vector((0, 0, 0))
        base = loc - out * 0.002
        tip = loc + Vector((0, 0, -length)) + out * 0.003
        mb.add(cone(base, tip, 0.0042, sides=6), TOOTH)


def eyes(mb, surf):
    for s in (-1, 1):
        y = -0.97
        loc, _n = surf.hit((cx(y) + s * 0.062, y, 0.6), (0, 0, -1))
        centre = (loc if loc is not None else Vector((cx(y) + s * 0.062, y, CZ(y) + H(y)))) + Vector((0, 0, -0.004))
        look = Vector((s * 0.55, -0.35, 0.75)).normalized()
        side = look.cross(Vector((0, 0, 1))).normalized()

        def eye_col(co, n, centre=centre, look=look, side=side):
            d = (co - centre).normalized()
            k = d.dot(look)
            if k > 0.8 and abs((co - centre).dot(side)) < 0.003:
                return (0.02, 0.02, 0.015)          # vertical slit pupil
            if k > 0.5:
                return (0.55, 0.45, 0.14)           # yellowish iris (inferred from caimans)
            return (0.07, 0.07, 0.05)
        mb.add(nh.ellipsoid(centre, (0.0135, 0.016, 0.011), subdivisions=3), eye_col)


def nostrils(mb, surf):
    y = -1.545
    for s in (-1, 1):
        loc, _n = surf.hit((cx(y) + s * 0.018, y, 0.6), (0, 0, -1))
        if loc is None:
            continue
        mb.add(nh.ellipsoid(loc + Vector((0, 0, 0.001)), (0.0095, 0.007, 0.004), subdivisions=2), (0.02, 0.02, 0.015))


def build():
    body = nh.MeshBuilder()
    body.add(body_loft(), FLANK)
    claw_tips = limbs(body)
    head_parts(body)
    fused = body.fuse(voxel=VOXEL, smooth=5, smooth_factor=0.5, max_tris=16000)
    drop_islands(fused)
    fused = sculpt(fused)

    surf = Surface(fused)
    mb = nh.MeshBuilder()
    teeth(mb, surf)
    eyes(mb, surf)
    nostrils(mb, surf)
    claws(mb, claw_tips)
    mb.add(fused)
    obj = mb.to_object(NAME, roughness=0.55)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, NAME, ground=(0.35, 0.38, 0.28), views=((35, 25), (-90, 8), (10, 60)))
