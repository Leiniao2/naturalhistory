"""
Procedural Orycteropus afer (aardvark) for map colonies.

Built in metres to the dossier (tools/dossiers/animals/orycteropus_afer.md):
head-body 1.2 m, shoulder 0.6 m, tail 0.55 m. A heavy, strongly arched body,
highest over the loins (~0.70 m) and sloping down to the shoulders; a short
thick neck; a long head held low, tapering into a tubular snout that ends in a
flat, pig-like nasal disc; small eyes with long lashes high on the head; tall
(0.2 m) tubular, pointed ears held upright and a little back; short stout
forelegs with four spade-like claws; long, powerful hind legs with five clawed
toes, the hind feet set down long (semi-plantigrade); a very thick-based,
muscular tail tapering to a point and carried low. Sparse coarse hair on
yellowish-grey, pinkish skin, the legs darker and hairier.

Self-contained (lofted trunk/head, tubes and ellipsoids fused into one
skin); eyes from nh_neo_quad.set_eye. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/orycteropus_afer.py -- [--render out.png]

Output: Assets/Resources/Models/Species/OrycteropusAfer.fbx
"""

import math
import sys
from pathlib import Path

import bmesh
from mathutils import Vector, noise

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_neo_quad as q  # noqa: E402  (set_eye, Surface only)

SKIN = (0.66, 0.58, 0.50)      # yellowish-grey, pinkish
BACK = (0.58, 0.50, 0.43)
BELLY = (0.74, 0.66, 0.58)
LEGS = (0.36, 0.28, 0.22)      # darker, hairier legs
NOSE = (0.62, 0.48, 0.45)      # bare pink-grey snout tip
EAR = (0.62, 0.52, 0.48)
CLAW = (0.80, 0.74, 0.62)

# Trunk stations (y, z top, z bottom, half width); snout tip at y ~ -0.78, rump at +0.47.
TRUNK = [
    (-0.48, 0.44, 0.30, 0.090),
    (-0.40, 0.51, 0.26, 0.140),
    (-0.30, 0.565, 0.23, 0.170),
    (-0.15, 0.625, 0.21, 0.195),
    (0.00, 0.70, 0.20, 0.21),
    (0.14, 0.75, 0.215, 0.21),
    (0.25, 0.75, 0.255, 0.20),
    (0.34, 0.70, 0.30, 0.185),
    (0.41, 0.605, 0.34, 0.150),
    (0.45, 0.525, 0.38, 0.100),
    (0.47, 0.46, 0.42, 0.050),
]

# Head along an axis from HEAD0 pointing forward and down by PITCH: (t m, u top, u bottom, half width)
HEAD0 = Vector((0, -0.44, 0.40))
PITCH = 34.0
HEAD = [
    (-0.03, 0.07, -0.07, 0.075),
    (0.02, 0.095, -0.10, 0.092),
    (0.08, 0.095, -0.098, 0.090),
    (0.13, 0.080, -0.085, 0.074),
    (0.19, 0.060, -0.066, 0.055),
    (0.25, 0.047, -0.052, 0.044),
    (0.31, 0.040, -0.043, 0.037),
    (0.35, 0.040, -0.040, 0.037),
    (0.38, 0.042, -0.040, 0.040),
    (0.395, 0.030, -0.030, 0.030),
]
EYE_T, EYE_U = 0.085, 0.055


def frame():
    p = math.radians(PITCH)
    F = Vector((0, -math.cos(p), -math.sin(p)))
    U = Vector((0, -math.sin(p), math.cos(p)))
    return F, U


def hp(t, w=0.0, u=0.0):
    F, U = frame()
    return HEAD0 + F * t + Vector((w, 0, 0)) + U * u


