"""
Procedural bearded vulture / lammergeier (Gypaetus barbatus) soaring, wings spread.

Unlike the broad-winged vultures it has long, narrow, falcon-like wings with an
angled wrist and only short, barely splayed primaries forming a pointed hand,
and a long wedge-shaped (diamond) tail. The head is fully feathered: cream-white
face and crown with a black mask band running from the bill base through the
eye, ending in the black bristly "beard" under the bill; a red eye-ring around
a pale eye; grey hooked bill. Neck, breast and belly are rusty orange (stained
by bathing in iron-rich mud), feathered "trousers" too; back, wings and tail are
dark slate-grey with pale shaft streaks on the upperwing coverts.
Large animal: high-detail fused body, ~20k triangles. Structure follows
california_condor.py.

Usage:
  blender --background --python tools/blender/gypaetus_barbatus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/GypaetusBarbatus.fbx
Faces -Y, pivot at the body centre (flier). Body ~1.38 long bill to tail tip, wingspan ~3.1.
"""

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_b2_quaternary_kit as kit  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

SLATE = (0.20, 0.21, 0.23)
SLATE_DARK = (0.08, 0.085, 0.095)
SLATE_PALE = (0.38, 0.39, 0.41)
SHAFT = (0.78, 0.76, 0.70)
UNDERWING = (0.11, 0.11, 0.12)
RUST = (0.80, 0.42, 0.16)
RUST_DEEP = (0.66, 0.30, 0.11)
CREAM = (0.93, 0.88, 0.76)
MASK = (0.03, 0.03, 0.03)
BILL = (0.42, 0.42, 0.44)
BILL_TIP = (0.22, 0.22, 0.24)
EYE_RING = (0.80, 0.07, 0.06)
IRIS = (0.92, 0.85, 0.62)
PUPIL = (0.02, 0.02, 0.02)
FOOT = (0.45, 0.45, 0.48)

WING_ROOT = 0.09
HAND_END = 1.22
WING_STATIONS = 56
CHORD = (0.0, 0.03, 0.09, 0.17, 0.26, 0.35, 0.45, 0.55, 0.65, 0.75, 0.84, 0.91, 0.96, 1.0)

# long narrow wing: the wrist pushed forward, the hand swept back and tapering
LEADING = [(WING_ROOT, -0.17), (0.40, -0.215), (0.66, -0.225), (0.95, -0.16), (HAND_END, -0.08)]
TRAILING = [(WING_ROOT, 0.17), (0.40, 0.15), (0.66, 0.10), (0.95, 0.06), (HAND_END, 0.04)]
THICKNESS = [(WING_ROOT, 0.07), (0.5, 0.04), (0.9, 0.026), (HAND_END, 0.018)]


def interp(keys, x):
    for (x0, v0), (x1, v1) in zip(keys, keys[1:]):
        if x <= x1:
            s = nh.smoothstep(x0, x1, x) if x1 > x0 else 1.0
            return v0 + (v1 - v0) * s
    return keys[-1][1]


def dihedral(x):
    """Flat inner wing, the hand bowed slightly down (typical lammergeier glide)."""
    return 0.03 * x - 0.045 * nh.smoothstep(0.6, HAND_END, x)


def airfoil(c):
    return min(1.0, 2.6 * math.sqrt(c) * (1.0 - c) ** 1.2)


def serration(x):
    """Secondary feather tips: small rounded teeth along the trailing edge."""
    period = 0.06
    s = (x - WING_ROOT) / period
    tooth = 1.0 - abs(math.sin(math.pi * s)) ** 0.6
    return -0.018 * tooth * (1 - nh.smoothstep(0.85, 1.05, x))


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
    ax = abs(x)
    yl, yt = interp(LEADING, ax), interp(TRAILING, ax)
    c = (y - yl) / (yt - yl) if yt != yl else 0.0
    return (ax - WING_ROOT) / (HAND_END - WING_ROOT), c


