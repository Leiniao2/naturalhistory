"""
Procedural Argentavis magnificens (Late Miocene of Argentina, ~9-6.8 Ma) soaring,
wings spread flat. A teratorn, the heaviest flying bird known (~70 kg), with a
wingspan of about 5-6 m (Ksepka 2014: 5.1-6.1 m) and a wing area of ~8 m2.

Built like a giant condor (the structure follows california_condor.py), since
teratorns were broad-winged soarers: long, broad, plank-like wings (span ~2.6x
the bill-to-tail length, mean chord ~1/6 of the span) with seven long primaries
splayed into upturned "fingers", a serrated trailing edge of secondaries, and a
short rounded tail. Teratorn traits: a big head for the body (the MEF mount and
Teratornis skulls) with a long, rather slender, eagle-like bill ending in a
strong hook and a wide gape; a fully feathered head and thick neck (following
the Wikipedia life restoration; whether the head was bare is unknown), stout
legs with large feet tucked under the tail.
Colour (inferred): grey-brown, darker flight feathers with pale edges, a pale
grey ruff and head, horn-orange bill with a dark hook, paler underwing coverts.
Large animal: high-detail fused body, ~20k triangles.

Usage:
  blender --background --python tools/blender/argentavis_magnificens.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ArgentavisMagnificens.fbx
Faces -Y, pivot at the body centre (flier). Bill to tail ~1.36, wingspan ~3.45.
"""

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh  # noqa: E402
import nh_model as nh  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

BROWN = (0.17, 0.13, 0.10)
BROWN_DARK = (0.08, 0.065, 0.055)
BROWN_PALE = (0.36, 0.30, 0.25)
EDGE = (0.52, 0.47, 0.42)        # pale feather fringes
GREY = (0.46, 0.43, 0.40)        # head and ruff
GREY_DARK = (0.30, 0.28, 0.26)
UNDER = (0.40, 0.35, 0.30)
BILL = (0.66, 0.52, 0.38)
BILL_TIP = (0.16, 0.14, 0.13)
EYE = (0.75, 0.62, 0.20)
LEG = (0.42, 0.40, 0.38)

WING_ROOT = 0.11
HAND_END = 1.36
WING_STATIONS = 40
CHORD = (0.0, 0.03, 0.09, 0.17, 0.26, 0.35, 0.45, 0.55, 0.65, 0.75, 0.84, 0.91, 0.96, 1.0)

LEADING = [(WING_ROOT, -0.25), (0.48, -0.33), (0.92, -0.33), (1.16, -0.29), (HAND_END, -0.22)]
TRAILING = [(WING_ROOT, 0.31), (0.48, 0.31), (0.92, 0.27), (1.16, 0.20), (HAND_END, 0.10)]
THICKNESS = [(WING_ROOT, 0.095), (0.55, 0.055), (1.0, 0.034), (HAND_END, 0.02)]


def interp(keys, x):
    for (x0, v0), (x1, v1) in zip(keys, keys[1:]):
        if x <= x1:
            s = nh.smoothstep(x0, x1, x) if x1 > x0 else 1.0
            return v0 + (v1 - v0) * s
    return keys[-1][1]


def dihedral(x):
    """Flat soaring wing with a slight lift toward the hand."""
    return 0.03 * x + 0.03 * nh.smoothstep(0.75, HAND_END, x)


def airfoil(c):
    return min(1.0, 2.6 * math.sqrt(c) * (1.0 - c) ** 1.2)


def serration(x):
    """Secondary feather tips: rounded teeth along the inner trailing edge."""
    period = 0.08
    s = (x - WING_ROOT) / period
    tooth = 1.0 - abs(math.sin(math.pi * s)) ** 0.6
    return -0.03 * tooth * (1 - nh.smoothstep(1.0, 1.2, x))


def loft(rings, cap_start=True, cap_end=True):
    """Bridges a list of equal-length closed vertex rings (lists of Vectors)."""
    bm = bmesh.new()
    vrings = [[bm.verts.new(p) for p in ring] for ring in rings]
    n = len(vrings[0])
    for a, b in zip(vrings, vrings[1:]):
        for k in range(n):
            j = (k + 1) % n
            bm.faces.new([a[k], a[j], b[j], b[k]])
    if cap_start:
        bm.faces.new(list(reversed(vrings[0])))
    if cap_end:
        bm.faces.new(vrings[-1])
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def wing_frac(x, y):
    """(span fraction, chord fraction) of a point on the inner wing, for colouring."""
    ax = abs(x)
    yl, yt = interp(LEADING, ax), interp(TRAILING, ax)
    c = (y - yl) / (yt - yl) if yt != yl else 0.0
    return (ax - WING_ROOT) / (HAND_END - WING_ROOT), c