def loft(rows, sides, ring_fn):
    bm = bmesh.new()
    rings = [[bm.verts.new(ring_fn(r, k / sides * math.tau)) for k in range(sides)] for r in rows]
    for a, d in zip(rings, rings[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            bm.faces.new([a[k], a[j], d[j], d[k]])
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def trunk():
    def ring(row, a):
        y, zt, zb, hw = row
        zc, hh = (zt + zb) / 2, (zt - zb) / 2
        sa, ca = math.sin(a), math.cos(a)
        w = hw * (1.0 - 0.12 * max(0.0, sa) ** 2 + 0.04 * max(0.0, -sa))
        return Vector((ca * w, y, zc + sa * hh))
    return loft(TRUNK, 26, ring)


def head():
    F, U = frame()

    def ring(row, a):
        t, ut, ub, hw = row
        uc, hh = (ut + ub) / 2, (ut - ub) / 2
        sa, ca = math.sin(a), math.cos(a)
        w = hw * (1.0 - 0.08 * max(0.0, sa) ** 2)
        return HEAD0 + F * t + Vector((ca * w, 0, 0)) + U * (uc + sa * hh)
    return loft(HEAD, 24, ring)


def front_leg(b, claws, x, dy):
    top = Vector((x * 0.8, -0.27, 0.45))
    elbow = Vector((x * 1.02, -0.21 + dy * 0.3, 0.25))
    wrist = Vector((x * 1.0, -0.27 + dy, 0.075))
    foot = Vector((x * 1.0, -0.31 + dy, 0.03))
    b.add(nh.ellipsoid(tuple(top.lerp(elbow, 0.45)), (0.065, 0.085, 0.13)), LEGS)       # shoulder / upper arm
    b.add(nh.ellipsoid(tuple(elbow.lerp(wrist, 0.3)), (0.05, 0.055, 0.09)), LEGS)       # forearm muscle
    b.add(nh.tube([tuple(top), tuple(elbow), tuple(wrist), tuple(foot)], [0.07, 0.05, 0.036, 0.034], sides=12), LEGS)
    b.add(nh.ellipsoid(tuple(foot + Vector((0, -0.02, 0.0))), (0.048, 0.06, 0.03)), LEGS)
    for i, sx in enumerate((-1.5, -0.5, 0.5, 1.5)):             # four big spade claws
        base = foot + Vector((sx * 0.02, -0.065 + abs(sx) * 0.008, 0.008))
        claws.append((base, Vector((sx * 0.08, -1, -0.45)).normalized(), 0.055 - abs(sx) * 0.008, 0.016))


def hind_leg(b, claws, x, dy):
    hip = Vector((x * 0.75, 0.27, 0.56))
    stifle = Vector((x * 1.05, 0.18 + dy * 0.3, 0.30))
    hock = Vector((x * 1.0, 0.34 + dy, 0.09))
    toe = Vector((x * 1.0, 0.20 + dy, 0.03))
    b.add(nh.ellipsoid(tuple(hip.lerp(stifle, 0.45) + Vector((0, 0.03, 0))), (0.085, 0.13, 0.17)), SKIN)   # heavy thigh
    b.add(nh.ellipsoid(tuple(stifle.lerp(hock, 0.35) + Vector((0, 0.01, 0))), (0.05, 0.065, 0.11)), LEGS)  # gaskin
    b.add(nh.tube([tuple(hip), tuple(stifle), tuple(hock), tuple(hock + Vector((0, 0.0, -0.05)))],
                  [0.08, 0.055, 0.035, 0.033], sides=12), LEGS)
    b.add(nh.tube([tuple(hock + Vector((0, 0.01, -0.06))), tuple(toe)], [0.034, 0.038], sides=12,
                  scale_xy=(1.4, 0.8)), LEGS)   # long sole
    for sx in (-2, -1, 0, 1, 2):                                 # five clawed toes
        base = toe + Vector((sx * 0.017, -0.03 + abs(sx) * 0.008, 0.0))
        claws.append((base, Vector((sx * 0.12, -1, -0.4)).normalized(), 0.045 - abs(sx) * 0.007, 0.013))


def tail():
    pts = [(0, 0.38, 0.50), (0, 0.52, 0.44), (0.01, 0.64, 0.34), (0.03, 0.73, 0.21), (0.07, 0.82, 0.07)]  # low, sagging arc
    return nh.tube(pts, [0.085, 0.066, 0.046, 0.026, 0.006], sides=16)


def colour(co, n):
    c = nh.lerp(SKIN, BACK, nh.smoothstep(0.3, 0.9, n.z))
    c = nh.lerp(c, BELLY, nh.smoothstep(-0.1, -0.7, n.z) * nh.smoothstep(0.15, 0.3, co.z))
    # legs darker and hairier below the body
    legs = (1.0 - nh.smoothstep(0.20, 0.34, co.z)) * (1.0 - nh.smoothstep(0.38, 0.5, co.y))
    c = nh.lerp(c, LEGS, 0.85 * legs)
    # bare snout tip
    F, _U = frame()
    t = (co - HEAD0).dot(F)
    c = nh.lerp(c, NOSE, nh.smoothstep(0.30, 0.38, t) * (1.0 - nh.smoothstep(-0.55, -0.5, co.y) * 0) * (co.y < -0.6))
    # soil-stained, mottled
    m = noise.noise(co * 18.0)
    c = nh.lerp(c, (0.55, 0.40, 0.30), 0.18 * max(0.0, m))
    return tuple(max(0.0, v * (1.0 + 0.06 * noise.noise(co * 70.0))) for v in c)


def build():
    b = nh.MeshBuilder()
    b.add(trunk(), SKIN)
    b.add(head(), SKIN)
    # short thick neck and a full jowl blending the head into the shoulders
    b.add(nh.ellipsoid((0, -0.43, 0.41), (0.10, 0.10, 0.11)), SKIN)
    b.add(nh.ellipsoid(tuple(hp(0.02, 0, -0.05)), (0.075, 0.08, 0.06)), SKIN)
    # brow over the small eyes
    for sx in (-1, 1):
        b.add(nh.ellipsoid(tuple(hp(EYE_T, sx * 0.042, EYE_U + 0.012)), (0.022, 0.03, 0.012)), SKIN)
    # nasal disc: a flat, slightly swollen pad at the snout tip
    b.add(nh.ellipsoid(tuple(hp(0.388, 0, 0.002)), (0.044, 0.02, 0.042)), NOSE)
    claws = []
    front_leg(b, claws, -0.115, 0.035)
    front_leg(b, claws, 0.115, -0.03)
    hind_leg(b, claws, -0.125, -0.03)
    hind_leg(b, claws, 0.125, 0.035)
    b.add(tail(), SKIN)
    fused = b.fuse(voxel=0.0065, smooth=10, smooth_factor=0.55, max_tris=11000)
    fused.normal_update()
    surf = q.Surface(fused)
    mb = nh.MeshBuilder()
    mb.add(fused, colour)
    F, U = frame()
    # ears: tall tubular leaves, cupped forward-outward, upright and a little back
    for sx in (-1, 1):
        base = hp(0.0, sx * 0.05, 0.075)
        d = Vector((sx * 0.30, 0.28, 1.0)).normalized()
        pts = [base + d * (0.22 * k / 5) for k in range(6)]
        radii = [0.032, 0.052, 0.058, 0.050, 0.030, 0.006]
        ear = nh.tube([tuple(p) for p in pts], radii, sides=14, scale_xy=(0.42, 1.0))
        mb.add(ear, EAR)
    # small eyes, high on the head behind the snout
    for sx in (-1, 1):
        p, n = surf.hit(hp(EYE_T, 0, EYE_U), (sx, 0, 0))
        q.set_eye(mb, p, n, 0.0085, SKIN, F, iris=(0.10, 0.06, 0.04))
    # nostrils on the disc, and the small mouth under the snout
    for sx in (-1, 1):
        p, n = surf.hit(hp(0.36, sx * 0.016, 0.004), tuple(F))
        mb.add(nh.ellipsoid(tuple(p - n * 0.002), (0.007, 0.006, 0.009)), (0.12, 0.08, 0.08))
    for sx in (-1, 1):
        a, _ = surf.hit(hp(0.36, sx * 0.01, -0.02), tuple(Vector((sx, 0, 0)) * 0.6 - U))
        bb, _ = surf.hit(hp(0.30, sx * 0.02, -0.025), tuple(Vector((sx, 0, 0)) * 0.7 - U))
        mb.add(nh.tube([tuple(a), tuple(bb)], [0.0025, 0.002], sides=6), (0.20, 0.14, 0.12))
    for base, d, ln, r in claws:
        mb.add(nh.tube([tuple(base - d * 0.005), tuple(base + d * ln * 0.6), tuple(base + d * ln)], [r, r * 0.8, 0.0],
                       sides=8, scale_xy=(1.0, 0.45)), CLAW, alpha=nh.HORN_ALPHA)
    obj = mb.to_object("OrycteropusAfer", roughness=0.8)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, "OrycteropusAfer", ground=(0.55, 0.48, 0.32), views=((35, 22), (-90, 6), (20, 60), (0, 8)))
