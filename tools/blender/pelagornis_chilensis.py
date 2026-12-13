"""
Procedural Pelagornis chilensis (Late Miocene of Chile, Bahia Inglesa Formation) gliding,
wings spread flat. A pelagornithid ("bony-toothed" bird), wingspan at least 5.2 m
(Mayr & Rubilar-Rogers 2010), 16-29 kg.

Proportions follow the mounted skeletons (MNHN Chile mount, Pelagornis cast) and Ksepka's
2014 top-view silhouette of P. sandersi: long, very narrow albatross-like wings (span ~3.5x
the bill-to-tail length, mean chord ~1/15 of the span) with a long straight arm and a
swept-back, pointed hand; a small body; a long neck carrying an enormous skull (head plus
bill ~30% of the body length) with a long, straight, laterally narrow bill ending in a small
hook and lined on both jaws with bony pseudo-teeth of alternating sizes; a short rounded
tail; short legs with webbed feet trailing under the tail.
Colour (inferred, albatross-like as in most restorations): white head and body, a dusky
smudge before the eye, grey-black upperwing, white underwing with dark margins and tip,
pale horn bill.

Lofted aerofoil wings adapted from argentavis_magnificens.py / california_condor.py.

Usage:
  blender --background --python tools/blender/pelagornis_chilensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/PelagornisChilensis.fbx
Faces -Y, pivot at the body centre (flier). Bill to tail ~1.33, wingspan ~4.6.
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh  # noqa: E402
import nh_model as nh  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

WHITE = (0.86, 0.86, 0.84)
WHITE_SHADE = (0.74, 0.74, 0.73)
GREY = (0.52, 0.52, 0.52)
DARK = (0.10, 0.10, 0.11)
DARK_EDGE = (0.20, 0.20, 0.21)
BILL = (0.80, 0.72, 0.52)
BILL_TIP = (0.55, 0.45, 0.32)
TOOTH = (0.88, 0.84, 0.72)
EYE = (0.10, 0.07, 0.05)
FOOT = (0.62, 0.56, 0.55)

WING_ROOT = 0.09
TIP = 2.32
WING_STATIONS = 56
CHORD = (0.0, 0.03, 0.09, 0.17, 0.26, 0.35, 0.45, 0.55, 0.65, 0.75, 0.84, 0.91, 0.96, 1.0)

# planform: long straight arm, wrist at ~x 1.15, hand swept back to a pointed tip
LEADING = [(WING_ROOT, -0.15), (0.55, -0.175), (1.15, -0.18), (1.65, -0.13), (2.05, -0.03), (TIP, 0.10)]
TRAILING = [(WING_ROOT, 0.21), (0.55, 0.16), (1.15, 0.12), (1.65, 0.10), (2.05, 0.11), (TIP, 0.115)]
THICKNESS = [(WING_ROOT, 0.07), (0.55, 0.045), (1.15, 0.03), (1.9, 0.018), (TIP, 0.006)]


def interp(keys, x):
    for (x0, v0), (x1, v1) in zip(keys, keys[1:]):
        if x <= x1:
            s = nh.smoothstep(x0, x1, x) if x1 > x0 else 1.0
            return v0 + (v1 - v0) * s
    return keys[-1][1]


def dihedral(x):
    """Flat albatross glide: arm level, hand drooping slightly."""
    return 0.012 * x - 0.06 * nh.smoothstep(1.2, TIP, x) ** 1.5


def airfoil(c):
    return min(1.0, 2.6 * math.sqrt(c) * (1.0 - c) ** 1.2)


def serration(x):
    """Feather tips along the trailing edge: shallow on the secondaries, deeper on the primaries."""
    period = 0.07 if x < 1.15 else 0.11
    s = (x - WING_ROOT) / period
    tooth = 1.0 - abs(math.sin(math.pi * s)) ** 0.6
    depth = 0.012 if x < 1.15 else 0.022
    return -depth * tooth * (1 - nh.smoothstep(2.15, TIP, x))


def station(u):
    """Stations crowd toward the tip so the rounded point is smooth."""
    return WING_ROOT + (TIP - WING_ROOT) * (1 - (1 - u) ** 1.35)


def loft(rings, cap_start=True, cap_end=True):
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
    return nh.outward(bm)


def wing_color(co, n):
    ax = abs(co.x)
    yl, yt = interp(LEADING, ax), interp(TRAILING, ax)
    c = (co.y - yl) / (yt - yl) if yt != yl else 0.0
    feather = abs(math.sin(ax * math.pi / (0.07 if ax < 1.15 else 0.11)))
    grain = max(0.0, noise.noise(Vector((co.x * 14.0, co.y * 40.0, 0.7))))
    if n.z >= 0:
        col = nh.lerp(DARK_EDGE, DARK, grain * 0.5)
        # paler grey coverts near the body, faint feather lines on the flight feathers
        col = nh.lerp(col, GREY, (1 - nh.smoothstep(WING_ROOT, 0.4, ax)) * 0.35 * (1 - nh.smoothstep(0.3, 0.6, c)))
        return nh.lerp(col, (0.04, 0.04, 0.045), (1 - feather) ** 10 * 0.5 * nh.smoothstep(0.5, 0.6, c))
    # underwing: white coverts, black trailing edge, leading edge line and tip
    col = nh.lerp(WHITE, WHITE_SHADE, grain * 0.5)
    col = nh.lerp(col, DARK, nh.smoothstep(0.72, 0.86, c))
    col = nh.lerp(col, DARK, (1 - nh.smoothstep(0.0, 0.07, c)) * 0.8 * nh.smoothstep(0.4, 1.0, ax))
    return nh.lerp(col, DARK, nh.smoothstep(1.55, 1.9, ax))


def make_wing(side):
    rings = []
    for i in range(WING_STATIONS + 1):
        x = station(i / WING_STATIONS)
        yl = interp(LEADING, x)
        yt = interp(TRAILING, x) + serration(x)
        # round off the very tip
        tipround = math.sqrt(max(0.0, 1 - ((x - (TIP - 0.12)) / 0.12) ** 2)) if x > TIP - 0.12 else 1.0
        mid = (yl + yt) * 0.5 + 0.02 * (1 - tipround)
        half = max(0.006, (yt - yl) * 0.5 * tipround)
        yl, yt = mid - half, mid + half
        th = max(0.004, interp(THICKNESS, x) * (0.4 + 0.6 * tipround))
        z0 = dihedral(x)
        top = [(c, z0 + th * airfoil(c)) for c in CHORD]
        bottom = [(c, z0 - th * 0.3 * airfoil(c)) for c in reversed(CHORD[1:-1])]
        ring = [Vector((side * x, yl + (yt - yl) * c, z)) for c, z in top + bottom]
        rings.append(ring)
    return loft(rings), wing_color


# ---------------------------------------------------------------- body

def body_shells():
    s = []
    # small, egg-sectioned torso tapering into the tail base
    ys = [-0.27, -0.20, -0.10, 0.02, 0.14, 0.25, 0.34]
    rs = [0.075, 0.115, 0.135, 0.135, 0.12, 0.085, 0.05]
    zs = [0.02, 0.01, 0.0, 0.0, 0.005, 0.012, 0.016]
    s.append(nh.tube([(0, y, z) for y, z in zip(ys, zs)], rs, sides=20, scale_xy=(1.0, 0.8)))
    s.append(nh.ellipsoid((0, -0.12, -0.035), (0.11, 0.14, 0.09), subdivisions=3))   # breast
    for sx in (-1, 1):   # wing roots
        s.append(nh.ellipsoid((sx * 0.10, -0.01, 0.015), (0.06, 0.17, 0.045), subdivisions=3))
    # long, slender neck held forward and slightly up
    neck = [(0, -0.24, 0.025), (0, -0.31, 0.04), (0, -0.38, 0.05), (0, -0.44, 0.055)]
    s.append(nh.tube(neck, [0.07, 0.055, 0.047, 0.045], sides=14))
    # head: long, low cranium behind the bill
    s.append(nh.ellipsoid((0, -0.475, 0.058), (0.046, 0.075, 0.048), subdivisions=3))
    # legs tucked back under the tail
    for sx in (-1, 1):
        s.append(nh.tube([(sx * 0.06, 0.10, -0.07), (sx * 0.065, 0.22, -0.085), (sx * 0.06, 0.32, -0.07)],
                         [0.035, 0.025, 0.018], sides=10))
    return s


def body_color(co, n):
    grain = max(0.0, noise.noise(co * 35.0))
    col = nh.lerp(WHITE, WHITE_SHADE, grain * 0.4)
    if co.z < -0.06 and abs(co.x) > 0.035 and co.y > 0.24:
        return FOOT
    # faint grey wash on the back between the wings
    col = nh.lerp(col, GREY, nh.smoothstep(0.05, 0.12, co.z) * nh.smoothstep(-0.2, 0.0, co.y) * 0.35)
    # dusky smudge in front of and around the eye
    d = Vector((abs(co.x) - 0.04, co.y + 0.50, co.z - 0.068))
    return nh.lerp(col, GREY, max(0.0, 1 - d.length / 0.03) * 0.8)


def bill_profile(t):
    """Upper bill: half-depth and centre height along t (0 at the base, 1 at the tip)."""
    depth = 0.032 * (1 - 0.5 * t) * (1 - nh.smoothstep(0.8, 1.0, t) ** 2 * 0.75)
    z = 0.054 - 0.010 * t - 0.02 * nh.smoothstep(0.86, 1.0, t) ** 1.5   # small downturned hook
    return depth, z


BILL_BASE, BILL_LEN = -0.51, 0.37
GAPE = 0.03   # the lower jaw hangs slightly open so the pseudo-teeth show, as in restorations


def upper_bill():
    pts, rr = [], []
    n = 16
    for i in range(n + 1):
        t = i / n
        depth, z = bill_profile(t)
        pts.append((0, BILL_BASE - BILL_LEN * t, z))
        rr.append(depth if i < n else 0.0)
    return nh.tube(pts, rr, sides=14, scale_xy=(0.5, 1.0))


def lower_z(t):
    return 0.016 - 0.006 * t - GAPE * t


def lower_jaw():
    pts, rr = [], []
    n = 12
    for i in range(n + 1):
        t = i / n * 0.93
        pts.append((0, BILL_BASE + 0.02 - BILL_LEN * t, lower_z(t)))
        rr.append(0.019 * (1 - 0.55 * t) * (1 - nh.smoothstep(0.8, 0.93, t) * 0.7) if i < n else 0.0)
    return nh.tube(pts, rr, sides=12, scale_xy=(0.55, 0.8))


def bill_color(co, n):
    col = nh.lerp(BILL, BILL_TIP, nh.smoothstep(-0.76, -0.88, co.y))
    # nasal groove along the side of the upper bill
    t = (BILL_BASE - co.y) / BILL_LEN
    depth, z = bill_profile(min(1.0, max(0.0, t)))
    return nh.lerp(col, BILL_TIP, 0.35 * (1 - nh.smoothstep(0.0, 0.003, abs(co.z - z - depth * 0.35))))


def pseudo_teeth(mb):
    """Bony spikes along both tomia, in the pelagornithid pattern: big, small, medium, small..."""
    sizes = (1.0, 0.35, 0.6, 0.35)
    n = 19
    for i in range(n):
        t = 0.06 + 0.82 * i / (n - 1)
        h = 0.026 * sizes[i % 4] * (1 - 0.4 * t)
        y = BILL_BASE - BILL_LEN * t
        depth, z = bill_profile(t)
        edge = z - depth * 0.85
        for sx in (-1, 1):
            x = sx * depth * 0.3
            # upper teeth point down and slightly back
            mb.add(nh.tube([(x, y, edge + 0.006), (x, y + 0.003, edge - h)], [0.0055 * (0.6 + 0.4 * sizes[i % 4]), 0.0],
                           sides=6), TOOTH)
        if t < 0.85:
            tl = t + 0.02
            yl = BILL_BASE + 0.02 - BILL_LEN * tl
            r = 0.019 * (1 - 0.55 * tl)
            top = lower_z(tl) + r * 0.7
            hl = 0.022 * sizes[(i + 2) % 4] * (1 - 0.4 * tl)
            for sx in (-1, 1):
                x = sx * r * 0.28
                mb.add(nh.tube([(x, yl, top - 0.006), (x, yl + 0.003, top + hl)],
                               [0.005 * (0.6 + 0.4 * sizes[(i + 2) % 4]), 0.0], sides=6), TOOTH)


def tail():
    """Short, rounded tail with feather-tip scallops."""
    outline = [(-0.07, 0.30, 0.016), (0.07, 0.30, 0.016), (0.10, 0.40, 0.014)]
    n = 24
    for k in range(n + 1):
        x = 0.10 - 0.20 * k / n
        y = 0.44 - 0.035 * (x / 0.10) ** 2 + 0.008 * abs(math.sin(math.pi * (x + 0.10) / 0.033)) ** 0.5
        outline.append((x, y, 0.012))
    outline.append((-0.10, 0.40, 0.014))
    return nh.flat_panel(outline, thickness=0.018)


def tail_color(co, n):
    feather = abs(math.sin(co.x * math.pi / 0.033))
    col = nh.lerp(WHITE, GREY, nh.smoothstep(0.36, 0.45, co.y) * 0.6)
    return nh.lerp(col, WHITE_SHADE, (1 - feather) ** 8 * 0.4)


def webbed_foot(sx):
    """Three front toes joined by a web, trailing just past the tail."""
    ankle = Vector((sx * 0.06, 0.33, -0.07))
    tips = [ankle + Vector((sx * dx, 0.13, 0.025)) for dx in (-0.035, 0.0, 0.035)]
    out = []
    for tip in tips:
        out.append(nh.tube([ankle, ankle.lerp(tip, 0.6), tip], [0.011, 0.008, 0.003], sides=6))
    web = [tuple(ankle + Vector((0, 0.02, 0))), tuple(tips[0]), tuple(tips[1]), tuple(tips[2])]
    if sx < 0:
        web = [web[0]] + list(reversed(web[1:]))
    out.append(nh.flat_panel(web, thickness=0.004))
    return out


def build():
    parts = nh.MeshBuilder()
    for shell in body_shells():
        parts.add(shell, WHITE)
    body = parts.fuse(voxel=0.011, smooth=6, smooth_factor=0.5, max_tris=7000)

    mb = nh.MeshBuilder()
    mb.add(body, body_color)
    mb.add(upper_bill(), bill_color)
    mb.add(lower_jaw(), lambda co, n: nh.lerp(BILL, BILL_TIP, 0.25))
    pseudo_teeth(mb)
    for sx in (-1, 1):
        # eye on the side of the cranium, under a low brow
        mb.add(nh.ellipsoid((sx * 0.038, -0.497, 0.07), (0.009, 0.011, 0.009), subdivisions=2), EYE)
        mb.add(nh.ellipsoid((sx * 0.033, -0.497, 0.079), (0.01, 0.018, 0.004), subdivisions=2), WHITE_SHADE)
    mb.add(tail(), tail_color, smooth=False)
    for sx in (-1, 1):
        for part in webbed_foot(sx):
            mb.add(part, FOOT)
    for side in (1, -1):
        mb.add(*make_wing(side))

    return mb.to_object("PelagornisChilensis", roughness=0.75)


if __name__ == "__main__":
    nh.run(build, "PelagornisChilensis", background=(0.45, 0.58, 0.70),
           views=((35, 25), (20, 70), (0, 89), (180, -35)))