def wing_color(co, n):
    t, c = wing_frac(co.x, co.y)
    feather = abs(math.sin(abs(co.x) * math.pi / 0.08))      # one stripe per secondary
    grain = max(0.0, noise.noise(Vector((co.x * 14.0, co.y * 40.0, 0.7))))
    if n.z >= 0:
        col = nh.lerp(BROWN, BROWN_PALE, grain * 0.4)
        # rows of coverts: scalloped pale fringes across the front half
        rows = 0.5 + 0.5 * math.sin(c * 40.0 + math.sin(abs(co.x) * 40.0) * 0.6)
        col = nh.lerp(col, EDGE, rows ** 6 * (1 - nh.smoothstep(0.35, 0.5, c)) * 0.45)
        # flight feathers darker, with pale tips and dark shafts
        ff = nh.smoothstep(0.5, 0.6, c)
        col = nh.lerp(col, BROWN_DARK, ff * 0.6)
        col = nh.lerp(col, EDGE, ff * nh.smoothstep(0.86, 0.97, c) * 0.35)
        return nh.lerp(col, BROWN_DARK, (1 - feather) ** 10 * 0.5 * ff)
    # underside: paler coverts, dark flight feathers
    cov = (1 - nh.smoothstep(0.42, 0.55, c)) * (1 - 0.5 * nh.smoothstep(0.5, 1.0, t))
    col = nh.lerp(BROWN_DARK, BROWN, grain * 0.5)
    col = nh.lerp(col, nh.lerp(UNDER, EDGE, grain * 0.5), cov * 0.85)
    return nh.lerp(col, BROWN_DARK, (1 - feather) ** 10 * 0.4 * (1 - cov))


def make_wing(side):
    rings = []
    for i in range(WING_STATIONS + 1):
        u = i / WING_STATIONS
        x = WING_ROOT + (HAND_END - WING_ROOT) * u
        yl = interp(LEADING, x)
        yt = interp(TRAILING, x) + serration(x)
        th = interp(THICKNESS, x)
        z0 = dihedral(x)
        top = [(c, z0 + th * airfoil(c)) for c in CHORD]
        bottom = [(c, z0 - th * 0.3 * airfoil(c)) for c in reversed(CHORD[1:-1])]
        rings.append([Vector((side * x, yl + (yt - yl) * c, z)) for c, z in top + bottom])
    return loft(rings), wing_color


# ---------------------------------------------------------------- primaries

PRIMARIES = [
    # (base chord fraction on the hand, angle back from +X in degrees, length)
    (0.05, -13.0, 0.38),
    (0.20, -5.0, 0.46),
    (0.34, 3.0, 0.49),
    (0.48, 11.0, 0.48),
    (0.62, 20.0, 0.45),
    (0.76, 30.0, 0.39),
    (0.92, 43.0, 0.34),
]


def primary(side, chord_frac, angle, length, stations=8):
    x0 = HAND_END - 0.12
    yl, yt = interp(LEADING, x0), interp(TRAILING, x0)
    base = Vector((x0, yl + (yt - yl) * chord_frac, dihedral(x0) + 0.006))
    a = math.radians(angle)
    fwd = Vector((math.cos(a), math.sin(a), 0.0))
    perp = Vector((-math.sin(a), math.cos(a), 0.0))   # toward the trailing side of the feather
    rings = []
    for k in range(stations + 1):
        s = k / stations
        # emarginated feather: narrow near the base, broad in the middle, rounded tip
        w = 0.094 * (0.78 + 0.3 * math.sin(math.pi * min(1.0, s * 1.2))) * (1 - max(0.0, (s - 0.78) / 0.22) ** 2 * 0.8)
        th = 0.013 * (1 - 0.7 * s)
        p = base + fwd * (length * s) + Vector((0, 0, 0.16 * length * s * s))   # tips curl upward
        twist = 0.25 * s
        ring = []
        for c, h in ((0.0, 0.0), (0.2, 0.7), (0.55, 1.0), (1.0, 0.0), (0.55, -0.6), (0.2, -0.5)):
            q = p + perp * (w * (c - 0.3)) + Vector((0, 0, th * h + twist * w * (0.3 - c) * 0.5))
            ring.append(Vector((side * q.x, q.y, q.z)))
        if side < 0:
            ring.reverse()
        rings.append(ring)

    def color(co, n):
        s = (abs(co.x) - x0) / (length * math.cos(a) + 1e-6)
        shaft = 1 - nh.smoothstep(0.0, 0.006, abs((Vector((abs(co.x), co.y, 0)) - base).dot(perp) + 0.3 * 0.094 * 0.2))
        col = nh.lerp(BROWN_DARK, (0.05, 0.045, 0.04), nh.smoothstep(0.3, 1.0, s) * 0.8)
        return nh.lerp(col, BROWN_PALE, shaft * 0.4)
    return loft(rings), color


