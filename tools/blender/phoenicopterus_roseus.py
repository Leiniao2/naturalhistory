"""
Procedural low-poly greater flamingo (Phoenicopterus roseus) for map colonies.

A tall adult standing on both very long pink legs (backward-bending "knee" at the
ankle joint, webbed feet): a pale pink, boat-shaped body, folded wings with deep
pink-red coverts on top and the black flight feathers showing along the lower
edge and crossed over the tail, a long thin S-curved neck, a small head with a
yellow eye, and the thick, sharply bent bill - pale pink at the base with a black
tip.

Usage:
  blender --background --python tools/blender/phoenicopterus_roseus.py -- [--flight] [--render out.png]

Output: Assets/Resources/Models/Species/GreaterFlamingo.fbx
Faces -Y, pivot at the feet (ground). About 1.45 tall, 0.75 long (bill to tail).
--flight: GreaterFlamingoFlight.fbx, in flight (nh_flight): the long neck stretched straight out
ahead, the long legs trailing straight out behind, wings spread (deep pink-red coverts, black
flight feathers), pivot at the body centre.
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_flight  # noqa: E402
import nh_model as nh  # noqa: E402
from mathutils import Vector  # noqa: E402

PINK_PALE = (0.96, 0.74, 0.76)   # body plumage
PINK_SHADE = (0.86, 0.60, 0.64)
PINK_NECK = (0.95, 0.66, 0.70)
COVERT = (0.92, 0.30, 0.40)      # deep pink-red wing coverts
COVERT_LIGHT = (0.96, 0.55, 0.60)
BLACK = (0.04, 0.04, 0.05)       # flight feathers
LEG = (0.94, 0.48, 0.55)
LEG_DARK = (0.80, 0.36, 0.44)
BILL = (0.96, 0.78, 0.78)
BILL_TIP = (0.05, 0.05, 0.06)
FACE = (0.98, 0.86, 0.84)        # bare pale skin at the bill base
EYE = (0.95, 0.80, 0.20)
PUPIL = (0.03, 0.02, 0.02)

BODY_Z = 0.86   # height of the body axis above the ground
HEAD_C = Vector((0.0, -0.285, 1.39))


def spline(points, radii, per=4):
    """Catmull-Rom resample of a polyline (and its radii) for a smooth, round curve."""
    pts = [Vector(p) for p in points]
    ext = [pts[0] * 2 - pts[1]] + pts + [pts[-1] * 2 - pts[-2]]
    rx = [radii[0]] + list(radii) + [radii[-1]]
    out_p, out_r = [], []
    for i in range(1, len(ext) - 2):
        p0, p1, p2, p3 = ext[i - 1], ext[i], ext[i + 1], ext[i + 2]
        for k in range(per):
            t = k / per
            t2, t3 = t * t, t * t * t
            out_p.append(0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2
                                + (3 * p1 - p0 - 3 * p2 + p3) * t3))
            out_r.append(rx[i] + (rx[i + 1] - rx[i]) * t)
    out_p.append(pts[-1])
    out_r.append(radii[-1])
    return out_p, out_r


def body_color(co, n):
    c = nh.lerp(PINK_PALE, PINK_SHADE, nh.smoothstep(0.1, -0.9, n.z) * 0.55)
    # slightly deeper pink on the breast
    return nh.lerp(c, PINK_NECK, nh.smoothstep(-0.08, -0.18, co.y) * 0.6)


def wing_color(side):
    """Folded wing: red coverts on top, black flight feathers along the lower edge and rear."""
    def fn(co, n):
        up = n.z
        rear = nh.smoothstep(0.08, 0.20, co.y)
        low = nh.smoothstep(0.05, -0.05, up) * nh.smoothstep(-0.08, 0.0, co.y)  # flight feather edge
        c = nh.lerp(COVERT_LIGHT, COVERT, nh.smoothstep(-0.12, 0.02, co.y))     # paler toward the shoulder
        c = nh.lerp(c, BLACK, max(rear, low))
        return nh.lerp(c, PINK_PALE, nh.smoothstep(-0.10, -0.17, co.y))        # shoulder blends into body
    return fn


def neck_color(co, n):
    return nh.lerp(PINK_NECK, PINK_PALE, 0.3 + 0.3 * max(0.0, n.z))


def bill_color(co, n):
    # bend point is where the bill turns down; everything well past it is black
    d = (co - HEAD_C).length
    c = BILL if d < 0.112 else BILL_TIP
    if d < 0.06:
        c = FACE
    return c


HEAD_STATIONS = [  # (y, top, bottom, half-width) from the head centre: small wedge, forehead into the bill
    (0.04, 0.020, -0.024, 0.022),
    (0.015, 0.033, -0.029, 0.029),
    (-0.012, 0.035, -0.030, 0.030),
    (-0.035, 0.028, -0.029, 0.026),
    (-0.052, 0.022, -0.028, 0.021),
]


def head_loft(hc, sides=20):
    import bmesh
    bm = bmesh.new()
    rings = []
    for y, top, bot, hw in HEAD_STATIONS:
        cz, hh = (top + bot) / 2, (top - bot) / 2
        rings.append([bm.verts.new(hc + Vector((math.cos(a) * hw * (1 + 0.1 * max(0.0, math.sin(a))), y,
                                                cz + math.sin(a) * hh)))
                      for a in (k / sides * math.tau for k in range(sides))])
    for a, b in zip(rings, rings[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            bm.faces.new([a[k], a[j], b[j], b[k]])
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


BILL_PTS = ((0, -0.045, -0.004), (0, -0.075, -0.006), (0, -0.10, -0.012), (0, -0.117, -0.028),
            (0, -0.126, -0.05), (0, -0.128, -0.073), (0, -0.122, -0.09))
BILL_R = [0.028, 0.026, 0.022, 0.017, 0.012, 0.008, 0.0]


def add_head(mb_parts, hc):
    mb_parts.add(head_loft(hc), PINK_PALE)


def add_face(mb, hc, colour_fn):
    for sx in (-1, 1):
        nh.eye(mb, hc + Vector((sx * 0.027, -0.012, 0.01)), (sx * 0.9, -0.3, 0.2), 0.0075, PINK_PALE,
               iris=EYE, lid=False)
    bill, br = spline([hc + Vector(p) for p in BILL_PTS], BILL_R, per=3)
    mb.add(nh.tube(bill, br, sides=14, scale_xy=(0.72, 1.0)), colour_fn)


def plumage(co, n):
    """Fused body/neck/head colour by position: pale pink body, deeper neck, pale face."""
    if co.z > BODY_Z + 0.12 or co.y < -0.6:
        return neck_color(co, n)
    return body_color(co, n)


def fused_color(co, n):
    side = 1 if co.x >= 0 else -1
    on_wing = (abs(co.x) > 0.035 and abs(co.z - (BODY_Z + 0.03)) < 0.06 and -0.16 < co.y < 0.28
               and n.z > -0.4 and abs(n.x) > 0.35)
    if co.z > BODY_Z + 0.06 and abs(co.x) < 0.06 and 0.0 < co.y < 0.25:
        return COVERT_LIGHT  # loose scapulars over the back
    return wing_color(side)(co, n) if on_wing else plumage(co, n)


def build():
    parts = nh.MeshBuilder()
    mb = parts

    # Plump, boat-shaped body: rounded breast at -Y, tapering to a short tail at +Y
    profile = [(-0.20, 0.0, 0.02), (-0.19, 0.04, 0.018), (-0.165, 0.072, 0.012), (-0.12, 0.092, 0.006),
               (-0.06, 0.102, 0.0), (0.0, 0.104, 0.0), (0.06, 0.10, 0.004), (0.12, 0.088, 0.012),
               (0.18, 0.066, 0.024), (0.23, 0.042, 0.034), (0.27, 0.02, 0.042), (0.29, 0.0, 0.046)]
    mb.add(nh.tube([(0, y, BODY_Z + dz) for y, _, dz in profile], [r for _, r, _ in profile],
                   sides=24, scale_xy=(0.82, 1.0)), body_color)

    # Folded wings along the flanks and back, primaries crossing over the tail
    wings_black = []
    for side in (-1, 1):
        wing = nh.ellipsoid((side * 0.052, 0.06, BODY_Z + 0.03), (0.05, 0.22, 0.06), subdivisions=4,
                            deform=lambda v: 1.0 - 0.18 * max(0.0, v.y) ** 2)
        parts.add(wing, wing_color(side))
        wings_black.append(nh.tube([(side * 0.04, 0.20, BODY_Z + 0.04), (side * 0.025, 0.30, BODY_Z + 0.05),
                        (side * 0.01, 0.37, BODY_Z + 0.045)], [0.032, 0.018, 0.0], sides=6,
                       scale_xy=(1.0, 0.45)))
    # loose, drooping scapulars over the back in deep pink
    mb.add(nh.ellipsoid((0, 0.10, BODY_Z + 0.075), (0.06, 0.15, 0.03), subdivisions=2), COVERT_LIGHT)

    # Long thin S-curved neck: forward from the breast, back over itself, then forward to the head
    neck = [(0, -0.15, BODY_Z + 0.03), (0, -0.21, BODY_Z + 0.08), (0, -0.25, BODY_Z + 0.15),
            (0, -0.255, BODY_Z + 0.22), (0, -0.22, BODY_Z + 0.29), (0, -0.175, BODY_Z + 0.35),
            (0, -0.165, BODY_Z + 0.42), (0, -0.19, BODY_Z + 0.49), (0, -0.235, BODY_Z + 0.52),
            HEAD_C + Vector((0, 0.03, -0.005))]
    neck, nr = spline(neck, [0.055, 0.032, 0.025, 0.022, 0.021, 0.021, 0.021, 0.022, 0.024, 0.027])
    parts.add(nh.tube(neck, nr, sides=12, cap_start=False), neck_color)
    add_head(parts, HEAD_C)

    # one seamless shell: body, folded wings, scapulars, S-neck and wedge head
    shell = parts.fuse(voxel=0.0055, smooth=4, smooth_factor=0.5, max_tris=9000)
    mb = nh.MeshBuilder()
    mb.add(shell, fused_color)
    for w in wings_black:
        mb.add(w, BLACK)
    add_face(mb, HEAD_C, bill_color)

    # Very long pink legs: thigh hidden in the belly, the backward "knee" (ankle) halfway down
    for sx in (-1, 1):
        x = sx * 0.035
        leg = [(x, 0.03, BODY_Z - 0.05), (x * 1.05, 0.045, BODY_Z - 0.14), (x * 1.1, 0.06, 0.44),
               (x * 1.15, 0.03, 0.22), (x * 1.2, 0.0, 0.015)]
        mb.add(nh.tube(leg, [0.017, 0.012, 0.012, 0.0105, 0.0095], sides=6), LEG)
        mb.add(nh.ellipsoid((x * 1.1, 0.06, 0.44), (0.016, 0.017, 0.022), subdivisions=1), LEG_DARK)  # ankle joint
        # webbed foot: three forward toes joined by a web
        foot = Vector((x * 1.2, 0.0, 0.008))
        tips = []
        for ang in (-30, 0, 30):
            a = math.radians(ang)
            tip = foot + Vector((math.sin(a) * 0.075, -math.cos(a) * 0.075, -0.004))
            tips.append(tip)
            mb.add(nh.tube([foot, (foot + tip) / 2, tip], [0.008, 0.0065, 0.0], sides=4), LEG)
        web = [foot + Vector((0, 0, 0.002))] + [t * 0.85 + foot * 0.15 + Vector((0, 0, 0.002)) for t in tips]
        mb.add(nh.flat_panel(web, thickness=0.004), LEG)
        mb.add(nh.tube([foot, foot + Vector((0, 0.025, 0))], [0.006, 0.0], sides=4), LEG)

    obj = mb.to_object("GreaterFlamingo", roughness=0.65)
    nh.ground_to_zero(obj)
    return obj


def flight_wing_color(t, c, top):
    """Spread wing: deep pink-red coverts over the inner wing, all the flight feathers black
    (secondaries along the trailing edge, the whole outer hand)."""
    hand = nh.smoothstep(0.52, 0.62, t)
    trailing = nh.smoothstep(0.42, 0.55, c)
    black = max(hand, trailing)
    cov = nh.lerp(COVERT, COVERT_LIGHT, nh.smoothstep(0.3, 0.0, t) * 0.5) if top else nh.lerp(COVERT, PINK_PALE, 0.25)
    return nh.lerp(cov, BLACK, black)


def build_flight():
    mb = nh.MeshBuilder()
    parts = mb

    # The same boat-shaped body, level, its axis through the pivot
    profile = [(-0.20, 0.0, 0.02), (-0.19, 0.04, 0.018), (-0.165, 0.072, 0.012), (-0.12, 0.092, 0.006),
               (-0.06, 0.102, 0.0), (0.0, 0.104, 0.0), (0.06, 0.10, 0.004), (0.12, 0.088, 0.012),
               (0.18, 0.066, 0.024), (0.23, 0.042, 0.034), (0.27, 0.02, 0.042), (0.29, 0.0, 0.046)]
    mb.add(nh.tube([(0, y, dz - 0.01) for y, _, dz in profile], [r for _, r, _ in profile],
                   sides=24, scale_xy=(0.82, 1.0)), body_color)

    # Long thin neck stretched straight out ahead, drooping just a little
    head_c = Vector((0.0, -0.80, -0.02))
    neck = [(0, -0.15, 0.0), (0, -0.30, -0.01), (0, -0.45, -0.02), (0, -0.60, -0.025), (0, -0.72, -0.022),
            head_c + Vector((0, 0.03, -0.002))]
    neck, nr = spline(neck, [0.055, 0.026, 0.022, 0.021, 0.023, 0.027])
    parts.add(nh.tube(neck, nr, sides=12, cap_start=False), neck_color)
    add_head(parts, head_c)
    shell = parts.fuse(voxel=0.0065, smooth=4, smooth_factor=0.5, max_tris=7000)
    mb = nh.MeshBuilder()
    mb.add(shell, plumage)

    def flying_bill(co, n):
        return bill_color(co - head_c + HEAD_C, n)

    add_face(mb, head_c, flying_bill)

    # Very long pink legs trailing straight out behind the tail, feet together
    for sx in (-1, 1):
        x = sx * 0.03
        leg = [(x, 0.05, -0.06), (x, 0.20, -0.06), (x, 0.42, -0.04), (x, 0.66, -0.02), (x, 0.80, -0.01)]
        mb.add(nh.tube(leg, [0.017, 0.012, 0.011, 0.0095, 0.006], sides=6), LEG)
        mb.add(nh.ellipsoid((x, 0.42, -0.04), (0.014, 0.018, 0.014), subdivisions=1), LEG_DARK)  # ankle joint
        mb.add(nh.tube([(x, 0.80, -0.01), (x * 1.6, 0.87, -0.008), (x * 1.8, 0.89, -0.006)],
                       [0.009, 0.006, 0.0], sides=4), LEG)  # folded toes

    # Wings spread, about 1.55 across: long, fairly narrow, pointed hand
    for side in (1, -1):
        mb.add(*nh_flight.make_wing(side, 0.78, flight_wing_color, root_x=0.05, y0=0.02, z0=0.02,
                                    leading=((0.0, -0.12), (0.45, -0.16), (0.8, -0.08), (1.0, 0.06)),
                                    chord=((0.0, 0.28), (0.45, 0.25), (0.8, 0.16), (1.0, 0.03)),
                                    thickness=((0.0, 0.06), (0.45, 0.03), (1.0, 0.006)),
                                    stations=18, chord_points=tuple(i / 10 for i in range(11))))

    return mb.to_object("GreaterFlamingoFlight", roughness=0.65)


if __name__ == "__main__":
    if "--flight" in sys.argv:
        nh.run(build_flight, "GreaterFlamingoFlight", views=((35, 25), (20, 70), (180, -35)))
    else:
        nh.run(build, "GreaterFlamingo", ground=(0.45, 0.52, 0.36), views=((40, 18), (-90, 5), (25, 65)))
