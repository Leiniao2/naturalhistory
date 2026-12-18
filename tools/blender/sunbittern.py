"""
Procedural low-poly sunbittern (Eurypyga helias) in its wing-spread display.

A slim, heron-like wader on orange legs: long thin neck, long straight bill,
black head with white stripes above and below the eye, finely barred grey-brown
body. Both wings are fanned wide and raised, tilted to face forward and up so the
big "sunburst" eyespots (buff-yellow centre ringed with black and chestnut-orange
bands) read from the front and from a high map camera; the tail is fanned too.

Usage:
  blender --background --python tools/blender/sunbittern.py -- [--flight] [--render out.png]

Output: Assets/Resources/Models/Species/Sunbittern.fbx
Faces -Y, pivot on the ground (feet at z = 0).
--flight: SunbitternFlight.fbx, in flight (nh_flight): neck and bill stretched forward, orange
legs trailing behind the fanned tail, broad rounded wings spread wide with the sunburst eyespot
(buff centre, black and chestnut-orange rings) on each, pivot at the body centre.
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh  # noqa: E402
import nh_flight  # noqa: E402
import nh_model as nh  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

BROWN = (0.46, 0.34, 0.22)       # barred grey-brown plumage
BROWN_DARK = (0.18, 0.14, 0.10)
GREY = (0.58, 0.56, 0.50)
BUFF = (0.92, 0.80, 0.48)        # eyespot centre
CHESTNUT = (0.80, 0.38, 0.10)
ORANGE = (0.95, 0.55, 0.15)
BLACK = (0.04, 0.04, 0.04)
WHITE = (0.95, 0.94, 0.90)
LEGS = (0.95, 0.55, 0.15)
BILL_TOP = (0.12, 0.11, 0.10)
BILL_LOW = (0.92, 0.55, 0.18)
EYE = (0.75, 0.10, 0.05)

BODY_C = Vector((0.0, 0.0, 0.42))
HEAD_C = Vector((0.0, -0.36, 0.56))


def barred(base, coord, freq=70.0, depth=0.45):
    """Fine dark barring across `coord`."""
    b = 0.5 + 0.5 * math.sin(coord * freq)
    return nh.lerp(base, BROWN_DARK, nh.smoothstep(0.55, 0.95, b) * depth)


def fan(origin, u_axis, v_axis, radius, a0, a1, color, n_r=9, n_t=18, thickness=0.012, scallop=0.05):
    """Two-sided fan (half disc) in the plane spanned by u_axis/v_axis, centred on origin.
    color(r_frac, t_frac) -> rgb. The outer edge is scalloped like feather tips."""
    bm = bmesh.new()
    origin, u, v = Vector(origin), Vector(u_axis).normalized(), Vector(v_axis).normalized()
    normal = u.cross(v).normalized()
    cols = {}
    layers = []
    for side in (1, -1):
        grid = []
        for i in range(n_r + 1):
            rf = i / n_r
            row = []
            for j in range(n_t + 1):
                tf = j / n_t
                a = math.radians(a0 + (a1 - a0) * tf)
                # feather scallops on the outer rim
                lobes = max(3, n_t // 3)
                r = radius * rf * (1.0 - scallop * (0.5 - 0.5 * math.cos(tf * lobes * math.tau)) * rf ** 6)
                p = origin + (u * math.cos(a) + v * math.sin(a)) * r + normal * (thickness * 0.5 * side * (1 - rf * 0.6))
                if i == 0 and j > 0:
                    row.append(row[0])
                    continue
                vert = bm.verts.new(p)
                cols[vert] = color(rf, tf)
                row.append(vert)
            grid.append(row)
        layers.append(grid)
        for i in range(n_r):
            for j in range(n_t):
                a, b, c, d = grid[i][j], grid[i][j + 1], grid[i + 1][j + 1], grid[i + 1][j]
                quad = [a, d, c, b] if side > 0 else [a, b, c, d]
                quad = list(dict.fromkeys(quad))
                if len(quad) >= 3:
                    bm.faces.new(quad)
    # stitch the rim between the two sides
    top, bot = layers[0][n_r], layers[1][n_r]
    for j in range(n_t):
        bm.faces.new([top[j], top[j + 1], bot[j + 1], bot[j]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    lookup = {tuple(round(c, 5) for c in vv.co): col for vv, col in cols.items()}
    return bm, (lambda co, n: lookup.get(tuple(round(c, 5) for c in co), BROWN))


def wing_color(rf, tf):
    """Sunburst: eyespot centred mid-wing, banded chestnut/black, barred grey-brown elsewhere."""
    # eyespot centre in (r, t) space
    dr, dt = (rf - 0.58) / 0.42, (tf - 0.5) / 0.55
    d = math.sqrt(dr * dr + dt * dt)
    base = barred(nh.lerp(GREY, BROWN, 0.6), rf * 6 + tf * 2, freq=9.0, depth=0.55)
    if d < 0.27:
        return nh.lerp(BUFF, ORANGE, nh.smoothstep(0.1, 0.27, d) * 0.4)
    if d < 0.42:
        return BLACK
    if d < 0.66:
        return nh.lerp(ORANGE, CHESTNUT, nh.smoothstep(0.42, 0.66, d))
    if d < 0.82:
        return BLACK
    # dark, finely barred flight feathers toward the rim
    return nh.lerp(base, BROWN_DARK, nh.smoothstep(0.75, 1.0, rf) * 0.6)


def tail_color(rf, tf):
    base = nh.lerp(GREY, BROWN, 0.4)
    if 0.55 < rf < 0.68:
        return BLACK
    if 0.68 <= rf < 0.82:
        return CHESTNUT
    if rf >= 0.92:
        return BLACK
    return barred(base, tf * 12, freq=6.0, depth=0.5)


def body_color(co, n):
    base = nh.lerp(BROWN, GREY, nh.smoothstep(0.0, -0.8, n.z) * 0.6)  # paler underneath
    col = barred(base, co.y * 1.3 + co.z, freq=110.0, depth=0.7)
    # pale throat/belly
    return nh.lerp(col, nh.lerp(WHITE, GREY, 0.5), nh.smoothstep(-0.5, -0.9, n.z) * 0.6)


def head_color(co, n):
    rel = co - HEAD_C
    col = BLACK
    if abs(rel.x) > 0.018:
        # white stripe above the eye (supercilium) and below it (malar)
        if abs(rel.z - 0.017) < 0.0055 or abs(rel.z + 0.013) < 0.0055:
            col = WHITE
    if n.z < -0.6 and rel.y < 0.02:
        col = WHITE  # pale throat
    return col


def add_head(parts, hc):
    """Elongated head with a flat crown, tapering into the bill base."""
    parts.add(nh.ellipsoid(hc, (0.034, 0.055, 0.036), subdivisions=3), BLACK)
    parts.add(nh.ellipsoid(hc + Vector((0, -0.04, -0.006)), (0.02, 0.03, 0.02), subdivisions=2), BLACK)


def plumage(co, n, hc):
    """Head pattern near hc, barred neck and body elsewhere, blended."""
    w = nh.smoothstep(0.075, 0.045, (co - hc - Vector((0, 0.01, 0))).length)
    neck = barred(nh.lerp(BROWN, GREY, 0.25), co.z * 0.7 - co.y * 0.7, freq=150.0, depth=0.55)
    body = body_color(co, n)
    base = nh.lerp(body, neck, nh.smoothstep(-0.1, -0.16, co.y))
    return nh.lerp(base, head_color(co - hc + HEAD_C, n), w)


def add_face(mb, hc):
    for sx in (-1, 1):
        nh.eye(mb, hc + Vector((sx * 0.031, -0.016, 0.004)), (sx * 0.9, -0.3, 0.15), 0.0075, BLACK, iris=EYE,
               lid=False, socket=BLACK)
    bill_pts = [hc + Vector((0, -0.05 - 0.15 * t, -0.006 - 0.012 * t)) for t in (0, 0.25, 0.5, 0.75, 1.0)]
    mb.add(nh.tube(bill_pts, [0.0115, 0.0095, 0.007, 0.004, 0.0], sides=12, scale_xy=(0.7, 1.0)),
           lambda co, n: BILL_LOW if n.z < -0.15 else BILL_TOP)


def build():
    mb = nh.MeshBuilder()

    # Body, neck and head as one fused shell: slim body tilted slightly tail-up as in display,
    # long thin neck curving forward to a level, elongated head
    parts = nh.MeshBuilder()
    body = nh.ellipsoid((0, 0, 0), (0.08, 0.19, 0.085), subdivisions=4)
    nh.transform(body, Matrix.Rotation(math.radians(-12), 4, "X"))
    nh.transform(body, Matrix.Translation(BODY_C))
    parts.add(body, BROWN)
    neck_pts = [BODY_C + Vector(p) for p in ((0, -0.12, 0.02), (0, -0.19, 0.07), (0, -0.25, 0.11), (0, -0.31, 0.135))]
    neck_pts.append(HEAD_C + Vector((0, 0.03, -0.004)))
    parts.add(nh.tube(neck_pts, [0.06, 0.036, 0.03, 0.029, 0.031], sides=14), BROWN)
    add_head(parts, HEAD_C)
    fused = parts.fuse(voxel=0.006, smooth=5, smooth_factor=0.5, max_tris=8000)
    mb.add(fused, lambda co, n: plumage(co, n, HEAD_C))
    add_face(mb, HEAD_C)

    # Fanned wings, tilted to face forward and up
    for sx in (-1, 1):
        shoulder = BODY_C + Vector((sx * 0.06, -0.02, 0.06))
        u = Vector((sx * 1.0, 0.0, 0.0))
        v = Vector((0.0, 0.35, 0.94))
        mb.add(*fan(shoulder, u, v, 0.42, -22, 100, wing_color, n_r=26, n_t=48), smooth=True)

    # Fanned tail behind, raised
    tail_o = BODY_C + Vector((0, 0.15, 0.02))
    mb.add(*fan(tail_o, Vector((1, 0, 0)), Vector((0, 0.75, 0.66)), 0.2, 25, 155, tail_color, n_r=12, n_t=24))

    # Orange legs with a backward-bending ankle and three forward toes
    for sx in (-1, 1):
        hip = BODY_C + Vector((sx * 0.035, 0.03, -0.06))
        knee = Vector((sx * 0.045, 0.06, 0.2))
        foot = Vector((sx * 0.05, 0.0, 0.012))
        mb.add(nh.tube([hip, knee, foot], [0.016, 0.011, 0.01], sides=8), LEGS)
        for ang in (-28, 0, 28):
            a = math.radians(ang)
            tip = foot + Vector((math.sin(a) * 0.06, -math.cos(a) * 0.06, -0.008))
            mb.add(nh.tube([foot, tip], [0.008, 0.0], sides=4), LEGS)
        mb.add(nh.tube([foot, foot + Vector((0, 0.04, -0.008))], [0.007, 0.0], sides=4), LEGS)

    obj = mb.to_object("Sunbittern", roughness=0.6)
    nh.ground_to_zero(obj)
    return obj


def flight_wing_color(t, c, top):
    """Spread wing seen in flight: barred grey-brown, a big sunburst eyespot across the middle of
    the wing (buff centre, black ring, chestnut-orange band, black outer ring), dark barred tips."""
    # eyespot centre in (span, chord) space; the chord axis is squashed so it reads round
    dt, dc = (t - 0.52) / 0.30, (c - 0.5) / 0.62
    d = math.sqrt(dt * dt + dc * dc)
    base = barred(nh.lerp(GREY, BROWN, 0.6), t * 6 + c * 2, freq=9.0, depth=0.55)
    if not top:
        base = nh.lerp(base, GREY, 0.35)
    if d < 0.27:
        return nh.lerp(BUFF, ORANGE, nh.smoothstep(0.1, 0.27, d) * 0.4)
    if d < 0.42:
        return BLACK
    if d < 0.66:
        return nh.lerp(ORANGE, CHESTNUT, nh.smoothstep(0.42, 0.66, d))
    if d < 0.80:
        return BLACK
    return nh.lerp(base, BROWN_DARK, nh.smoothstep(0.8, 1.0, t) * 0.6)


def build_flight():
    mb = nh.MeshBuilder()

    # Body, neck stretched forward and head as one fused shell
    head_c = Vector((0.0, -0.36, 0.03))
    parts = nh.MeshBuilder()
    parts.add(nh.ellipsoid((0, 0, 0), (0.08, 0.19, 0.075), subdivisions=4), BROWN)
    parts.add(nh.tube([(0, -0.12, 0.01), (0, -0.20, 0.02), (0, -0.27, 0.03), (0, -0.33, 0.03)],
                      [0.058, 0.034, 0.029, 0.03], sides=14), BROWN)
    add_head(parts, head_c)
    fused = parts.fuse(voxel=0.006, smooth=5, smooth_factor=0.5, max_tris=7000)
    mb.add(fused, lambda co, n: plumage(co, n, head_c))
    add_face(mb, head_c)

    # Tail fanned flat behind
    mb.add(*fan(Vector((0, 0.14, 0.01)), Vector((1, 0, 0)), Vector((0, 1, 0)), 0.19, 30, 150, tail_color, n_r=12, n_t=24))

    # Orange legs trailing straight back under the tail
    for sx in (-1, 1):
        x = sx * 0.03
        mb.add(nh.tube([(x, 0.05, -0.05), (x, 0.17, -0.05), (x, 0.32, -0.035), (x, 0.40, -0.03)],
                       [0.015, 0.011, 0.009, 0.0], sides=5), LEGS)

    # Broad, rounded wings spread wide: about 1.05 across (wingspan ~1.4x the length)
    for side in (1, -1):
        mb.add(*nh_flight.make_wing(side, 0.53, flight_wing_color, root_x=0.05, y0=0.0, z0=0.02,
                                    leading=((0.0, -0.11), (0.45, -0.14), (0.85, -0.10), (1.0, -0.02)),
                                    chord=((0.0, 0.26), (0.45, 0.27), (0.85, 0.21), (1.0, 0.08)),
                                    dihedral=((0.0, 0.0), (0.5, 0.03), (1.0, 0.04)),
                                    thickness=((0.0, 0.05), (0.45, 0.025), (1.0, 0.006)),
                                    stations=30, chord_points=tuple(i / 16 for i in range(17))))

    return mb.to_object("SunbitternFlight", roughness=0.6)


if __name__ == "__main__":
    if "--flight" in sys.argv:
        nh.run(build_flight, "SunbitternFlight", views=((35, 25), (20, 70), (180, -35)))
    else:
        nh.run(build, "Sunbittern", ground=(0.30, 0.42, 0.24), views=((30, 20), (-90, 8), (15, 65)))
