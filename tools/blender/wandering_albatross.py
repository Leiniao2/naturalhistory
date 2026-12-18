"""
Procedural wandering albatross (Diomedea exulans) in a gliding pose: an adult in the pale
"snowy" plumage of older birds (the form shown in most photos of the species).

Very long, narrow, pointed wings (span ~2.6x bill-to-tail, aspect ratio ~15) held flat with a
slight dihedral and a gentle backward crank at the wrist; a stout white torpedo body, a thick
short neck and a big rounded head with a steep forehead; a massive pink bill (~0.15 of the
length) with nostril tubes on the sides of the culmen, a long gape and a yellowish hooked tip;
upperwing white coverts flecked with black, black primaries and a black trailing edge;
underwing white with a black tip and thin dark trailing edge; short white wedge tail with a dark
tip; pale pink feet trailing under the tail. Body, neck and head are one fused shell.
Shown soaring above ocean tiles, so the top view is the one that matters.

Usage:
  blender --background --python tools/blender/wandering_albatross.py -- [--render out.png]

Output: Assets/Resources/Models/Species/WanderingAlbatross.fbx
Faces -Y, pivot at the body centre (flier). Bill to tail ~1.37, wingspan ~3.5.
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh  # noqa: E402
import nh_model as nh  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

WHITE = (0.95, 0.95, 0.93)
WHITE_SHADE = (0.82, 0.83, 0.84)  # soft grey on the belly and wing roots
VERMIC = (0.62, 0.63, 0.64)       # fine grey vermiculation on the breast and back
BLACK = (0.05, 0.05, 0.06)
GREY = (0.40, 0.41, 0.43)
PINK_STAIN = (0.96, 0.84, 0.78)   # the pink ear-patch of breeding males
BILL = (0.96, 0.66, 0.66)
BILL_TIP = (0.95, 0.82, 0.55)
GAPE = (0.70, 0.45, 0.45)
FEET = (0.88, 0.74, 0.78)
EYE = (0.10, 0.07, 0.05)

WING_ROOT = 0.09
HALF_SPAN = 1.75
WING_STATIONS = 34
CHORD = (0.0, 0.04, 0.1, 0.2, 0.32, 0.45, 0.58, 0.7, 0.8, 0.88, 0.94, 1.0)

# Planform keyframes in span fraction t (0 = root inside the body, 1 = tip). The wrist sits at
# ~0.42: the leading edge pushes forward there, then sweeps back to a narrow pointed tip.
LEADING = [(0.0, -0.11), (0.42, -0.165), (0.75, -0.10), (0.93, -0.02), (1.0, 0.04)]
CHORD_LEN = [(0.0, 0.30), (0.42, 0.235), (0.75, 0.17), (0.93, 0.09), (1.0, 0.012)]
DIHEDRAL = [(0.0, 0.0), (0.42, 0.06), (0.8, 0.07), (1.0, 0.05)]
THICKNESS = [(0.0, 0.075), (0.42, 0.036), (1.0, 0.006)]


def interp(keys, t):
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1:
            s = nh.smoothstep(t0, t1, t) if t1 > t0 else 1.0
            return v0 + (v1 - v0) * s
    return keys[-1][1]


def airfoil(c):
    """0..1 thickness profile along the chord: blunt nose, thin trailing edge."""
    return min(1.0, 2.6 * math.sqrt(c) * (1.0 - c) ** 1.2)


def wing_color(t, c, top, x, y):
    grain = noise.noise(Vector((x * 22.0, y * 30.0, 0.3)))
    feather = abs(math.sin(x * math.pi / 0.065))           # one stripe per flight feather
    if top:
        # white coverts flecked with black, heavier toward the hand; black primaries and a black
        # band of secondaries along the whole trailing edge
        fleck = nh.smoothstep(0.25, 0.6, grain + 0.35 * t) * (0.4 + 0.6 * t)
        col = nh.lerp(WHITE, BLACK, fleck * 0.75)
        col = nh.lerp(col, WHITE_SHADE, (1 - t) * 0.15)
        tip = nh.smoothstep(0.58, 0.72, t)
        trailing = nh.smoothstep(0.52, 0.64, c)
        col = nh.lerp(col, BLACK, max(tip, trailing))
        return nh.lerp(col, GREY, (1 - feather) ** 10 * max(tip, trailing) * 0.4)
    tip = nh.smoothstep(0.84, 0.95, t)
    trailing = nh.smoothstep(0.86, 0.97, c) * nh.smoothstep(0.15, 0.5, t)
    col = nh.lerp(WHITE, WHITE_SHADE, (1 - t) * 0.3)
    return nh.lerp(col, BLACK, max(tip, trailing * 0.85))


def make_wing(side):
    """One wing lofted from airfoil sections; side = +1 (right, +X) or -1 (left)."""
    bm = bmesh.new()
    colors = {}
    rings = []
    for i in range(WING_STATIONS + 1):
        t = (i / WING_STATIONS) ** 0.95
        x = WING_ROOT + t * (HALF_SPAN - WING_ROOT)
        le = interp(LEADING, t)
        ch = interp(CHORD_LEN, t)
        z0 = interp(DIHEDRAL, t)
        th = interp(THICKNESS, t)
        if i == WING_STATIONS:
            y = le + ch * 0.5
            v = bm.verts.new(Vector((side * x, y, z0)))
            colors[v] = wing_color(t, 0.5, True, x, y)
            rings.append([v])
            continue
        top = [(c, z0 + th * airfoil(c)) for c in CHORD]
        bottom = [(c, z0 - th * 0.3 * airfoil(c)) for c in reversed(CHORD[1:-1])]
        ring = []
        for k, (c, z) in enumerate(top + bottom):
            # secondaries: shallow rounded teeth along the inner trailing edge
            y = le + ch * c
            if c == 1.0 and t < 0.7:
                y -= 0.012 * (1 - abs(math.sin(x * math.pi / 0.065)) ** 0.6)
            v = bm.verts.new(Vector((side * x, y, z)))
            colors[v] = wing_color(t, c, k < len(top), x, y)
            ring.append(v)
        rings.append(ring)

    n = len(rings[0])
    for a, b in zip(rings, rings[1:]):
        for k in range(n):
            j = (k + 1) % n
            if len(b) == 1:
                bm.faces.new([a[k], a[j], b[0]])
            else:
                bm.faces.new([a[k], a[j], b[j], b[k]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    lookup = {tuple(round(c, 5) for c in v.co): col for v, col in colors.items()}
    return bm, (lambda co, nrm: lookup.get(tuple(round(c, 5) for c in co), WHITE))


# ---------------------------------------------------------------- body, neck and head

def body_shells():
    s = []
    # stout torpedo torso, deepest at the breast, tapering into the tail base
    ys = [-0.34, -0.26, -0.14, 0.0, 0.14, 0.26, 0.36, 0.44]
    rs = [0.085, 0.125, 0.142, 0.14, 0.125, 0.095, 0.065, 0.04]
    zs = [-0.005, -0.012, -0.015, -0.01, 0.0, 0.006, 0.01, 0.012]
    s.append(nh.tube([(0, y, z) for y, z in zip(ys, zs)], rs, sides=20, scale_xy=(1.0, 0.9)))
    # full breast and the shoulders where the wings come out
    s.append(nh.ellipsoid((0, -0.18, -0.04), (0.115, 0.15, 0.11), subdivisions=3))
    for sx in (-1, 1):
        s.append(nh.ellipsoid((sx * 0.085, -0.04, 0.02), (0.06, 0.17, 0.05), subdivisions=3))
    # thick short neck carried straight forward
    s.append(nh.tube([(0, -0.30, 0.0), (0, -0.38, 0.012), (0, -0.45, 0.03), (0, -0.50, 0.04)],
                     [0.095, 0.083, 0.074, 0.07], sides=16))
    # big rounded head with a steep forehead rising from the bill
    s.append(nh.ellipsoid((0, -0.525, 0.052), (0.068, 0.085, 0.07), subdivisions=3))
    s.append(nh.ellipsoid((0, -0.565, 0.075), (0.05, 0.05, 0.045), subdivisions=3))   # forehead
    # feathered base of the bill: the head narrows into the deep bill root
    s.append(nh.ellipsoid((0, -0.585, 0.045), (0.036, 0.045, 0.042), subdivisions=2))
    return s


def body_color(co, n):
    vm = max(0.0, noise.noise(Vector((co.x * 60.0, co.y * 90.0, co.z * 60.0))))
    col = nh.lerp(WHITE, VERMIC, vm * 0.25 * (1 - nh.smoothstep(-0.32, -0.45, co.y)))
    # pink stain on the neck side behind the ear
    stain = nh.smoothstep(0.07, 0.03, abs(abs(co.x) - 0.07)) * nh.smoothstep(-0.36, -0.44, co.y) \
        * nh.smoothstep(-0.56, -0.48, co.y) * nh.smoothstep(-0.03, 0.02, co.z)
    col = nh.lerp(col, PINK_STAIN, stain * 0.7)
    return nh.lerp(col, WHITE_SHADE, nh.smoothstep(0.2, -0.9, n.z) * 0.5)


# ---------------------------------------------------------------- bill

BILL_BASE_Y = -0.59
BILL_TIP_Y = -0.795


def upper_bill():
    """Massive laterally compressed upper bill: deep at the base, the culmen nearly straight,
    then a strong hook (the yellowish maxillary unguis) curving down over the tip."""
    L = BILL_BASE_Y - BILL_TIP_Y
    pts, rr = [], []
    n = 12
    for i in range(n + 1):
        t = i / n
        y = BILL_BASE_Y - L * t * (1 - 0.06 * nh.smoothstep(0.8, 1.0, t))
        culmen = 0.08 - 0.045 * t + 0.012 * t * t + 0.006 * math.exp(-((t - 0.8) / 0.07) ** 2) \
            - 0.042 * nh.smoothstep(0.82, 1.0, t) ** 1.3   # top line: straight, a raised unguis, the hook
        bulge = 1 + 0.22 * math.exp(-((t - 0.82) / 0.08) ** 2)
        r = 0.04 * (1 - 0.9 * t + 0.45 * t * t) * bulge * (1 - 0.75 * nh.smoothstep(0.88, 1.0, t)) + 0.002
        pts.append((0, y, culmen - r))
        rr.append(r)
    rr[-1] = 0.0
    return nh.tube(pts, rr, sides=14, scale_xy=(0.66, 1.0))


def lower_bill():
    """Lower mandible under the upper one, its tip tucked behind the hook."""
    pts = [(0, -0.575, 0.014), (0, -0.64, 0.013), (0, -0.70, 0.014), (0, -0.75, 0.017), (0, -0.772, 0.02)]
    return nh.tube(pts, [0.025, 0.02, 0.016, 0.012, 0.0], sides=12, scale_xy=(0.74, 0.75))


def bill_color(co, n):
    col = BILL
    col = nh.lerp(col, BILL_TIP, nh.smoothstep(-0.748, -0.768, co.y))
    # darker groove along the plates (latericorn suture) and the gape line
    groove = nh.smoothstep(0.004, 0.0, abs(co.z - (0.030 - 0.05 * (co.y + 0.59))))
    return nh.lerp(col, GAPE, groove * 0.5 * (1 - nh.smoothstep(-0.70, -0.74, co.y)))


def nostril_tubes(mb):
    """The short tubular nostrils lying along each side of the culmen near the base."""
    for sx in (-1, 1):
        mb.add(nh.tube([(sx * 0.013, -0.598, 0.060), (sx * 0.012, -0.625, 0.055), (sx * 0.011, -0.640, 0.051)],
                       [0.008, 0.0065, 0.004], sides=8), nh.lerp(BILL, GAPE, 0.25))


# ---------------------------------------------------------------- tail and feet

def tail():
    """Short white wedge-shaped tail with rounded feather tips."""
    outline = [(-0.05, 0.36, 0.012), (0.05, 0.36, 0.012), (0.085, 0.50, 0.008)]
    n = 18
    for k in range(n + 1):
        x = 0.085 - 0.17 * k / n
        y = 0.50 + 0.075 * (1 - abs(x) / 0.085) + 0.006 * abs(math.sin(math.pi * x / 0.0283)) ** 0.5
        outline.append((x, y, 0.006))
    outline.append((-0.085, 0.50, 0.008))
    return nh.flat_panel(outline, thickness=0.018)


def tail_color(co, n):
    return nh.lerp(WHITE, GREY, nh.smoothstep(0.52, 0.575, co.y) * 0.75)


def feet(mb):
    """Pink webbed feet trailing back under the tail, toes together."""
    for sx in (-1, 1):
        a = Vector((sx * 0.045, 0.25, -0.075))
        b = Vector((sx * 0.05, 0.40, -0.06))
        mb.add(nh.tube([a, (a + b) / 2, b], [0.02, 0.017, 0.013], sides=8), FEET)
        web = [(sx * 0.035, 0.40, -0.06), (sx * 0.066, 0.40, -0.06), (sx * 0.072, 0.52, -0.05),
               (sx * 0.05, 0.545, -0.048), (sx * 0.03, 0.52, -0.05)]
        mb.add(nh.flat_panel(web, thickness=0.01), FEET, smooth=False)


def build():
    parts = nh.MeshBuilder()
    for shell in body_shells():
        parts.add(shell, WHITE)
    body = parts.fuse(voxel=0.009, smooth=6, smooth_factor=0.5, max_tris=9000)

    mb = nh.MeshBuilder()
    mb.add(body, body_color)
    mb.add(upper_bill(), bill_color)
    mb.add(lower_bill(), lambda co, n: nh.lerp(BILL, BILL_TIP, nh.smoothstep(-0.745, -0.77, co.y)))
    nostril_tubes(mb)
    for sx in (-1, 1):
        # small dark eye set high on the side of the head, above the end of the gape, under a
        # low brow of white feathers
        nh.eye(mb, (sx * 0.061, -0.565, 0.068), (sx * 0.85, -0.3, 0.25), 0.0105, WHITE, iris=EYE,
               socket=(0.80, 0.80, 0.80), lid=False)
    mb.add(tail(), tail_color, smooth=False)
    feet(mb)
    for side in (1, -1):
        mb.add(*make_wing(side), smooth=False)

    return mb.to_object("WanderingAlbatross", roughness=0.7)


if __name__ == "__main__":
    nh.run(build, "WanderingAlbatross", views=((35, 25), (20, 70), (180, -35)))
