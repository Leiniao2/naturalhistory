"""
Procedural Obdurodon dicksoni (early-middle Miocene, Riversleigh Ringtail Site,
Queensland): the giant toothed platypus, about 60 cm long with a 13 cm skull.

Body plan of the living platypus (dossier: tools/dossiers/animals/obdurodon_dicksoni.md):
one smooth, low, flattened body with no visible neck, widest at mid-trunk, the belly
almost on the ground; a broad, flat, fur-covered paddle tail about 0.3 of the length;
short limbs held out sideways (humerus and femur horizontal) ending in webbed feet,
the front webs fanning out past the claws, the hind feet turned back and out.
Obdurodon's own look: a bigger, flatter skull and a broad spoon-shaped bill that
flares toward the tip (wider at the tip than at the base), with the fleshy bill
shield collar round its base, nostrils near the tip, and small eyes high on the
sides of the head in a groove. Sleek dark-brown fur, paler tan-silver underneath
(inferred from the living platypus). Faces -Y, pivot on the ground, length ~1.

Usage:
  blender --background --python tools/blender/obdurodon_dicksoni.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ObdurodonDicksoni.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_cre_core as cc  # noqa: E402
from mathutils import Vector, Matrix  # noqa: E402

BACK = (0.23, 0.14, 0.07)       # warm dark-brown back
FLANK = (0.36, 0.23, 0.11)      # golden-brown flanks
BELLY = (0.64, 0.52, 0.36)      # cream-tan underside
THROAT = (0.76, 0.66, 0.50)     # pale cream throat and chest
TAIL = (0.22, 0.14, 0.07)
BILL = (0.21, 0.20, 0.20)       # grey-black, leathery
BILL_UNDER = (0.40, 0.35, 0.33)
FOOT = (0.18, 0.15, 0.14)
CLAW = (0.30, 0.26, 0.20)
DARK = (0.03, 0.03, 0.03)

# (y, z, half width, half height) along the midline: head -> trunk -> tail
ROWS = [
    (-0.372, 0.093, 0.0, 0.0),
    (-0.366, 0.093, 0.050, 0.030),
    (-0.352, 0.094, 0.068, 0.040),
    (-0.325, 0.095, 0.078, 0.047),
    (-0.290, 0.094, 0.086, 0.055),
    (-0.255, 0.090, 0.094, 0.064),
    (-0.195, 0.091, 0.118, 0.080),
    (-0.100, 0.094, 0.134, 0.092),
    (0.000, 0.095, 0.138, 0.094),
    (0.090, 0.088, 0.128, 0.084),
    (0.160, 0.070, 0.106, 0.062),
    (0.210, 0.056, 0.094, 0.044),
    (0.280, 0.047, 0.100, 0.034),
    (0.360, 0.041, 0.098, 0.026),
    (0.430, 0.037, 0.088, 0.019),
    (0.470, 0.035, 0.068, 0.015),
    (0.490, 0.034, 0.038, 0.011),
    (0.497, 0.034, 0.0, 0.0),
]

FRONT_LIMB = [(0.08, -0.17, 0.060), (0.150, -0.180, 0.046), (0.172, -0.200, 0.016)]
HIND_LIMB = [(0.08, 0.110, 0.056), (0.148, 0.135, 0.042), (0.165, 0.160, 0.014)]


def paint(co, n):
    c = cc.countershade(n, BELLY, FLANK, BACK, lo=-0.7, mid=-0.2, hi=0.6)
    if co.y > 0.20:  # tail: darker, coarser fur
        c = nh.lerp(c, TAIL, nh.smoothstep(0.20, 0.30, co.y) * nh.smoothstep(-0.4, 0.3, n.z))
    # the groove that holds the eye and ear: a dark streak on the side of the head
    if -0.35 < co.y < -0.26 and abs(co.x) > 0.045 and 0.092 < co.z < 0.132:
        g = 1.0 - abs(co.z - (EYE[1] + 0.06 * (co.y - EYE[0]))) / 0.010
        c = nh.lerp(c, DARK, 0.7 * max(0.0, g))
    # pale cream throat and chest under the head
    if n.z < 0.2 and co.y < -0.15:
        c = nh.lerp(c, THROAT, 0.85 * nh.smoothstep(0.2, -0.3, n.z) * nh.smoothstep(-0.12, -0.22, co.y))
    return cc.mottle(c, co, 0.10, 18.0)


def body_parts():
    parts = [cc.axis(ROWS, sides=28, power=2.0, steps=4)]
    for sx in (1, -1):
        parts.append(cc.limb([(sx * x, y, z) for x, y, z in FRONT_LIMB], [0.032, 0.022, 0.015], sides=12))
        parts.append(cc.limb([(sx * x, y, z) for x, y, z in HIND_LIMB], [0.034, 0.023, 0.015], sides=12))
    return parts


def bill():
    """Broad flat spoon bill flaring toward the tip. Face rework (photos: iNat head close-ups,
    AM restoration): the bill shield is a thin soft flange that stands up and out round the bill
    base (eye right behind it), not a fat knob; the upper bill is a flat plate, level with the
    forehead line and turned down a little at the tip; a narrower lower bill sits under it so
    the overhanging upper margin gives the mouth line from the side."""
    secs = [
        ((0, -0.340, 0.095), 0.060, 0.022),   # inside the face
        ((0, -0.352, 0.0945), 0.075, 0.025),  # shield fold: a rim a little wider than the face front
        ((0, -0.359, 0.094), 0.072, 0.021),
        ((0, -0.366, 0.093), 0.062, 0.0170),  # fold back down onto the bill
        ((0, -0.376, 0.092), 0.057, 0.0155),
        ((0, -0.400, 0.090), 0.054, 0.0140),  # narrowest (Obdurodon rostrum waist)
        ((0, -0.430, 0.087), 0.062, 0.0130),
        ((0, -0.462, 0.083), 0.072, 0.0120),
        ((0, -0.488, 0.079), 0.075, 0.0108),
        ((0, -0.504, 0.076), 0.066, 0.0095),
        ((0, -0.514, 0.0745), 0.042, 0.0078),
        ((0, -0.5185, 0.074), 0.0, 0.0),
    ]
    # the shield is a round soft fold (ellipse sections, no superellipse corners that read as
    # ears from the front); the bill plate behind it keeps its squarer spoon section
    shield = cc.loft(cc.densify(secs[:5], 3), sides=32, power=2.0)
    up = cc.loft(cc.densify(secs[3:], 3), sides=32, power=2.3)
    lower = [
        ((0, -0.358, 0.0800), 0.052, 0.0090),
        ((0, -0.392, 0.0760), 0.047, 0.0066),
        ((0, -0.430, 0.0730), 0.053, 0.0060),
        ((0, -0.468, 0.0695), 0.060, 0.0056),
        ((0, -0.492, 0.0670), 0.052, 0.0052),
        ((0, -0.504, 0.0665), 0.0, 0.0),
    ]
    lo = cc.loft(cc.densify(lower, 3), sides=24, power=2.2)

    def color(co, n):
        c = nh.lerp(BILL_UNDER, BILL, nh.smoothstep(-0.5, 0.3, n.z))
        return cc.mottle(c, co, 0.12, 30.0)

    def color_lo(co, n):
        return cc.mottle(nh.lerp(BILL_UNDER, BILL, 0.35), co, 0.10, 30.0)
    return (shield, color), (up, color), (lo, color_lo)


EYE = (-0.330, 0.104)
EYE_X = 0.071  # (y, z) of the eye: just behind the shield, level with its upper half


def head_disp(base):
    """Fur fuzz plus the eye-and-ear groove: a shallow furrow along the side of the head from
    the shield past the eye toward the ear opening."""
    ey, ez = EYE

    def fn(co, n):
        d = base(co, n)
        if -0.352 < co.y < -0.27 and abs(co.x) > 0.03 and abs(n.x) > 0.4:
            zg = ez + 0.06 * (co.y - ey)
            w = max(0.0, 1.0 - ((co.z - zg) / 0.0065) ** 2)
            along = nh.smoothstep(-0.352, -0.342, co.y) * nh.smoothstep(-0.27, -0.30, co.y)
            d -= 0.0032 * w * along
        return d
    return fn


def eyes(mb):
    """Small sunk almond eyes in the groove: a dark rim round a dark-brown globe (r ~0.6% L)."""
    ey, ez = EYE
    r = 0.0058
    for sx in (1, -1):
        c = Vector((sx * EYE_X, ey, ez))
        mb.add(nh.ellipsoid(c + Vector((-sx * 0.001, 0, 0)), (r * 0.85, r * 1.35, r * 0.95), subdivisions=2), DARK)
        mb.add(nh.ellipsoid(c + Vector((sx * 0.0012, 0, 0)), (r * 0.7, r * 1.0, r * 0.7), subdivisions=2), (0.22, 0.13, 0.06))
        mb.add(nh.ellipsoid(c + Vector((sx * 0.0040, -0.0008, 0)), (r * 0.22, r * 0.4, r * 0.45), subdivisions=1), (0.01, 0.01, 0.01))


def web_foot(at, heading, reach, spread, back=0.02, thick=0.005, scallop=0.10):
    """Rounded webbed foot: a flattened fan, reach in the heading direction over +-spread (rad)."""
    bm = nh.uv_ellipsoid((0, 0, 0), (1, 1, 1), segments=32, rings=8)
    for v in bm.verts:
        x, y, z = v.co
        r = math.hypot(x, y)
        phi = math.atan2(x, -y)  # 0 = forward (-Y)
        if abs(phi) < spread:
            u = phi / spread
            R = reach * (1.0 - 0.25 * u * u) * (1.0 + scallop * math.cos(u * 2.0 * math.pi * 2.0))
        else:
            k = min(1.0, (abs(phi) - spread) / 0.6)
            R = nh.lerp((reach * 0.75, 0, 0), (back, 0, 0), k)[0]
        v.co = Vector((x / max(r, 1e-6) * r * R, y / max(r, 1e-6) * r * R, z * thick)) if r > 1e-6 else Vector((0, 0, z * thick))
    nh.transform(bm, Matrix.Rotation(heading, 4, "Z"))
    nh.transform(bm, Matrix.Translation(Vector(at)))
    return bm


def digits(mb, at, heading, length, spread, claw, n=5):
    at = Vector(at)
    for i in range(n):
        a = heading + spread * (2 * i / (n - 1) - 1)
        d = Matrix.Rotation(a, 3, "Z") @ Vector((0, -1, 0))
        p1 = at + d * length * 0.55 + Vector((0, 0, 0.002))
        p2 = at + d * length
        mb.add(nh.tube([at + Vector((0, 0, 0.004)), p1, p2], [0.008, 0.006, 0.0045], sides=6), FOOT)
        mb.add(cc.curved_cone(p2, p2 + d * claw * 0.6, p2 + d * claw + Vector((0, 0, -0.004)), 0.004, sides=6), CLAW)


def build():
    body = cc.fuse(body_parts(), voxel=0.005, smooth=6, max_tris=8000, disp=head_disp(cc.fuzz_disp(0.0012, 70.0)))
    mb = nh.MeshBuilder()
    mb.add(body, paint)
    for part in bill():
        mb.add(*part)
    for sx in (1, -1):
        mb.add(nh.ellipsoid((sx * 0.0078, -0.487, 0.0895), (0.0032, 0.0045, 0.0018), subdivisions=1), DARK)  # nostril
        # front foot: broad fan, web reaching past the claws, turned a little outward
        fa = FRONT_LIMB[-1]
        fh = -sx * 0.35
        fpos = (sx * fa[0], fa[1] - 0.005, 0.006)
        mb.add(web_foot(fpos, fh, 0.068, 1.0, back=0.02), FOOT)
        digits(mb, fpos, fh, 0.052, 0.75, 0.020)
        # hind foot: narrower web, claws free, turned back and out
        ha = HIND_LIMB[-1]
        hh = -sx * 1.9
        hpos = (sx * ha[0], ha[1], 0.006)
        mb.add(web_foot(hpos, hh, 0.050, 0.85, back=0.018, scallop=0.14), FOOT)
        digits(mb, hpos, hh, 0.046, 0.6, 0.016)
    eyes(mb)
    obj = mb.to_object("ObdurodonDicksoni", roughness=0.6)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, "ObdurodonDicksoni", ground=(0.25, 0.38, 0.22), views=((35, 35), (-90, 10), (180, 60)))
