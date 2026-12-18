"""
Procedural low-poly mandarin duck drake (Aix galericulata), swimming.

Red bill with a pale tip, a broad white crescent sweeping back from above the
eye into a shaggy green-and-copper crest, a bright orange "whisker" ruff on the
face and neck, the two upright orange "sail" feathers on the back, a deep
purple-maroon breast with two bold white-and-black vertical bars, warm buff
flanks, a dark olive-brown back and a raised tail.

Usage:
  blender --background --python tools/blender/mandarin_duck.py -- [--flight] [--female] [--render out.png]

Output: Assets/Resources/Models/Species/MandarinDuck.fbx
Faces -Y, pivot at the WATERLINE (z = 0); only the keel sits below it. ~0.55 long.
--flight: MandarinDuckFlight.fbx, in flight (nh_flight): neck stretched out level, the sails
laid flat, feet tucked under the tail, fast pointed wings spread (dark olive-brown, a blue-green
speculum with a white trailing edge), pivot at the body centre.
--female: the duck (MandarinDuckFemale.fbx / MandarinDuckFemaleFlight.fbx, species.json
femaleModel / femaleFlightModel), the same shape without sails or crest: a soft grey head with a
white eye-ring and a thin white stripe running back from it, a pale throat, a greyish bill with a
pale nail, grey-brown back, a brown breast and flanks dappled with pale spots, a whitish belly.
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_flight  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_b2_quaternary_kit as qk  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

MAROON = (0.34, 0.07, 0.22)
WHITE = (0.96, 0.96, 0.94)
BLACK = (0.03, 0.03, 0.04)
BUFF = (0.95, 0.66, 0.34)
BUFF_LIGHT = (0.98, 0.78, 0.50)
BUFF_DARK = (0.70, 0.44, 0.20)
ORANGE = (1.00, 0.48, 0.08)
ORANGE_PALE = (1.00, 0.72, 0.36)
OLIVE = (0.27, 0.24, 0.14)
OLIVE_DARK = (0.12, 0.11, 0.07)
GREEN = (0.06, 0.32, 0.20)
COPPER = (0.62, 0.30, 0.10)
FACE = (0.98, 0.86, 0.66)
BILL = (0.90, 0.08, 0.08)
NAIL = (0.99, 0.88, 0.78)
EYE = (0.05, 0.03, 0.02)
BLUE = (0.16, 0.22, 0.52)

FEMALE = "--female" in sys.argv
HEN_GREY = (0.46, 0.45, 0.43)
HEN_CROWN = (0.30, 0.29, 0.27)
HEN_BROWN = (0.42, 0.34, 0.25)
HEN_BACK = (0.30, 0.27, 0.21)
HEN_SPOT = (0.86, 0.80, 0.68)
HEN_BELLY = (0.90, 0.88, 0.82)
HEN_BILL = (0.48, 0.44, 0.42)
HEN_NAIL = (0.80, 0.66, 0.58)

BODY_C = Vector((0.0, 0.01, 0.036))
BODY_R = (0.102, 0.215, 0.09)
HEAD = Vector((0.0, -0.19, 0.198))
HEAD_R = (0.049, 0.062, 0.055)
CREST_C = HEAD + Vector((0.0, 0.05, -0.008))
CREST_R = (0.04, 0.11, 0.042)
CREST_TILT = -0.5  # radians about X: slopes down toward the back


def body_deform(v):
    """Radial multiplier on the unit sphere: flatter keel, fuller breast."""
    k = 1.0
    if v.z < 0:
        k *= 1.0 - 0.4 * (-v.z) ** 2
    if v.y < 0:
        k *= 1.0 + 0.07 * (-v.y)
    return k


def inside_body(p):
    v = Vector(((p.x - BODY_C.x) / BODY_R[0], (p.y - BODY_C.y) / BODY_R[1], (p.z - BODY_C.z) / BODY_R[2]))
    return v.length < body_deform(v.normalized()) if v.length > 1e-9 else True


def inside_head(p):
    d = p - HEAD
    if (d.x / HEAD_R[0]) ** 2 + (d.y / HEAD_R[1]) ** 2 + (d.z / HEAD_R[2]) ** 2 < 1.0:
        return True
    c = Matrix.Rotation(-CREST_TILT, 3, "X") @ (p - CREST_C)
    return (c.x / CREST_R[0]) ** 2 + (c.y / CREST_R[1]) ** 2 + (c.z / CREST_R[2]) ** 2 < 1.0


def surface_point(inside, origin, direction, max_dist=0.3):
    """Bisects along a ray from an interior origin to the surface of `inside`."""
    lo, hi = 0.0, max_dist
    direction = Vector(direction).normalized()
    for _ in range(24):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if inside(origin + direction * mid) else (lo, mid)
    return origin + direction * lo


def body_color(co, n):
    # warm buff flanks, lighter low down, with a faint darker scallop pattern
    t = nh.smoothstep(BODY_C.z + 0.04, BODY_C.z - 0.02, co.z)
    col = nh.lerp(BUFF, BUFF_LIGHT, t * 0.6)
    scallop = 0.5 + 0.5 * math.sin(co.y * 140.0 + math.sin(co.z * 90.0) * 2.0)
    col = nh.lerp(col, BUFF_DARK, scallop * 0.22)
    # dark olive-brown back on top
    col = nh.lerp(col, OLIVE, nh.smoothstep(0.78, 0.93, n.z))
    # deep maroon breast in front of the bars
    col = nh.lerp(col, MAROON, nh.smoothstep(-0.085, -0.10, co.y))
    # dark rump and raised tail coverts
    col = nh.lerp(col, OLIVE_DARK, nh.smoothstep(0.15, 0.21, co.y))
    # keel below the waterline
    return nh.lerp(col, BUFF_DARK, nh.smoothstep(0.004, -0.015, co.z) * 0.7)


def head_color(co, n):
    d = co - HEAD
    # crown and forehead: glossy green shading to copper toward the back
    crown = nh.lerp(GREEN, COPPER, nh.smoothstep(-0.01, 0.07, d.y))
    # face below the white band: pale in front of the eye, bright orange cheeks behind/below
    face = nh.lerp(ORANGE, FACE, nh.smoothstep(-0.025, -0.05, d.y) * nh.smoothstep(-0.03, 0.0, d.z))
    band_z = 0.008 - 0.3 * max(0.0, d.y + 0.02)  # the white band sits on this line; crown above, face below
    return crown if d.z > band_z else face


def hen_body_color(co, n):
    # brown breast and flanks dappled with pale spots, whitish low on the belly
    col = HEN_BROWN
    spot = math.sin(co.y * 75.0 + co.z * 20.0) * math.sin(co.z * 85.0 + co.x * 40.0)
    if co.z < BODY_C.z + 0.05 and co.y < 0.12 and spot > 0.45:
        col = nh.lerp(col, HEN_SPOT, 0.8)
    col = nh.lerp(col, HEN_BELLY, nh.smoothstep(BODY_C.z - 0.01, BODY_C.z - 0.05, co.z) * nh.smoothstep(0.1, -0.05, co.y))
    # plain grey-brown back, darker rump and tail coverts
    col = nh.lerp(col, HEN_BACK, nh.smoothstep(0.78, 0.93, n.z))
    col = nh.lerp(col, OLIVE_DARK, nh.smoothstep(0.15, 0.21, co.y) * 0.7)
    return nh.lerp(col, BUFF_DARK, nh.smoothstep(0.004, -0.015, co.z) * 0.5)


def hen_head_color(co, n):
    d = co - HEAD
    # soft grey, darker on the crown, a pale throat and chin
    col = nh.lerp(HEN_GREY, HEN_CROWN, nh.smoothstep(0.01, 0.035, d.z))
    return nh.lerp(col, HEN_BELLY, nh.smoothstep(-0.015, -0.04, d.z) * nh.smoothstep(0.02, -0.03, d.y) * 0.8)


def inside_hen_head(p):
    d = p - HEAD
    return (d.x / HEAD_R[0]) ** 2 + (d.y / HEAD_R[1]) ** 2 + (d.z / HEAD_R[2]) ** 2 < 1.0


# the duck's head as one loft (no ball head): a steep forehead rising from the bill, a rounded
# crown and a soft, bushy nape swelling back into the neck. (dy, dz, half width, up, down) from HEAD
HEN_HEAD = (
    (-0.050, -0.010, 0.016, 0.017, 0.013),
    (-0.044, -0.004, 0.026, 0.029, 0.021),
    (-0.030, 0.002, 0.037, 0.043, 0.033),
    (-0.010, 0.004, 0.045, 0.051, 0.041),
    (0.012, 0.002, 0.047, 0.053, 0.045),
    (0.032, -0.004, 0.044, 0.053, 0.047),
    (0.048, -0.016, 0.040, 0.046, 0.049),
    (0.058, -0.034, 0.036, 0.032, 0.044),
    (0.062, -0.052, 0.034, 0.024, 0.036),
    (0.064, -0.060, 0.0, 0.0, 0.0),
)
HEN_EYE = (-0.026, 0.006)       # (dy, dz) from HEAD
HEN_STRIPE = ((-0.018, 0.004), (0.020, -0.004), (0.050, -0.016))   # the white line back from the eye


def hen_head_loft(at):
    return qk.loft([(tuple(at + Vector((0, dy, dz))), w, u, d) for dy, dz, w, u, d in HEN_HEAD], sides=28, sub=3)


def _seg_dist(py, pz, a, b):
    ay, az = a
    by, bz = b
    vy, vz = by - ay, bz - az
    t = max(0.0, min(1.0, ((py - ay) * vy + (pz - az) * vz) / (vy * vy + vz * vz)))
    return math.hypot(py - ay - vy * t, pz - az - vz * t)


def hen_face_color(at):
    """Grey head, darker crown, pale throat; a white eye-ring and a thin white line running back
    from it, painted flush on the head (no raised blade)."""
    def col(co, n):
        d = co - at
        c = nh.lerp(HEN_GREY, HEN_CROWN, nh.smoothstep(0.01, 0.04, d.z))
        c = nh.lerp(c, HEN_BELLY, 0.8 * nh.smoothstep(-0.02, -0.035, d.z) * nh.smoothstep(-0.07, -0.05, d.z)
                    * nh.smoothstep(0.005, -0.03, d.y))
        if abs(co.x) < 0.02:
            return c
        ring = math.hypot(d.y - HEN_EYE[0], d.z - HEN_EYE[1])
        line = min(_seg_dist(d.y, d.z, HEN_STRIPE[0], HEN_STRIPE[1]), _seg_dist(d.y, d.z, HEN_STRIPE[1], HEN_STRIPE[2]))
        taper = 0.0034 - 0.0016 * nh.smoothstep(0.0, 0.05, d.y)
        w = max(1.0 - nh.smoothstep(0.009, 0.0125, ring), 1.0 - nh.smoothstep(taper, taper + 0.0015, line))
        return nh.lerp(c, WHITE, w)
    return col


def hen_bill(at):
    """A small, flat duck bill: wide, shallow, its tip rounded with a pale nail; lofted from
    inside the face (tip first)."""
    st = []
    n = 8
    for i in range(n + 1):
        t = i / n
        c = at + Vector((0, -0.046 - 0.042 * t, -0.010 - 0.012 * t))
        hw = 0.015 - 0.004 * t
        up = 0.012 - 0.007 * t
        dn = 0.008 - 0.005 * t
        if i == n:
            hw, up, dn = hw * 0.6, up * 0.7, dn * 0.7
        st.append((tuple(c), hw, up, dn))
    st.append((tuple(at + Vector((0, -0.091, -0.0225))), 0.0, 0.0, 0.0))

    def col(co, n_):
        t = (at.y - 0.046 - co.y) / 0.042
        return nh.lerp(HEN_BILL, HEN_NAIL, nh.smoothstep(0.88, 0.96, t))
    return qk.loft(list(reversed(st)), sides=16, sub=2, ridge=0.1, keel=0.0, square=0.35), col


def build_hen_head(mb, neck=None, neck_col=None):
    """The duck's head at HEAD: one lofted shell (fused with the neck when given), a flush white
    eye-ring and eye-stripe, a flat grey bill with a pale nail."""
    parts = nh.MeshBuilder()
    parts.add(hen_head_loft(HEAD), hen_face_color(HEAD))
    if neck is not None:
        parts.add(nh.tube(neck[0], neck[1], sides=16), neck_col)
    face = hen_face_color(HEAD)

    def col(co, n):
        if neck is not None and co.z < HEAD.z - 0.04 and co.y > HEAD.y - 0.01:
            return nh.lerp(neck_col(co, n), face(co, n), nh.smoothstep(HEAD.z - 0.09, HEAD.z - 0.04, co.z))
        return face(co, n)
    mb.add(parts.fuse(voxel=0.003, smooth=3, smooth_factor=0.5, max_tris=3500), col)
    ref = hen_head_loft(HEAD)
    qk.fix_eyes(mb, ref, (0.2, HEAD.y + HEN_EYE[0], HEAD.z + HEN_EYE[1]), 0.0075, HEN_GREY, EYE, ring=WHITE,
                ring_r=1.3)
    ref.free()
    bm, bcol = hen_bill(HEAD)
    mb.add(bm, bcol)


def make_sail(side):
    """Fan-shaped upright feather: straight leading edge, curved notched outer edge, dark trailing rim.
    Outline is (y_back, height) in the feather's own plane."""
    fan = [(0.0, 0.0), (0.055, 0.145), (0.075, 0.158), (0.1, 0.155), (0.12, 0.138),
           (0.116, 0.122), (0.128, 0.108), (0.126, 0.08), (0.1, 0.035), (0.045, 0.0)]
    # the same outline shifted back and slightly thinner: only its trailing edge shows past the fan
    rim = [(y + 0.009, h) for y, h in fan]
    shells = []
    for outline, col, thick in ((fan, ORANGE, 0.012), (rim, OLIVE_DARK, 0.008)):
        pts = [(h * 1.02, y * 1.5, 0.0) for y, h in outline]  # height along X for now
        bm = nh.flat_panel(pts, thick)
        nh.transform(bm, Matrix.Rotation(-math.pi / 2, 4, "Y"))  # X (height) -> Z
        nh.transform(bm, Matrix.Rotation(side * 0.22, 4, "Y"))   # lean outward
        nh.transform(bm, Matrix.Translation((side * 0.03, 0.0, 0.112)))
        shells.append((bm, col))
    return shells


