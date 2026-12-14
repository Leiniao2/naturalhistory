"""
Procedural Mesopithecus pentelicus (Late Miocene of Europe and western Asia, ~8-5 Ma)
for map colonies: an early colobine monkey, a langur-like relative of today's
leaf monkeys (dossier: tools/dossiers/animals/mesopithecus_pentelicus.md).

A slender, semi-terrestrial monkey (males ~13 kg, head-body ~45-50 cm) caught
mid-stride on all fours, built from its own primate parts (no shared quadruped
builder fitted: their heads are dog-like and their eyes look sideways):
  * an egg-section trunk, deep at the chest, slim at the waist, hips a little
    higher than the shoulders (Stromer 1910 / Gaudry 1862 skeletal reconstruction);
  * long, slim arms and legs of nearly equal length, elbows pointing back and knees
    forward; digitigrade hands (palm lifted, weight on the fingers) and long feet with
    the heel raised, as in langurs and macaques walking on the ground;
  * a round cranium over a short, flat colobine face with forward-facing eyes under
    a brow ridge, small ears half in the fur, a pale cheek fringe;
  * a long tail (~1.2 x head-body) arched up from the rump and then hanging back.
Coat colour is unknown: grey-brown, darker on the back, pale below, with dark bare
face and dark hands and feet, after langurs (inferred).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/mesopithecus_pentelicus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/MesopithecusPentelicus.fbx
"""

import math
import sys
from pathlib import Path

import bmesh
from mathutils import Vector, noise
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402

NAME = "MesopithecusPentelicus"

COAT = (0.47, 0.44, 0.39)       # grey-brown (inferred, after Semnopithecus)
BACK = (0.34, 0.32, 0.29)
PALE = (0.80, 0.77, 0.70)       # belly, inner limbs, cheek fringe
FACE = (0.13, 0.12, 0.12)       # bare dark face skin
HAND = (0.23, 0.21, 0.20)       # dark hands and feet
TAIL_TIP = (0.40, 0.37, 0.33)
NAIL = (0.10, 0.09, 0.09)

# key points (model units ~ metres for a 50 cm head-body animal)
SHOULDER_Y, HIP_Y = -0.13, 0.14
HEAD_C = Vector((0, -0.245, 0.375))   # cranium centre
FACE_Y = -0.288                       # the flat face plane


def egg_trunk():
    """Trunk as rings of an egg-shaped section: (y, axis z, half-width, half-depth above, below)."""
    rows = [
        (-0.205, 0.322, 0.032, 0.032, 0.032),
        (-0.185, 0.318, 0.056, 0.056, 0.068),
        (-0.150, 0.315, 0.068, 0.064, 0.088),   # chest, deepest below
        (-0.100, 0.316, 0.069, 0.062, 0.090),
        (-0.040, 0.322, 0.061, 0.056, 0.074),
        (0.020, 0.330, 0.056, 0.053, 0.064),    # waist
        (0.080, 0.338, 0.059, 0.055, 0.062),
        (0.135, 0.342, 0.065, 0.057, 0.063),    # hips
        (0.180, 0.340, 0.058, 0.050, 0.057),
        (0.210, 0.334, 0.037, 0.035, 0.037),
        (0.222, 0.330, 0.012, 0.012, 0.012),
    ]
    bm = bmesh.new()
    sides = 24
    rings = []
    for y, z, w, up, dn in rows:
        ring = []
        for k in range(sides):
            a = k / sides * math.tau
            s, c = math.sin(a), math.cos(a)
            h = up if s > 0 else dn
            # egg: a little fuller on the flanks below the midline
            wx = w * (1.0 + 0.06 * max(0.0, -s) * (1 - abs(s)))
            ring.append(bm.verts.new((c * wx, y, z + s * h)))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            bm.faces.new([a[k], a[j], b[j], b[k]])
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def hand(b, wrist, fwd, digits, length, r, nails):
    """A flat hand or foot: a palm and four digits fanned a little, tips flat on the ground."""
    fwd = Vector(fwd).normalized()
    side = Vector((1, 0, 0))
    base = wrist + fwd * length * 0.35
    b.add(nh.tube([tuple(wrist), tuple(base)], [r, r * 0.95], sides=10, scale_xy=(1.25, 0.8)), HAND)
    for i in range(digits):
        off = (i - (digits - 1) / 2) * r * 0.55
        spread = (i - (digits - 1) / 2) * 0.08
        d = (fwd + side * spread).normalized()
        k0 = base + side * off
        k1 = k0 + d * length * 0.65
        k1.z = max(k1.z, r * 0.3)
        b.add(nh.tube([tuple(k0), tuple(k1)], [r * 0.34, r * 0.27], sides=6), HAND)
        nails.append((k1, d))