# ---------------------------------------------------------------- body

def body_shells():
    s = []
    # deep keel-chested torso tapering into the tail base
    ys = [-0.30, -0.22, -0.10, 0.04, 0.18, 0.30, 0.40]
    rs = [0.11, 0.16, 0.185, 0.185, 0.16, 0.11, 0.065]
    zs = [0.0, 0.0, -0.01, -0.01, 0.0, 0.01, 0.015]
    s.append(nh.tube([(0, y, z) for y, z in zip(ys, zs)], rs, sides=20, scale_xy=(1.0, 0.82)))
    # breast and wing roots
    s.append(nh.ellipsoid((0, -0.15, -0.05), (0.15, 0.17, 0.13), subdivisions=3))
    for sx in (-1, 1):
        s.append(nh.ellipsoid((sx * 0.13, -0.02, 0.02), (0.085, 0.21, 0.065), subdivisions=3))
    # thick, fully feathered neck into a large head
    neck = [(0, -0.27, 0.02), (0, -0.35, 0.03), (0, -0.42, 0.035), (0, -0.47, 0.04)]
    s.append(nh.tube(neck, [0.095, 0.078, 0.07, 0.068], sides=14))
    # big, long-skulled head (teratorn skulls are long and narrow, eagle-like)
    s.append(nh.ellipsoid((0, -0.515, 0.045), (0.068, 0.10, 0.072), subdivisions=3))
    # bill base / cere: deep and wide at the gape
    s.append(nh.ellipsoid((0, -0.595, 0.035), (0.045, 0.06, 0.05), subdivisions=2))
    # stout legs tucked back under the tail coverts
    for sx in (-1, 1):
        s.append(nh.tube([(sx * 0.075, 0.12, -0.11), (sx * 0.08, 0.26, -0.13), (sx * 0.075, 0.36, -0.11)],
                         [0.05, 0.038, 0.03], sides=10))
    return s


HEAD_Y = -0.30   # where the pale grey head and neck begin (hidden by the ruff)


def body_color(co, n):
    grain = max(0.0, noise.noise(co * 35.0))
    if co.y < HEAD_Y and co.z > -0.10:
        # feathered head: pale grey, darker crown and a dusky line around the eye
        col = nh.lerp(GREY, GREY_DARK, grain * 0.5)
        col = nh.lerp(col, GREY_DARK, nh.smoothstep(0.07, 0.11, co.z) * 0.5)
        streak = 0.5 + 0.5 * math.sin(co.y * 160.0 + noise.noise(co * 25.0) * 3.0)
        return nh.lerp(col, BROWN_PALE, streak * 0.25 * (1 - nh.smoothstep(-0.40, -0.48, co.y)))
    if co.z < -0.105 and abs(co.x) > 0.04 and co.y > 0.31:
        return LEG
    col = nh.lerp(BROWN, BROWN_PALE, grain * 0.5)
    # scaled pale fringes on the back and breast feathers
    scal = 0.5 + 0.5 * math.sin(co.y * 70.0 + math.sin(co.x * 60.0) * 1.2)
    col = nh.lerp(col, EDGE, scal ** 8 * 0.3)
    return nh.lerp(col, nh.lerp(UNDER, BROWN, 0.4), nh.smoothstep(0.2, -0.8, n.z) * 0.5)


def ruff(rng):
    """Soft collar of pale lanceolate feathers around the neck base."""
    shells = []
    centre = Vector((0, -0.28, 0.02))
    for row, (dy, rad, length, count) in enumerate(((0.0, 0.085, 0.075, 26), (0.03, 0.11, 0.065, 22))):
        for k in range(count):
            a = (k + 0.5 * row) / count * math.tau
            radial = Vector((math.cos(a), 0.0, math.sin(a) * 0.9))
            if radial.z < -0.7:
                continue
            base = centre + Vector((0, dy, 0)) + radial * rad
            d = (radial * 0.3 + Vector((0, 0.95, 0))).normalized()
            L = length * rng.uniform(0.75, 1.15)
            tip = base + d * L + Vector((rng.uniform(-0.01, 0.01), 0, rng.uniform(-0.01, 0.01)))
            shells.append(nh.tube([base - d * 0.02, base.lerp(tip, 0.45), tip], [0.03, 0.024, 0.0], sides=5,
                                  scale_xy=(1.0, 0.5)))
    return shells