def build():
    mb = nh.MeshBuilder()

    # Long, low body; the stern sweeps up into the raised tail
    body = nh.uv_ellipsoid(BODY_C, BODY_R, segments=40, rings=26, deform=body_deform)
    for v in body.verts:
        if v.co.y > 0.1:
            v.co.z += (v.co.y - 0.1) ** 2 * 2.2
    mb.add(body, hen_body_color if FEMALE else body_color)

    # Raised, pointed tail
    mb.add(nh.tube([(0, 0.18, 0.09), (0, 0.24, 0.12), (0, 0.29, 0.15)], [0.04, 0.025, 0.0], sides=8,
                   scale_xy=(1.0, 0.4)), OLIVE_DARK)

    # Slim folded wings on the back, dark olive with a blue speculum at the rear
    for sx in (-1, 1):
        def wing_col(co, n):
            return nh.lerp(OLIVE, BLUE, nh.smoothstep(0.12, 0.16, co.y) * nh.smoothstep(0.4, -0.1, n.z))
        mb.add(nh.ellipsoid((sx * 0.032, 0.08, 0.112), (0.032, 0.13, 0.02), subdivisions=3,
                            rotation=Matrix.Rotation(sx * 0.15, 3, "Y")), wing_col)

    if FEMALE:
        # the duck: no breast bars or sails; a grey-brown neck, the plain head
        neck = [(0, -0.12, 0.07), (0, -0.155, 0.115), (0, -0.172, 0.15), (0, -0.182, 0.18)]
        build_hen_head(mb, (neck, [0.065, 0.055, 0.05, 0.045]),
                       lambda co, n: nh.lerp(HEN_BROWN, HEN_GREY, nh.smoothstep(0.07, 0.13, co.z)))
        return mb.to_object("MandarinDuckFemale", roughness=0.55)

    # Two bold white bars edged in black on each side of the breast, hugging the body surface
    for sx in (-1, 1):
        for y0 in (-0.118, -0.092):
            for col, rad, out in ((BLACK, 0.017, -0.007), (WHITE, 0.0115, 0.002)):
                pts = []
                for k in range(7):
                    z = -0.002 + 0.115 * k / 6
                    p = surface_point(inside_body, Vector((0, y0, z)), (sx, 0, 0))
                    pts.append(p + Vector((sx * out, 0, 0)))
                radii = [rad * (0.5 if k in (0, 6) else 1.0) for k in range(7)]
                mb.add(nh.tube(pts, radii, sides=6, scale_xy=(0.35, 1.0)), col)

    # The orange sails
    for sx in (-1, 1):
        for bm, col in make_sail(sx):
            mb.add(bm, col, smooth=False)

    # Neck: maroon low, orange ruff high
    neck = [(0, -0.12, 0.07), (0, -0.155, 0.115), (0, -0.172, 0.15), (0, -0.182, 0.18)]
    mb.add(nh.tube(neck, [0.065, 0.055, 0.05, 0.047], sides=16, cap_start=False),
           lambda co, n: nh.lerp(MAROON, ORANGE, nh.smoothstep(0.11, 0.16, co.z)))

    # Head and the swept-back crest
    mb.add(nh.ellipsoid(HEAD, HEAD_R, subdivisions=3), head_color)
    crest = nh.ellipsoid((0, 0, 0), CREST_R, subdivisions=3, deform=lambda v: 1.0 - 0.3 * max(0.0, v.y))
    nh.transform(crest, Matrix.Rotation(CREST_TILT, 4, "X"))
    nh.transform(crest, Matrix.Translation(CREST_C))
    mb.add(crest, lambda co, n: nh.lerp(GREEN, COPPER, nh.smoothstep(0.0, 0.08, (co - HEAD).y)))

    # Shaggy tufts at the back of the crest
    for k in range(5):
        a = (k - 2) * 0.35
        base = CREST_C + Vector((math.sin(a) * 0.015, 0.05, -0.02 + 0.006 * abs(k - 2)))
        tip = base + Vector((math.sin(a) * 0.03, 0.05, -0.035))
        mb.add(nh.tube([base, (base + tip) / 2, tip], [0.012, 0.008, 0.0], sides=4), COPPER)

    # Broad white crescent: a separate shell laid on the head/crest surface, from above the eye
    # sweeping back and widening into the crest
    for sx in (-1, 1):
        path = [(-0.035, 0.024), (-0.012, 0.022), (0.015, 0.012), (0.045, -0.002), (0.075, -0.018), (0.1, -0.032)]
        widths = [0.009, 0.02, 0.027, 0.03, 0.025, 0.0]
        pts = []
        for dy, dz in path:
            origin = HEAD + Vector((0, dy * 0.6, dz * 0.5))
            p = surface_point(inside_head, origin, (sx, 0, 0.15))
            pts.append(p + Vector((sx * 0.001, 0, 0)))
        mb.add(nh.tube(pts, widths, sides=6, scale_xy=(0.3, 1.0)), WHITE)

    # Orange "whisker" ruff: streaks fanning back and down from the cheeks onto the neck
    for sx in (-1, 1):
        for k in range(12):
            t = k / 11
            origin = HEAD + Vector((0, -0.02 + 0.045 * t, -0.008 - 0.022 * t))
            base = surface_point(inside_head, origin, (sx, 0, -0.25))
            tip = base + Vector((sx * 0.014, 0.022 + 0.01 * t, -0.032 - 0.01 * t))
            mb.add(nh.tube([base, (base * 0.4 + tip * 0.6), tip], [0.009, 0.007, 0.0], sides=4),
                   lambda co, n: nh.lerp(ORANGE, ORANGE_PALE, nh.smoothstep(HEAD.z - 0.03, HEAD.z - 0.07, co.z) * 0.6))

    # Eyes, just in front of / below the start of the white band
    for sx in (-1, 1):
        p = surface_point(inside_head, HEAD + Vector((0, -0.02, 0.004)), (sx, -0.25, 0))
        mb.add(nh.ellipsoid(p, (0.009, 0.009, 0.009), subdivisions=1), EYE)

    # Red bill with a pale nail at the tip
    bill = [HEAD + Vector((0, -0.045, -0.006)), HEAD + Vector((0, -0.07, -0.013)), HEAD + Vector((0, -0.088, -0.02))]
    mb.add(nh.tube(bill, [0.019, 0.013, 0.008], sides=12, scale_xy=(1.0, 0.7)), BILL)
    mb.add(nh.ellipsoid(HEAD + Vector((0, -0.09, -0.02)), (0.008, 0.006, 0.005), subdivisions=1), NAIL)

    return mb.to_object("MandarinDuck", roughness=0.55)