def wing_color(co, n):
    t, c = wing_frac(co.x, co.y)
    feather = abs(math.sin(abs(co.x) * math.pi / 0.06))
    grain = max(0.0, noise.noise(Vector((co.x * 14.0, co.y * 40.0, 0.7))))
    if n.z >= 0:
        col = nh.lerp(SLATE, SLATE_PALE, grain * 0.5)
        # flight feathers (rear half) a shade darker than the coverts
        col = nh.lerp(col, SLATE_DARK, nh.smoothstep(0.5, 0.65, c) * 0.6)
        # pale shaft streaks in the covert rows
        rows = 0.5 + 0.5 * math.sin(c * 34.0 + math.sin(abs(co.x) * 36.0) * 0.6)
        streak = (1 - abs(math.sin(abs(co.x) * math.pi / 0.035 + c * 3.0))) ** 14
        cov = (1 - nh.smoothstep(0.38, 0.52, c)) * nh.smoothstep(0.05, 0.12, c) * (1 - nh.smoothstep(0.85, 1.0, t))
        col = nh.lerp(col, SHAFT, streak * cov * (0.25 + 0.2 * rows))
        # hand darkens into the primaries
        col = nh.lerp(col, SLATE_DARK, nh.smoothstep(0.75, 1.0, t) * 0.7)
        # secondaries: dark shafts between feathers
        return nh.lerp(col, SLATE_DARK, (1 - feather) ** 10 * 0.5 * nh.smoothstep(0.55, 0.7, c))
    col = nh.lerp(UNDERWING, SLATE, grain * 0.4)
    # flight feathers slightly paler grey from below
    return nh.lerp(col, SLATE_PALE, nh.smoothstep(0.5, 0.75, c) * 0.45)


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
    # (base chord fraction on the hand, angle back from +X in degrees, length) - a pointed, barely splayed hand
    (0.04, 10.0, 0.40),
    (0.20, 14.0, 0.42),
    (0.36, 19.0, 0.38),
    (0.52, 25.0, 0.32),
    (0.68, 31.0, 0.26),
    (0.84, 38.0, 0.20),
    (0.97, 46.0, 0.16),
]


def primary(side, chord_frac, angle, length, stations=10):
    x0 = HAND_END - 0.08
    yl, yt = interp(LEADING, x0), interp(TRAILING, x0)
    base = Vector((x0, yl + (yt - yl) * chord_frac, dihedral(x0) + 0.006))
    a = math.radians(angle)
    fwd = Vector((math.cos(a), math.sin(a), 0.0))
    perp = Vector((-math.sin(a), math.cos(a), 0.0))
    rings = []
    for k in range(stations + 1):
        s = k / stations
        w = 0.072 * (0.85 + 0.25 * math.sin(math.pi * min(1.0, s * 1.2))) * (1 - max(0.0, (s - 0.7) / 0.3) ** 2 * 0.85)
        th = 0.010 * (1 - 0.7 * s)
        p = base + fwd * (length * s) - Vector((0, 0, 0.05 * length * s * s))   # tips droop a touch
        twist = 0.15 * s
        ring = []
        for c, h in ((0.0, 0.0), (0.2, 0.7), (0.55, 1.0), (1.0, 0.0), (0.55, -0.6), (0.2, -0.5)):
            q = p + perp * (w * (c - 0.3)) + Vector((0, 0, th * h + twist * w * (0.3 - c) * 0.5))
            ring.append(Vector((side * q.x, q.y, q.z)))
        if side < 0:
            ring.reverse()
        rings.append(ring)

    def color(co, n):
        s = (abs(co.x) - x0) / (length * math.cos(a) + 1e-6)
        col = nh.lerp(SLATE_DARK, (0.05, 0.05, 0.055), nh.smoothstep(0.3, 1.0, s))
        shaft = 1 - nh.smoothstep(0.0, 0.004, abs((Vector((abs(co.x), co.y, 0)) - base).dot(perp) + 0.3 * 0.072 * 0.2))
        return nh.lerp(col, SLATE_PALE if n.z >= 0 else SLATE, shaft * 0.6)
    return loft(rings), color


# ---------------------------------------------------------------- body

def body_shells():
    s = []
    # slim torso tapering into the long tail base
    ys = [-0.27, -0.20, -0.08, 0.05, 0.18, 0.30, 0.38]
    rs = [0.085, 0.13, 0.15, 0.15, 0.125, 0.085, 0.05]
    zs = [0.0, 0.0, -0.01, -0.01, 0.0, 0.01, 0.015]
    s.append(nh.tube([(0, y, z) for y, z in zip(ys, zs)], rs, sides=20, scale_xy=(1.0, 0.82)))
    s.append(nh.ellipsoid((0, -0.13, -0.045), (0.12, 0.15, 0.11), subdivisions=3))
    for sx in (-1, 1):
        s.append(nh.ellipsoid((sx * 0.10, -0.02, 0.02), (0.07, 0.17, 0.05), subdivisions=3))
    # fully feathered, fairly thick neck and a flat-crowned head as one loft (no ball head):
    # the forehead runs straight on into the culmen
    s.append(head_neck())
    # rusty feathered "trousers" tucked back under the tail
    for sx in (-1, 1):
        s.append(nh.tube([(sx * 0.06, 0.10, -0.09), (sx * 0.065, 0.22, -0.11), (sx * 0.06, 0.31, -0.095)],
                         [0.042, 0.034, 0.024], sides=10))
    return s


