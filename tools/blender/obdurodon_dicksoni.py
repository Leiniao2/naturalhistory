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

BACK = (0.27, 0.17, 0.08)       # warm dark-brown back
FLANK = (0.42, 0.28, 0.13)      # golden-brown flanks
BELLY = (0.80, 0.70, 0.50)      # cream-tan underside
THROAT = (0.90, 0.84, 0.68)     # pale cream throat and chest
TAIL = (0.22, 0.14, 0.07)
BILL = (0.14, 0.14, 0.15)       # grey-black, leathery
BILL_UNDER = (0.36, 0.31, 0.30)
FOOT = (0.18, 0.15, 0.14)
CLAW = (0.30, 0.26, 0.20)
DARK = (0.03, 0.03, 0.03)

# (y, z, half width, half height) along the midline: head -> trunk -> tail
ROWS = [
    (-0.385, 0.083, 0.0, 0.0),
    (-0.372, 0.084, 0.040, 0.028),
    (-0.345, 0.088, 0.062, 0.040),
    (-0.305, 0.089, 0.078, 0.046),
    (-0.255, 0.088, 0.094, 0.060),
    (-0.195, 0.085, 0.118, 0.072),
    (-0.100, 0.082, 0.134, 0.080),
    (0.000, 0.080, 0.138, 0.080),
    (0.090, 0.076, 0.128, 0.072),
    (0.160, 0.064, 0.104, 0.056),
    (0.210, 0.052, 0.090, 0.036),
    (0.280, 0.045, 0.095, 0.026),
    (0.360, 0.040, 0.092, 0.019),
    (0.430, 0.036, 0.073, 0.014),
    (0.470, 0.034, 0.045, 0.011),
    (0.492, 0.033, 0.0, 0.0),
]

FRONT_LIMB = [(0.08, -0.17, 0.060), (0.150, -0.180, 0.046), (0.172, -0.200, 0.016)]
HIND_LIMB = [(0.08, 0.110, 0.056), (0.148, 0.135, 0.042), (0.165, 0.160, 0.014)]


def paint(co, n):
    c = cc.countershade(n, BELLY, FLANK, BACK, lo=-0.7, mid=-0.2, hi=0.6)
    if co.y > 0.20:  # tail: darker, coarser fur
        c = nh.lerp(c, TAIL, nh.smoothstep(0.20, 0.30, co.y) * nh.smoothstep(-0.4, 0.3, n.z))
    # the groove that holds the eye and ear: a dark streak on the side of the head
    if -0.35 < co.y < -0.26 and abs(co.x) > 0.035 and 0.090 < co.z < 0.130:
        g = 1.0 - abs(co.z - (0.111 - 0.08 * (co.y + 0.326))) / 0.011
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
    """Broad flat spoon bill flaring toward the tip, with the fleshy shield collar at its base."""
    secs = [
        ((0, -0.345, 0.090), 0.060, 0.036),  # shield: the bill skin folds back over the face
        ((0, -0.360, 0.088), 0.060, 0.030),
        ((0, -0.376, 0.085), 0.050, 0.022),
        ((0, -0.400, 0.083), 0.047, 0.018),
        ((0, -0.430, 0.080), 0.058, 0.015),
        ((0, -0.460, 0.077), 0.072, 0.013),
        ((0, -0.486, 0.074), 0.078, 0.011),
        ((0, -0.503, 0.072), 0.069, 0.0095),
        ((0, -0.513, 0.071), 0.044, 0.008),
        ((0, -0.518, 0.070), 0.0, 0.0),
    ]
    bm = cc.loft(cc.densify(secs, 3), sides=28, power=2.0)

    def color(co, n):
        c = nh.lerp(BILL_UNDER, BILL, nh.smoothstep(-0.5, 0.3, n.z))
        return cc.mottle(c, co, 0.12, 30.0)
    return bm, color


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
    body = cc.fuse(body_parts(), voxel=0.006, smooth=6, max_tris=5600, disp=cc.fuzz_disp(0.0012, 70.0))
    mb = nh.MeshBuilder()
    mb.add(body, paint)
    mb.add(*bill())
    for sx in (1, -1):
        mb.add(nh.ellipsoid((sx * 0.013, -0.478, 0.084), (0.004, 0.007, 0.0025), subdivisions=1), DARK)  # nostril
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
    cc.eye(mb, (0.056, -0.326, 0.112), 0.0085, iris=(0.20, 0.12, 0.06), ring=(0.10, 0.07, 0.05))
    obj = mb.to_object("ObdurodonDicksoni", roughness=0.6)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, "ObdurodonDicksoni", ground=(0.25, 0.38, 0.22), views=((35, 35), (-90, 10), (180, 60)))