def bill():
    """Long, laterally narrow, eagle-like bill (Teratornis skulls): deep at the base, a strong downturned hook."""
    pts = [(0, -0.61, 0.04), (0, -0.66, 0.042), (0, -0.70, 0.038), (0, -0.735, 0.026), (0, -0.752, 0.004),
           (0, -0.752, -0.018), (0, -0.742, -0.032)]
    return nh.tube(pts, [0.046, 0.04, 0.033, 0.025, 0.017, 0.008, 0.0], sides=12, scale_xy=(0.62, 1.0))


def lower_jaw():
    """Lower mandible under the hook, with a long gape line back under the eye."""
    pts = [(0, -0.58, 0.005), (0, -0.64, 0.006), (0, -0.69, 0.006), (0, -0.725, 0.006)]
    return nh.tube(pts, [0.03, 0.024, 0.017, 0.006], sides=10, scale_xy=(0.75, 0.6))


def bill_color(co, n):
    col = nh.lerp(BILL, (0.62, 0.42, 0.26), nh.smoothstep(-0.62, -0.60, co.y))
    return nh.lerp(col, BILL_TIP, nh.smoothstep(-0.70, -0.735, co.y))


def tail():
    """Short, slightly rounded tail: a fanned panel with rounded feather tips."""
    outline = [(-0.10, 0.37, 0.015), (0.10, 0.37, 0.015), (0.16, 0.54, 0.012)]
    n = 32
    for k in range(n + 1):
        x = 0.16 - 0.32 * k / n
        y = 0.575 - 0.04 * (x / 0.16) ** 2 + 0.014 * abs(math.sin(math.pi * (x + 0.16) / 0.053)) ** 0.5
        outline.append((x, y, 0.01))
    outline.append((-0.16, 0.54, 0.012))
    return nh.flat_panel(outline, thickness=0.024)


def tail_color(co, n):
    feather = abs(math.sin(co.x * math.pi / 0.053))
    col = nh.lerp(BROWN, BROWN_DARK, nh.smoothstep(0.42, 0.58, co.y) * 0.7)
    return nh.lerp(col, EDGE, (1 - feather) ** 8 * 0.35)


def build():
    rng = random.Random(11)
    parts = nh.MeshBuilder()
    for shell in body_shells():
        parts.add(shell, BROWN)
    body = parts.fuse(voxel=0.0135, smooth=6, smooth_factor=0.5, max_tris=9000)

    mb = nh.MeshBuilder()
    mb.add(body, body_color)
    mb.add(bill(), bill_color)
    mb.add(lower_jaw(), lambda co, n: nh.lerp(BILL, (0.6, 0.42, 0.28), 0.4))
    for sx in (-1, 1):
        # eye under a bony brow, set well forward on the long skull
        mb.add(nh.ellipsoid((sx * 0.056, -0.555, 0.062), (0.012, 0.015, 0.012), subdivisions=2), EYE)
        mb.add(nh.ellipsoid((sx * 0.062, -0.557, 0.062), (0.006, 0.007, 0.007), subdivisions=1), (0.02, 0.02, 0.02))
        mb.add(nh.ellipsoid((sx * 0.05, -0.556, 0.078), (0.02, 0.03, 0.008), subdivisions=2), GREY_DARK)
        mb.add(nh.ellipsoid((sx * 0.018, -0.615, 0.058), (0.006, 0.011, 0.005), subdivisions=1), (0.25, 0.16, 0.1))
    for shell in ruff(rng):
        mb.add(shell, lambda co, n: nh.lerp(GREY, EDGE, max(0.0, noise.noise(co * 50.0))))
    mb.add(tail(), tail_color, smooth=False)
    # large feet with dark talons, drawn up under the tail
    for sx in (-1, 1):
        ankle = Vector((sx * 0.075, 0.37, -0.11))
        for k, dx in enumerate((-0.03, 0.0, 0.03)):
            tip = ankle + Vector((sx * dx, 0.10, -0.015))
            mb.add(nh.tube([ankle, ankle.lerp(tip, 0.7), tip], [0.017, 0.013, 0.005], sides=6), LEG)
            mb.add(nh.tube([tip, tip + Vector((0, 0.024, -0.014))], [0.007, 0.0], sides=5), BROWN_DARK)
    for side in (1, -1):
        mb.add(*make_wing(side))
        for chord_frac, angle, length in PRIMARIES:
            mb.add(*primary(side, chord_frac, angle, length))

    return mb.to_object("ArgentavisMagnificens", roughness=0.75)


if __name__ == "__main__":
    nh.run(build, "ArgentavisMagnificens", background=(0.45, 0.58, 0.70),
           views=((35, 25), (20, 70), (0, 89), (180, -35)))