EYE_AT = Vector((0.046, -0.465, 0.045))

# head + neck stations (y, centre z, half width, up, down), bill base -> shoulders
HEAD = [
    (-0.515, 0.032, 0.020, 0.022, 0.020),
    (-0.490, 0.036, 0.034, 0.032, 0.029),
    (-0.455, 0.040, 0.048, 0.044, 0.040),
    (-0.415, 0.036, 0.054, 0.049, 0.050),
    (-0.370, 0.027, 0.058, 0.050, 0.060),
    (-0.310, 0.020, 0.066, 0.056, 0.068),
    (-0.250, 0.012, 0.082, 0.070, 0.082),
    (-0.190, 0.000, 0.110, 0.090, 0.105),
]


def head_neck():
    return kit.loft([((0, y, z), hw, up, dn) for y, z, hw, up, dn in HEAD], sides=28, sub=4)



def mask_amount(co):
    """Black band from the bill base through the eye to just behind it."""
    if abs(co.x) < 0.012 or co.z < -0.03:
        return 0.0
    y0, z0 = -0.51, 0.030    # bill base
    y1, z1 = -0.40, 0.058    # end of the band behind the eye
    if co.y < y0 - 0.01 or co.y > y1 + 0.02:
        return 0.0
    t = (co.y - y0) / (y1 - y0)
    zc = z0 + (z1 - z0) * max(0.0, min(1.0, t))
    half = 0.017 * (1 - 0.4 * max(0.0, t - 0.6))
    return (1 - nh.smoothstep(half * 0.7, half, abs(co.z - zc))) * (1 - nh.smoothstep(y1, y1 + 0.02, co.y))


def body_color(co, n):
    grain = max(0.0, noise.noise(co * 35.0))
    if co.y < -0.22:
        # head: cream face and crown, rust on the throat/neck, black mask
        rust = nh.lerp(RUST, RUST_DEEP, grain * 0.4)
        head = nh.smoothstep(-0.36, -0.42, co.y)
        throat = nh.smoothstep(0.03, -0.02, co.z)
        col = nh.lerp(rust, CREAM, head * (1 - throat * 0.6))
        col = nh.lerp(col, CREAM, nh.smoothstep(-0.40, -0.46, co.y) * 0.8)
        # dark nape stripe meeting the slate mantle
        nape = nh.smoothstep(0.06, 0.09, co.z) * nh.smoothstep(-0.30, -0.24, co.y)
        col = nh.lerp(col, SLATE, nape * 0.7)
        return nh.lerp(col, MASK, mask_amount(co))
    if co.z < -0.075 and abs(co.x) > 0.035 and co.y > 0.10:
        return nh.lerp(RUST, RUST_DEEP, grain * 0.5)
    # body: slate back, rusty underparts
    under = nh.smoothstep(0.25, -0.35, n.z)
    back = nh.lerp(SLATE, SLATE_PALE, grain * 0.5)
    belly = nh.lerp(RUST, RUST_DEEP, grain * 0.4 + nh.smoothstep(0.0, 0.3, co.y) * 0.3)
    col = nh.lerp(back, belly, under)
    # vent / undertail toward the tail is dusky
    return nh.lerp(col, SLATE, nh.smoothstep(0.26, 0.36, co.y) * under * 0.6)


def beard(rng):
    """Black bristle tuft drooping forward under the bill base."""
    shells = []
    for k in range(14):
        sx = rng.uniform(-0.016, 0.016)
        base = Vector((sx, -0.495 + rng.uniform(-0.008, 0.008), 0.012 + rng.uniform(-0.004, 0.002)))
        tip = base + Vector((sx * 0.4, -0.022 + rng.uniform(-0.006, 0.006), -0.032 * rng.uniform(0.8, 1.2)))
        shells.append(nh.tube([base, base.lerp(tip, 0.5) + Vector((0, -0.006, 0)), tip], [0.007, 0.005, 0.0], sides=5))
    # lore bristles over the bill base
    for sx in (-1, 1):
        base = Vector((sx * 0.02, -0.505, 0.035))
        tip = base + Vector((sx * 0.004, -0.03, 0.002))
        shells.append(nh.tube([base, tip], [0.008, 0.0], sides=5))
    return shells


