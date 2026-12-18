"""
Procedural low-poly common kingfisher (Alcedo atthis), sitting upright as if perched.

Compact, chunky bird with a big head and a long black dagger bill; electric
blue-turquoise crown (barred with paler spots), back and folded wings, a bright
turquoise stripe down the back, orange-rufous underparts and cheek patch, white
throat and neck patch, a very short dark-blue tail and tiny red feet. Only the bird
is modelled (no perch): it stands on its feet at z = 0.

Usage:
  blender --background --python tools/blender/common_kingfisher.py -- [--flight] [--render out.png]

Output: Assets/Resources/Models/Species/CommonKingfisher.fbx
Faces -Y, pivot on the ground (under the feet).
--flight: CommonKingfisherFlight.fbx, in flight (nh_flight): body level, dagger bill
forward, short rounded wings spread (blue with turquoise-spotted coverts above, orange-buff
below), the turquoise back stripe and rump showing, feet tucked; pivot at the body centre.
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_flight  # noqa: E402
import nh_model as nh  # noqa: E402
from mathutils import Matrix, Vector, noise  # noqa: E402

BLUE = (0.03, 0.38, 0.58)        # wing / crown blue
BLUE_DARK = (0.02, 0.16, 0.36)
TURQUOISE = (0.10, 0.75, 0.85)   # back stripe, crown spots
ORANGE = (0.92, 0.42, 0.10)
ORANGE_DEEP = (0.78, 0.30, 0.06)
WHITE = (0.96, 0.94, 0.88)
BILL = (0.06, 0.05, 0.05)
FEET = (0.90, 0.22, 0.15)
EYE = (0.02, 0.02, 0.02)

FOOT_Z = 0.34      # height of the soles before grounding (the bird stands on its feet)
BODY_C = Vector((0.0, 0.03, FOOT_Z + 0.15))
HEAD_C = Vector((0.0, -0.06, FOOT_Z + 0.37))


def _grain(co, amount=0.08):
    return 1.0 + amount * noise.noise(co * 60.0)


def _shade(col, co, amount=0.08):
    g = _grain(co, amount)
    return tuple(max(0.0, min(1.0, c * g)) for c in col)


def body_color(co, n):
    """Position-based (not normal-based, which banded along the facets): orange breast and belly
    in front of a line running down the flank, blue-green above and behind; a turquoise back
    stripe; the orange deepening low on the belly."""
    rel = co - BODY_C
    # distance of the point in front of the "flank line" (front = -Y, tilted with the body)
    front = -(rel.y + 0.035) + 0.35 * (rel.z - 0.02) - 0.5 * max(0.0, abs(co.x) - 0.05)
    belly = nh.smoothstep(-0.012, 0.02, front)
    col = nh.lerp(nh.lerp(BLUE, TURQUOISE, 0.25), ORANGE, belly)
    col = nh.lerp(col, ORANGE_DEEP, belly * nh.smoothstep(0.02, -0.1, rel.z) * 0.5)
    chin = nh.smoothstep(0.13, 0.155, rel.z) * belly * nh.smoothstep(0.05, 0.03, abs(co.x))
    col = nh.lerp(col, WHITE, chin)
    stripe = nh.smoothstep(0.03, 0.0, abs(co.x)) * nh.smoothstep(-0.01, 0.03, rel.y + 0.2 * rel.z)
    col = nh.lerp(col, TURQUOISE, stripe * (1 - belly))
    return _shade(col, co)


def head_color(co, n):
    """Kingfisher face: blue crown barred turquoise; orange loral spot and ear coverts in one
    band through the eye; a blue moustache below it; white throat; white neck patch behind
    the orange ear coverts."""
    rel = co - HEAD_C
    side = abs(rel.x)
    col = BLUE
    if rel.z > 0.015 and math.sin(rel.y * 230) * math.sin(rel.x * 200 + rel.z * 80) > 0.45:
        col = nh.lerp(BLUE, TURQUOISE, 0.7)
    lateral = nh.smoothstep(0.025, 0.05, side)
    # orange band: from the bill base through the eye to the ear coverts
    band = lateral * nh.smoothstep(-0.012, -0.002, rel.z) * nh.smoothstep(0.032, 0.022, rel.z + 0.12 * max(0.0, rel.y)) \
        * nh.smoothstep(0.07, 0.05, rel.y)
    col = nh.lerp(col, ORANGE, band)
    # white neck patch behind and below the ear coverts
    patch = nh.smoothstep(0.02, 0.04, side) * nh.smoothstep(0.045, 0.06, rel.y) * nh.smoothstep(0.115, 0.095, rel.y) \
        * nh.smoothstep(-0.05, -0.035, rel.z) * nh.smoothstep(0.018, 0.006, rel.z)
    col = nh.lerp(col, WHITE, patch)
    # white throat and chin under the moustache
    throat = nh.smoothstep(-0.028, -0.04, rel.z) * nh.smoothstep(0.05, 0.03, side)
    col = nh.lerp(col, WHITE, throat * nh.smoothstep(0.07, 0.03, rel.y))
    return _shade(col, co, 0.05)


def folded_wing(side):
    """Folded wing lying along the flank from the shoulder down to just short of the tail tip:
    a flattened, tapering blade, blue with turquoise-spotted coverts, darker flight feathers."""
    top = BODY_C + Vector((side * 0.064, -0.045, 0.13))
    tip = BODY_C + Vector((side * 0.035, 0.19, -0.09))
    pts = [top.lerp(tip, k / 6) + Vector((side * 0.012 * math.sin(math.pi * k / 6), 0, 0)) for k in range(7)]
    rr = [0.05, 0.066, 0.066, 0.058, 0.045, 0.028, 0.0]
    bm = nh.tube(pts, rr, sides=18, scale_xy=(0.26, 1.0))

    def color(co, n):
        u = (co - top).dot((tip - top).normalized()) / (tip - top).length
        col = nh.lerp(nh.lerp(BLUE, TURQUOISE, 0.2), BLUE_DARK, nh.smoothstep(0.45, 0.9, u))
        spots = math.sin(co.y * 330 + co.z * 90) * math.sin(co.z * 300)
        if u < 0.55 and spots > 0.5:
            col = nh.lerp(col, TURQUOISE, 0.8)
        # flight-feather edges: fine pale lines along the folded primaries
        if u > 0.55 and math.sin(co.z * 420) > 0.85:
            col = nh.lerp(col, TURQUOISE, 0.35)
        # a turquoise edge to the back where the wings part
        return nh.lerp(col, TURQUOISE, nh.smoothstep(0.03, 0.01, abs(co.x)) * 0.6)
    return bm, color


def dagger_bill(base, tip, depth, flat=0.62):
    """Long straight dagger bill: deep at the base, tapering to a sharp point."""
    base, tip = Vector(base), Vector(tip)
    pts = [base.lerp(tip, k / 8) for k in range(9)]
    rr = [depth * 0.5 * (1 - k / 8) ** 1.25 + 0.0012 for k in range(9)]
    rr[-1] = 0.0
    return nh.tube(pts, rr, sides=14, scale_xy=(flat, 1.0))


# ---------------------------------------------------------------- wedge head + bill
# The head is not a ball: a long wedge with a flat crown whose forehead slopes straight into the
# culmen, deeper than wide at the bill base, merging into the body with no neck waist. Stations
# (y, top z, bottom z, half-width) relative to the head centre; the culmen line is
# z = 0.064 - 0.316 * (-0.02 - y) from the forehead to the bill tip.
TIP_Y = -0.33


def _culmen(y):
    return 0.064 - 0.316 * (-0.02 - y)


HEAD_STATIONS = [
    (0.12, 0.035, -0.08, 0.055),
    (0.08, 0.058, -0.08, 0.07),
    (0.04, 0.068, -0.075, 0.077),
    (0.0, 0.069, -0.068, 0.077),
    (-0.02, _culmen(-0.02), -0.062, 0.072),
    (-0.045, _culmen(-0.045), -0.053, 0.06),
    (-0.07, _culmen(-0.07), -0.045, 0.044),
    (-0.09, _culmen(-0.09), -0.04, 0.024),
]
BILL_STATIONS = [(-0.085, _culmen(-0.085), -0.04, 0.019)] + [
    (y, _culmen(y), -0.04 + 0.006 * t, 0.019 * (1 - t) ** 1.1 + 0.0008)
    for t, y in ((t, -0.085 + (TIP_Y + 0.085) * t) for t in (0.15, 0.3, 0.45, 0.6, 0.75, 0.88, 0.96))
] + [(TIP_Y, _culmen(TIP_Y) - 0.002, _culmen(TIP_Y) - 0.002, 0.0)]


def _loft(hc, stations, sides=24, ridge=0.0):
    """Closed loft through elliptical sections (y, top, bottom, half-width) placed at hc.
    ridge > 0 pinches the top of the section into a keel (the bill's culmen ridge)."""
    import bmesh
    bm = bmesh.new()
    rings = []
    for y, top, bot, hw in stations:
        cz, hh = (top + bot) / 2, (top - bot) / 2
        if hw <= 1e-6 and hh <= 1e-6:
            rings.append([bm.verts.new(hc + Vector((0, y, cz)))])
            continue
        ring = []
        for k in range(sides):
            a = k / sides * math.tau
            sx, sz = math.cos(a), math.sin(a)
            w = hw * (1 - ridge * max(0.0, sz) ** 2)
            ring.append(bm.verts.new(hc + Vector((sx * w, y, cz + sz * hh))))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        if len(b) == 1:
            for k in range(len(a)):
                bm.faces.new([a[k], a[(k + 1) % len(a)], b[0]])
        else:
            for k in range(len(a)):
                j = (k + 1) % len(a)
                bm.faces.new([a[k], a[j], b[j], b[k]])
    if len(rings[0]) > 1:
        bm.faces.new(list(reversed(rings[0])))
    if len(rings[-1]) > 1:
        bm.faces.new(rings[-1])
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def wedge_head(hc):
    return _loft(hc, HEAD_STATIONS, sides=28)


def wedge_bill(hc):
    return _loft(hc, BILL_STATIONS, sides=20, ridge=0.35)


def eye_point(hc):
    return hc + Vector((0.0, -0.035, 0.022))


def perched_shells():
    s = []
    # body: upright (~40 degrees from vertical), compact but sleek, running without a waist
    # into the big head (kingfishers have no visible neck)
    axis = [(0.16, 0.03), (0.11, 0.07), (0.05, 0.13), (0.0, 0.2), (-0.035, 0.26), (-0.055, 0.31),
            (-0.062, 0.345)]
    rr = [0.035, 0.066, 0.09, 0.094, 0.088, 0.08, 0.076]
    s.append(nh.tube([(0, y, FOOT_Z + z) for y, z in axis], rr, sides=24, scale_xy=(0.88, 1.0)))
    s.append(nh.ellipsoid(BODY_C + Vector((0, -0.05, 0.03)), (0.08, 0.08, 0.1), subdivisions=3))  # breast
    # big head: flat crown, long forehead running into the heavy bill base
    s.append(wedge_head(HEAD_C))
    return s


def build():
    parts = nh.MeshBuilder()
    for sh in perched_shells():
        parts.add(sh, BLUE)
    fused = parts.fuse(voxel=0.005, smooth=6, smooth_factor=0.5, max_tris=11000)
    mb = nh.MeshBuilder()
    def blend(co, n):
        w = nh.smoothstep(-0.05, 0.06, co.z - (FOOT_Z + 0.30 + 0.25 * (co.y + 0.04)))
        col = nh.lerp(body_color(co, n), head_color(co, n), w)
        rel = co - HEAD_C
        # white neck patch behind the orange ear coverts, drawn over the head/body blend
        patch = nh.smoothstep(0.025, 0.045, abs(rel.x)) * nh.smoothstep(0.025, 0.045, rel.y) \
            * nh.smoothstep(0.13, 0.11, rel.y) * nh.smoothstep(-0.085, -0.065, rel.z) * nh.smoothstep(0.02, 0.005, rel.z)
        return nh.lerp(col, WHITE, patch)
    mb.add(fused, blend)
    for sx in (-1, 1):
        nh.eye(mb, eye_point(HEAD_C) + Vector((sx * 0.062, 0, 0)), (sx * 0.9, -0.3, 0.2), 0.0135, BLUE, iris=EYE)
    mb.add(wedge_bill(HEAD_C), BILL)
    for sx in (-1, 1):
        mb.add(*folded_wing(sx))
    # very short dark-blue tail poking out below the wingtips
    tail_pts = [BODY_C + Vector(p) for p in ((0, 0.13, -0.10), (0, 0.18, -0.125), (0, 0.21, -0.14), (0, 0.22, -0.145))]
    mb.add(nh.tube(tail_pts, [0.035, 0.034, 0.03, 0.0], sides=10, scale_xy=(1.0, 0.3)), BLUE_DARK)
    # tiny red feet gripping forward, the lowest point of the model
    for sx in (-1, 1):
        hip = Vector((sx * 0.032, 0.03, FOOT_Z + 0.05))
        ank = Vector((sx * 0.034, 0.012, FOOT_Z + 0.014))
        mb.add(nh.tube([hip, ank], [0.012, 0.009], sides=6), FEET)
        for dx, dy in ((-0.012, -0.035), (0.0, -0.04), (0.012, -0.032), (0.0, 0.025)):
            mb.add(nh.tube([ank, ank + Vector((sx * dx, dy, -0.008))], [0.007, 0.003], sides=5), FEET)

    obj = mb.to_object("CommonKingfisher", roughness=0.45)
    nh.ground_to_zero(obj)
    return obj


UNDERWING = (0.90, 0.62, 0.38)


def flight_wing_color(t, c, top):
    """Short rounded wing: orange-buff below; above blue, with turquoise spots on the coverts near
    the leading edge and darker blue flight feathers toward the tip and trailing edge."""
    if not top:
        return nh.lerp(UNDERWING, BLUE_DARK, nh.smoothstep(0.7, 1.0, t) * nh.smoothstep(0.4, 0.8, c) * 0.6)
    col = nh.lerp(BLUE, BLUE_DARK, max(nh.smoothstep(0.55, 0.85, t), nh.smoothstep(0.55, 0.85, c)) * 0.8)
    coverts = (1 - nh.smoothstep(0.35, 0.5, c)) * (1 - nh.smoothstep(0.5, 0.65, t))
    if math.sin(t * 60) * math.sin(c * 40) > 0.45:
        col = nh.lerp(col, TURQUOISE, 0.75 * coverts)
    return col


def build_flight():
    mb = nh.MeshBuilder()
    # Chunky body, level (belly orange below, blue with the turquoise stripe above)
    body_c = Vector((0.0, 0.0, 0.0))

    def flight_body_color(co, n):
        belly = nh.smoothstep(0.1, -0.35, n.z)
        col = nh.lerp(BLUE, ORANGE, belly)
        col = nh.lerp(col, ORANGE_DEEP, belly * nh.smoothstep(-0.03, -0.09, co.z) * 0.5)
        stripe = nh.smoothstep(0.04, 0.0, abs(co.x)) * nh.smoothstep(0.3, 0.7, n.z)
        return nh.lerp(col, TURQUOISE, stripe * (1 - belly))

    parts = nh.MeshBuilder()
    parts.add(nh.tube([(0, y, z) for y, z in ((0.14, 0.01), (0.09, 0.0), (0.0, -0.005), (-0.09, 0.0), (-0.15, 0.015))],
                      [0.035, 0.075, 0.092, 0.085, 0.07], sides=18, scale_xy=(1.0, 0.92)), BLUE)
    fh = Vector((0, -0.21, 0.03))
    parts.add(wedge_head(fh), BLUE)
    fused = parts.fuse(voxel=0.005, smooth=6, smooth_factor=0.5, max_tris=9000)
    off = HEAD_C - fh
    def fblend(co, n):
        w = nh.smoothstep(0.03, -0.03, co.y - (-0.14 - 0.3 * (co.z - 0.02)))
        return nh.lerp(flight_body_color(co, n), head_color(co + off, n), w)
    mb.add(fused, fblend)
    for sx in (-1, 1):
        nh.eye(mb, eye_point(fh) + Vector((sx * 0.062, 0, 0)), (sx * 0.9, -0.3, 0.2), 0.0135, BLUE, iris=EYE)
    mb.add(wedge_bill(fh), BILL)

    # Very short dark-blue tail behind the turquoise rump
    mb.add(nh.tube([(0, 0.12, 0.01), (0, 0.19, 0.012), (0, 0.235, 0.012)], [0.04, 0.035, 0.0], sides=6,
                   scale_xy=(1.0, 0.3)), BLUE_DARK)

    # Tiny red feet tucked under the belly
    for sx in (-1, 1):
        mb.add(nh.tube([(sx * 0.03, 0.04, -0.075), (sx * 0.032, 0.09, -0.07), (sx * 0.033, 0.12, -0.065)],
                       [0.013, 0.011, 0.0], sides=5), FEET)

    # Short, rounded wings spread from the shoulders, ~0.9 across
    for side in (1, -1):
        mb.add(*nh_flight.make_wing(side, 0.45, flight_wing_color, root_x=0.06, y0=0.0, z0=0.035,
                                    leading=((0.0, -0.08), (0.45, -0.1), (0.8, -0.08), (1.0, -0.02)),
                                    chord=((0.0, 0.2), (0.45, 0.2), (0.8, 0.17), (1.0, 0.07)),
                                    dihedral=((0.0, 0.0), (0.45, 0.03), (1.0, 0.02)),
                                    thickness=((0.0, 0.05), (0.45, 0.025), (1.0, 0.006))))

    return mb.to_object("CommonKingfisherFlight", roughness=0.45)


if __name__ == "__main__":
    if "--flight" in sys.argv:
        nh.run(build_flight, "CommonKingfisherFlight", views=((35, 25), (20, 70), (180, -35)))
    else:
        nh.run(build, "CommonKingfisher", ground=(0.32, 0.45, 0.25), views=((35, 20), (-90, 8), (20, 65)))