def leg_front(b, x, stride, nails):
    sh = Vector((x * 0.92, SHOULDER_Y, 0.330))
    elbow = Vector((x * 1.08, SHOULDER_Y + 0.035 + stride * 0.2, 0.195))
    wrist = Vector((x, SHOULDER_Y - 0.02 + stride, 0.040))
    b.add(nh.ellipsoid(tuple(sh + Vector((0, 0.005, -0.015))), (0.030, 0.036, 0.046)), COAT)   # shoulder / deltoid
    b.add(nh.tube([tuple(sh), tuple(elbow)], [0.030, 0.022], sides=12), COAT)
    b.add(nh.ellipsoid(tuple(elbow + (wrist - elbow) * 0.28), (0.022, 0.023, 0.055)), COAT)     # forearm muscle
    b.add(nh.tube([tuple(elbow), tuple(wrist)], [0.021, 0.014], sides=12), COAT)
    # digitigrade hand: palm lifted, fingers flat forward
    knuckle = Vector((x, wrist.y - 0.030, 0.010))
    b.add(nh.tube([tuple(wrist), tuple(knuckle)], [0.012, 0.012], sides=10, scale_xy=(1.3, 0.8)), HAND)
    hand(b, knuckle, (0, -1, -0.05), 4, 0.034, 0.011, nails)


def leg_hind(b, x, stride, nails):
    hip = Vector((x * 0.85, HIP_Y, 0.345))
    knee = Vector((x * 1.12, HIP_Y - 0.075 + stride * 0.3, 0.200))
    heel = Vector((x, HIP_Y + 0.040 + stride, 0.052))
    b.add(nh.ellipsoid(tuple(hip + Vector((0, 0.01, -0.02))), (0.038, 0.048, 0.055)), COAT)     # haunch
    b.add(nh.ellipsoid(tuple(hip + (knee - hip) * 0.45), (0.035, 0.038, 0.078)), COAT)          # thigh
    b.add(nh.tube([tuple(hip), tuple(knee)], [0.034, 0.022], sides=12), COAT)
    b.add(nh.ellipsoid(tuple(knee + (heel - knee) * 0.3 + Vector((0, 0.006, 0))), (0.020, 0.023, 0.055)), COAT)  # calf
    b.add(nh.tube([tuple(knee), tuple(heel)], [0.021, 0.013], sides=12), COAT)
    # long foot, heel raised: sole slopes down to the ball, toes flat
    ball = Vector((x, heel.y - 0.075, 0.010))
    b.add(nh.tube([tuple(heel), tuple(ball)], [0.014, 0.012], sides=10, scale_xy=(1.2, 0.85)), HAND)
    hand(b, ball, (0, -1, -0.05), 4, 0.040, 0.0115, nails)
    # opposable big toe, along the inside of the foot
    t0 = heel + (ball - heel) * 0.65 + Vector((-math.copysign(0.010, x), 0, 0))
    t1 = t0 + Vector((-math.copysign(0.012, x), -0.026, -0.004))
    t1.z = max(t1.z, 0.004)
    b.add(nh.tube([tuple(t0), tuple(t1)], [0.006, 0.005], sides=6), HAND)


def head(b):
    c = HEAD_C
    b.add(nh.tube([(0, -0.170, 0.330), (0, -0.200, 0.348), (0, -0.228, 0.362)], [0.040, 0.037, 0.036], sides=14,
                  scale_xy=(1.0, 0.95)), COAT)                                                        # short neck
    b.add(nh.ellipsoid(tuple(c), (0.046, 0.050, 0.047), subdivisions=4), COAT)                       # round cranium
    b.add(nh.ellipsoid((0, -0.268, 0.352), (0.040, 0.030, 0.034), subdivisions=3), COAT)             # cheeks / jaws
    b.add(nh.ellipsoid((0, -0.290, 0.350), (0.024, 0.018, 0.022), subdivisions=3), FACE)             # short muzzle
    b.add(nh.ellipsoid((0, -0.305, 0.352), (0.014, 0.010, 0.012), subdivisions=2), FACE)             # nose / lips
    b.add(nh.ellipsoid((0, -0.290, 0.332), (0.018, 0.016, 0.011), subdivisions=2), FACE)             # chin
    b.add(nh.tube([(-0.030, -0.280, 0.384), (0, -0.292, 0.387), (0.030, -0.280, 0.384)], [0.0075, 0.0085, 0.0075],
                  sides=8), FACE)                                                                     # brow ridge
    b.add(nh.ellipsoid((0, -0.283, 0.371), (0.031, 0.010, 0.014), subdivisions=3), FACE)             # eye area
    for sx in (-1, 1):
        b.add(nh.ellipsoid((sx * 0.040, -0.268, 0.352), (0.016, 0.020, 0.026), subdivisions=2), PALE)   # cheek fringe
        b.add(nh.ellipsoid((sx * 0.049, -0.236, 0.381), (0.0065, 0.012, 0.015), subdivisions=2), FACE)  # small ears