SPECULUM = (0.05, 0.42, 0.40)
GREY_BROWN = (0.36, 0.32, 0.26)
UNDERWING = (0.66, 0.64, 0.60)
FEET = (0.95, 0.55, 0.20)


def flight_wing_color(t, c, top):
    """Spread wing: dark olive-brown above with greyer primaries, a blue-green speculum on the
    secondaries edged white along the trailing edge; pale grey-brown below."""
    if not top:
        return nh.lerp(UNDERWING, GREY_BROWN, nh.smoothstep(0.6, 0.9, t) * 0.6)
    col = nh.lerp(OLIVE, GREY_BROWN, nh.smoothstep(0.45, 0.6, t))
    secondaries = (1 - nh.smoothstep(0.38, 0.46, t)) * nh.smoothstep(0.08, 0.14, t)
    col = nh.lerp(col, SPECULUM, secondaries * nh.smoothstep(0.5, 0.62, c))
    return nh.lerp(col, WHITE, secondaries * nh.smoothstep(0.78, 0.86, c))


def build_head(mb):
    """Head, crest, white crescent, whisker ruff, eyes and bill, as in build() (at HEAD)."""
    mb.add(nh.ellipsoid(HEAD, HEAD_R, subdivisions=3), head_color)
    crest = nh.ellipsoid((0, 0, 0), CREST_R, subdivisions=3, deform=lambda v: 1.0 - 0.3 * max(0.0, v.y))
    nh.transform(crest, Matrix.Rotation(CREST_TILT, 4, "X"))
    nh.transform(crest, Matrix.Translation(CREST_C))
    mb.add(crest, lambda co, n: nh.lerp(GREEN, COPPER, nh.smoothstep(0.0, 0.08, (co - HEAD).y)))
    for k in range(5):
        a = (k - 2) * 0.35
        base = CREST_C + Vector((math.sin(a) * 0.015, 0.05, -0.02 + 0.006 * abs(k - 2)))
        tip = base + Vector((math.sin(a) * 0.03, 0.05, -0.035))
        mb.add(nh.tube([base, (base + tip) / 2, tip], [0.012, 0.008, 0.0], sides=4), COPPER)
    for sx in (-1, 1):
        path = [(-0.035, 0.024), (-0.012, 0.022), (0.015, 0.012), (0.045, -0.002), (0.075, -0.018), (0.1, -0.032)]
        widths = [0.009, 0.02, 0.027, 0.03, 0.025, 0.0]
        pts = []
        for dy, dz in path:
            p = surface_point(inside_head, HEAD + Vector((0, dy * 0.6, dz * 0.5)), (sx, 0, 0.15))
            pts.append(p + Vector((sx * 0.001, 0, 0)))
        mb.add(nh.tube(pts, widths, sides=6, scale_xy=(0.3, 1.0)), WHITE)
    for sx in (-1, 1):
        for k in range(12):
            t = k / 11
            base = surface_point(inside_head, HEAD + Vector((0, -0.02 + 0.045 * t, -0.008 - 0.022 * t)), (sx, 0, -0.25))
            tip = base + Vector((sx * 0.014, 0.022 + 0.01 * t, -0.032 - 0.01 * t))
            mb.add(nh.tube([base, (base * 0.4 + tip * 0.6), tip], [0.009, 0.007, 0.0], sides=4),
                   lambda co, n: nh.lerp(ORANGE, ORANGE_PALE, nh.smoothstep(HEAD.z - 0.03, HEAD.z - 0.07, co.z) * 0.6))
    for sx in (-1, 1):
        p = surface_point(inside_head, HEAD + Vector((0, -0.02, 0.004)), (sx, -0.25, 0))
        mb.add(nh.ellipsoid(p, (0.009, 0.009, 0.009), subdivisions=1), EYE)
    bill = [HEAD + Vector((0, -0.045, -0.006)), HEAD + Vector((0, -0.07, -0.013)), HEAD + Vector((0, -0.088, -0.02))]
    mb.add(nh.tube(bill, [0.019, 0.013, 0.008], sides=12, scale_xy=(1.0, 0.7)), BILL)
    mb.add(nh.ellipsoid(HEAD + Vector((0, -0.09, -0.02)), (0.008, 0.006, 0.005), subdivisions=1), NAIL)