def bill():
    """Grey hooked bill, longer and slimmer than a condor's: a keeled loft from inside the face."""
    return kit.bill((0, -0.505, 0.031), 0.115, 0.044, 0.03, hook=0.75, ridge=0.35, keel=0.25, taper=0.6)


def tail():
    """Long wedge-shaped (diamond) tail with rounded feather tips along the wedge."""
    outline = [(-0.07, 0.30, 0.015), (0.07, 0.30, 0.015), (0.115, 0.42, 0.012), (0.13, 0.48, 0.012)]
    n = 30
    tip_y = 0.76
    for k in range(n + 1):
        u = k / n                       # 0 = right corner, 1 = left corner
        x = 0.13 - 0.26 * u
        f = abs(x) / 0.13
        y = tip_y - (tip_y - 0.48) * f ** 1.2
        y += 0.010 * abs(math.sin(math.pi * u * 6)) ** 0.5      # feather tips
        outline.append((x, y, 0.01))
    outline.append((-0.115, 0.42, 0.012))
    return nh.flat_panel(outline, thickness=0.02)


def tail_color(co, n):
    feather = abs(math.sin(co.x * math.pi / 0.043))
    col = nh.lerp(SLATE, SLATE_DARK, nh.smoothstep(0.45, 0.7, co.y) * 0.6)
    if n.z < 0:
        col = nh.lerp(col, SLATE_PALE, 0.35)
    return nh.lerp(col, SLATE_PALE if n.z >= 0 else SHAFT, (1 - feather) ** 12 * 0.5)


def build():
    rng = random.Random(11)
    parts = nh.MeshBuilder()
    for shell in body_shells():
        parts.add(shell, RUST)
    body = parts.fuse(voxel=0.0115, smooth=6, smooth_factor=0.5)

    mb = nh.MeshBuilder()
    mb.add(body, body_color)
    mb.add(bill(), lambda co, n: nh.lerp(BILL, BILL_TIP, nh.smoothstep(-0.57, -0.61, co.y)))
    ref = head_neck()
    for sx in (-1, 1):
        at, _nrm = kit.surface_point(ref, (sx * 0.3, EYE_AT.y, EYE_AT.z), (-sx, 0, 0))
        at = at if at is not None else Vector((sx * EYE_AT.x, EYE_AT.y, EYE_AT.z))
        at = at - Vector((sx * 0.006, 0, 0))
        mb.add(nh.ellipsoid(at, (0.012, 0.016, 0.014), subdivisions=2), EYE_RING)
        mb.add(nh.ellipsoid(at + Vector((sx * 0.004, 0, 0)), (0.010, 0.010, 0.010), subdivisions=2), IRIS)
        mb.add(nh.ellipsoid(at + Vector((sx * 0.0115, -0.001, 0)), (0.003, 0.004, 0.004), subdivisions=1), PUPIL)
        mb.add(nh.ellipsoid((sx * 0.012, -0.528, 0.036), (0.005, 0.008, 0.004), subdivisions=1), (0.1, 0.1, 0.1))
    for shell in beard(rng):
        mb.add(shell, lambda co, n: nh.lerp(MASK, (0.12, 0.10, 0.08), max(0.0, noise.noise(co * 60.0))))
    mb.add(tail(), tail_color, smooth=False)
    # grey feet with dark talons, drawn up under the tail
    for sx in (-1, 1):
        ankle = Vector((sx * 0.06, 0.31, -0.095))
        for dx in (-0.02, 0.0, 0.02):
            tip = ankle + Vector((sx * dx, 0.075, -0.012))
            mb.add(nh.tube([ankle, ankle.lerp(tip, 0.7), tip], [0.012, 0.010, 0.004], sides=6), FOOT)
            mb.add(nh.tube([tip, tip + Vector((0, 0.018, -0.01))], [0.005, 0.0], sides=5), MASK)
    for side in (1, -1):
        mb.add(*make_wing(side))
        for chord_frac, angle, length in PRIMARIES:
            mb.add(*primary(side, chord_frac, angle, length))

    return mb.to_object("GypaetusBarbatus", roughness=0.75)


if __name__ == "__main__":
    nh.run(build, "GypaetusBarbatus", background=(0.45, 0.58, 0.70),
           views=((35, 25), (20, 70), (0, 89), (180, -35)))