def tail(b):
    pts = [(0, 0.200, 0.345), (0, 0.240, 0.375), (0, 0.290, 0.402), (0, 0.350, 0.410), (0, 0.410, 0.392),
           (0, 0.465, 0.350), (0, 0.510, 0.290), (0, 0.545, 0.225), (0, 0.575, 0.160), (0, 0.600, 0.100),
           (0, 0.620, 0.058)]
    n = len(pts) - 1
    radii = [0.019 - 0.008 * (i / n) for i in range(n + 1)]
    b.add(nh.tube(pts, radii, sides=12), COAT)
    b.add(nh.ellipsoid(pts[-1], (0.011,) * 3, subdivisions=2), COAT)


def paint(co, n):
    """Coat repaint: darker back, pale belly and inner limbs, dark face, hands and feet, a faint grizzle."""
    c = COAT
    c = nh.lerp(c, BACK, nh.smoothstep(0.3, 0.9, n.z) * 0.7)
    c = nh.lerp(c, PALE, nh.smoothstep(-0.1, -0.7, n.z) * 0.8 * nh.smoothstep(0.08, 0.2, co.z))
    # inner faces of the limbs
    if 0.06 < co.z < 0.30 and abs(co.x) < 0.07:
        c = nh.lerp(c, PALE, 0.35 * nh.smoothstep(0.1, 0.7, -co.x * n.x / max(abs(co.x), 1e-3)))
    # tail: darker toward the tip
    if co.y > 0.24:
        c = nh.lerp(c, TAIL_TIP, nh.smoothstep(0.30, 0.62, co.y) * 0.8)
    # dark hands and feet
    c = nh.lerp(c, HAND, 1.0 - nh.smoothstep(0.045, 0.085, co.z))
    # head: paler grey crown and a pale fringe framing a large dark bare face (brows to chin)
    d = Vector(co) - HEAD_C
    if co.y < -0.19 and d.length < 0.095 and co.z > 0.30:
        c = nh.lerp(c, PALE, 0.18 * nh.smoothstep(-0.19, -0.22, co.y))
        r = math.hypot(co.x * 0.95, (co.z - 0.364) * 0.9)
        fringe = nh.smoothstep(0.026, 0.036, r) * nh.smoothstep(-0.245, -0.27, co.y)
        c = nh.lerp(c, PALE, 0.45 * fringe)
        face = (1.0 - nh.smoothstep(0.031, 0.038, r)) * nh.smoothstep(-0.258, -0.272, co.y)
        c = nh.lerp(c, FACE, face)
    # ears: bare dark skin
    if abs(co.x) > 0.046 and -0.25 < co.y < -0.222 and co.z > 0.366:
        c = nh.lerp(c, FACE, 0.85)
    g = noise.noise(Vector(co) * 90.0)
    return nh.lerp(c, PALE if g > 0 else BACK, min(0.18, abs(g) * 0.25))


def build():
    b = nh.MeshBuilder()
    nails = []
    b.add(egg_trunk(), COAT)
    b.add(nh.ellipsoid((0, -0.155, 0.300), (0.058, 0.060, 0.070), subdivisions=3), COAT)   # chest / shoulder girdle
    b.add(nh.ellipsoid((0, 0.150, 0.338), (0.058, 0.060, 0.060), subdivisions=3), COAT)    # rump
    x = 0.046
    leg_front(b, -x, -0.040, nails)
    leg_front(b, x, 0.030, nails)
    leg_hind(b, -x, 0.035, nails)
    leg_hind(b, x, -0.040, nails)
    head(b)
    tail(b)
    fused = b.fuse(voxel=0.0032, smooth=8, smooth_factor=0.5, max_tris=8600)
    fused.normal_update()
    tree = BVHTree.FromBMesh(fused)
    mb = nh.MeshBuilder()
    mb.add(fused, paint)
    # forward-facing eyes set into the flat face under the brow
    for sx in (-1, 1):
        o = Vector((sx * 0.016, -0.25, 0.372))
        loc, nrm, _i, _d = tree.ray_cast(o, Vector((sx * 0.25, -1, 0.05)).normalized())
        if loc is None:
            loc, nrm, _i, _d = tree.find_nearest(o)
        nh.eye(mb, loc, nrm, 0.0072, FACE, iris=(0.36, 0.22, 0.08), forward=(0, -1, 0))
    for tip, d in nails:
        mb.add(nh.ellipsoid(tuple(tip + d * 0.002 + Vector((0, 0, 0.002))), (0.0035, 0.004, 0.0018), subdivisions=1),
               NAIL, alpha=nh.HORN_ALPHA)
    obj = mb.to_object(NAME)
    nh.ground_to_zero(obj)
    top = max(v.co.z for v in obj.data.vertices)
    print(f"{NAME}: belly ~0.227 (chest underside), height {top:.3f}, mapHip ~ {0.227 / top:.2f}")
    return obj


if __name__ == "__main__":
    nh.run(build, NAME, ground=(0.45, 0.42, 0.30), views=((35, 20), (-90, 5), (0, 10)))