def build_flight():
    mb = nh.MeshBuilder()

    # The body, its stern only a little raised in flight
    body = nh.uv_ellipsoid(BODY_C, BODY_R, segments=40, rings=26, deform=body_deform)
    for v in body.verts:
        if v.co.y > 0.1:
            v.co.z += (v.co.y - 0.1) ** 2 * 0.8
    mb.add(body, hen_body_color if FEMALE else body_color)
    mb.add(nh.tube([(0, 0.2, 0.05), (0, 0.27, 0.06), (0, 0.33, 0.065)], [0.035, 0.022, 0.0], sides=8,
                   scale_xy=(1.0, 0.4)), OLIVE_DARK)

    # The white breast bars and the sails, as on the swimming bird (not on the duck)
    for sx in (-1, 1) if not FEMALE else ():
        for y0 in (-0.118, -0.092):
            for col, rad, out in ((BLACK, 0.017, -0.007), (WHITE, 0.0115, 0.002)):
                pts = [surface_point(inside_body, Vector((0, y0, -0.002 + 0.092 * k / 6)), (sx, 0, 0)) + Vector((sx * out, 0, 0))
                       for k in range(7)]
                mb.add(nh.tube(pts, [rad * (0.5 if k in (0, 6) else 1.0) for k in range(7)], sides=6, scale_xy=(0.35, 1.0)), col)

    # The sails laid down flat against the back
    for sx in (-1, 1) if not FEMALE else ():
        for bm, col in make_sail(sx):
            nh.transform(bm, Matrix.Translation((0, 0, 0.085)) @ Matrix.Scale(0.3, 4, (0, 0, 1)) @ Matrix.Translation((0, 0, -0.085)))
            mb.add(bm, col, smooth=False)

    # Neck stretched forward, the head level in front of it
    shift = Vector((0, -0.12, -0.095))
    neck = [(0, -0.17, 0.045), (0, -0.23, 0.055), (0, -0.29, 0.065), (0, -0.315, 0.068)]
    mb.add(nh.tube(neck, [0.05, 0.043, 0.039, 0.038], sides=12, cap_start=False),
           lambda co, n: nh.lerp(HEN_BROWN, HEN_GREY, nh.smoothstep(-0.2, -0.27, co.y)) if FEMALE else
           nh.lerp(MAROON, ORANGE, nh.smoothstep(-0.2, -0.27, co.y)))
    head = nh.MeshBuilder()
    (build_hen_head if FEMALE else build_head)(head)
    nh.transform(head.bm, Matrix.Translation(shift))
    mb.add(head.bm)

    # Orange feet tucked under the tail
    for sx in (-1, 1):
        mb.add(nh.tube([(sx * 0.025, 0.15, -0.025), (sx * 0.03, 0.22, -0.02), (sx * 0.034, 0.27, -0.015)],
                       [0.014, 0.016, 0.0], sides=5, scale_xy=(1.0, 0.4)), FEET)

    # Fast, pointed wings spread from the shoulders, ~0.85 across
    for side in (1, -1):
        mb.add(*nh_flight.make_wing(side, 0.43, flight_wing_color, root_x=0.05, y0=0.0, z0=0.075,
                                    leading=((0.0, -0.08), (0.4, -0.09), (0.8, -0.02), (1.0, 0.1)),
                                    chord=((0.0, 0.17), (0.4, 0.15), (0.8, 0.09), (1.0, 0.015)),
                                    dihedral=((0.0, 0.0), (0.45, 0.02), (1.0, 0.0)),
                                    thickness=((0.0, 0.04), (0.45, 0.02), (1.0, 0.004))))

    # pivot at the body centre
    nh.transform(mb.bm, Matrix.Translation(-BODY_C))
    return mb.to_object(NAME + "Flight", roughness=0.55)


NAME = "MandarinDuckFemale" if FEMALE else "MandarinDuck"

if __name__ == "__main__":
    if "--flight" in sys.argv:
        nh.run(build_flight, NAME + "Flight", views=((35, 25), (20, 70), (180, -35)))
    else:
        nh.run(build, NAME, ground=(0.22, 0.42, 0.50), views=((40, 25), (-90, 5), (25, 65)))
