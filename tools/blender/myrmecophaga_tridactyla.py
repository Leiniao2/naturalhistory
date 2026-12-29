"""
Procedural Myrmecophaga tridactyla (giant anteater; Pliocene-Recent, Central and
South America) for map colonies.

Built in metres to the dossier (tools/dossiers/animals/myrmecophaga_tridactyla.md):
total 2.0 m (head 0.30 m, head-body ~1.25 m, tail ~0.75 m), shoulder ~0.62 m.
A deep, narrow (laterally compressed) body highest over the shoulders and
loins with an erect mane of long hair along the spine; a short thick neck; a
long, narrow, tube-like head that tapers from a small cranium to the tiny mouth
at the tip, held low; tiny eyes and small round ears. Stout forelegs walked on
the knuckles, the three big claws (the third digit's largest) folded in under
the hand; plantigrade hind feet with five short claws. A huge flag-like tail:
long hair hanging from a low-carried tail, nearly to the ground. Grizzled grey
head and body, white forelegs with black wrist bands and hands, dark hind legs
and tail, and the signature black, white-edged band running diagonally back
and up from the throat across the shoulder to a point on the back.

Self-contained (lofted trunk/head/tail, tubes and ellipsoids fused into one
skin); eyes from nh_neo_quad.set_eye. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/myrmecophaga_tridactyla.py -- [--render out.png]

Output: Assets/Resources/Models/Species/MyrmecophagaTridactyla.fbx
"""

import math
import sys
from pathlib import Path

import bmesh
from mathutils import Vector, noise

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_neo_quad as q  # noqa: E402  (set_eye, Surface only)

GREY = (0.44, 0.42, 0.38)       # grizzled body
HEADC = (0.58, 0.56, 0.51)      # paler grey head
WHITE = (0.84, 0.82, 0.76)      # forelegs, stripe edges
BLACK = (0.07, 0.065, 0.06)
DARK = (0.24, 0.21, 0.18)       # hind legs, tail
CLAW = (0.30, 0.27, 0.24)

TRUNK = [  # (y, z top, z bottom, half width): highest over the loins, deep belly
    (-0.56, 0.48, 0.30, 0.085),
    (-0.48, 0.56, 0.26, 0.12),
    (-0.38, 0.615, 0.23, 0.15),
    (-0.24, 0.645, 0.205, 0.165),
    (-0.06, 0.67, 0.20, 0.175),
    (0.12, 0.69, 0.215, 0.172),
    (0.27, 0.68, 0.245, 0.158),
    (0.38, 0.635, 0.285, 0.135),
    (0.45, 0.565, 0.33, 0.105),
    (0.49, 0.49, 0.37, 0.06),
]
TAIL = [  # (y, z top, z bottom, half width): long hair hanging from the low-carried tail
    (0.40, 0.55, 0.36, 0.08),
    (0.54, 0.54, 0.25, 0.075),
    (0.70, 0.50, 0.15, 0.07),
    (0.86, 0.45, 0.09, 0.062),
    (1.00, 0.39, 0.075, 0.052),
    (1.12, 0.32, 0.085, 0.038),
    (1.20, 0.25, 0.12, 0.022),
    (1.23, 0.20, 0.155, 0.008),
]
HEAD0 = Vector((0, -0.68, 0.40))
PITCH = 42.0
HEAD = [  # (t m along the axis, u top, u bottom, half width)
    (-0.04, 0.060, -0.075, 0.068),
    (0.00, 0.068, -0.075, 0.070),
    (0.05, 0.058, -0.064, 0.058),
    (0.10, 0.042, -0.048, 0.040),
    (0.16, 0.032, -0.036, 0.030),
    (0.22, 0.026, -0.029, 0.024),
    (0.28, 0.021, -0.023, 0.019),
    (0.32, 0.018, -0.019, 0.016),
    (0.335, 0.011, -0.011, 0.010),
]
EYE_T, EYE_U = 0.035, 0.035


def frame():
    p = math.radians(PITCH)
    return Vector((0, -math.cos(p), -math.sin(p))), Vector((0, -math.sin(p), math.cos(p)))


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


def yz_loft(rows, sides=24, narrow_top=0.2):
    def ring(row, a):
        y, zt, zb, hw = row
        zc, hh = (zt + zb) / 2, (zt - zb) / 2
        sa, ca = math.sin(a), math.cos(a)
        w = hw * (1.0 - narrow_top * max(0.0, sa) ** 2)
        return Vector((ca * w, y, zc + sa * hh))
    return loft(rows, sides, ring)


def head():
    F, U = frame()

    def ring(row, a):
        t, ut, ub, hw = row
        uc, hh = (ut + ub) / 2, (ut - ub) / 2
        sa, ca = math.sin(a), math.cos(a)
        return HEAD0 + F * t + Vector((ca * hw, 0, 0)) + U * (uc + sa * hh)
    return loft(HEAD, 20, ring)


def front_leg(b, claws, x, dy):
    top = Vector((x * 0.75, -0.40, 0.48))
    elbow = Vector((x * 1.05, -0.34 + dy * 0.3, 0.27))
    wrist = Vector((x * 1.0, -0.38 + dy, 0.09))
    hand = Vector((x * 1.0, -0.40 + dy, 0.04))
    b.add(nh.ellipsoid(tuple(top.lerp(elbow, 0.45)), (0.07, 0.09, 0.14)), WHITE)       # massive shoulder / upper arm
    b.add(nh.ellipsoid(tuple(elbow.lerp(wrist, 0.3)), (0.052, 0.058, 0.09)), WHITE)    # forearm
    b.add(nh.tube([tuple(top), tuple(elbow), tuple(wrist), tuple(hand)], [0.075, 0.055, 0.042, 0.04], sides=12), WHITE)
    # the hand: knuckles on the ground, claws folded in under and behind it
    b.add(nh.ellipsoid(tuple(hand + Vector((-x * 0.1, -0.02, -0.005))), (0.05, 0.06, 0.036)), BLACK)
    for k, ln in ((-1, 0.05), (0, 0.075), (1, 0.045)):
        base = hand + Vector((k * 0.017 - x * 0.12, -0.05, 0.0))
        claws.append((base, Vector((-math.copysign(0.35, x), 0.6, -0.1)).normalized(), ln, 0.011))


def hind_leg(b, claws, x, dy):
    hip = Vector((x * 0.75, 0.30, 0.48))
    stifle = Vector((x * 1.05, 0.19 + dy * 0.3, 0.27))
    heel = Vector((x * 1.0, 0.32 + dy, 0.06))
    toe = Vector((x * 1.0, 0.20 + dy, 0.025))
    b.add(nh.ellipsoid(tuple(hip.lerp(stifle, 0.45) + Vector((0, 0.03, 0))), (0.075, 0.11, 0.15)), DARK)
    b.add(nh.ellipsoid(tuple(stifle.lerp(heel, 0.35)), (0.045, 0.055, 0.09)), DARK)
    b.add(nh.tube([tuple(hip), tuple(stifle), tuple(heel)], [0.075, 0.05, 0.034], sides=12), DARK)
    b.add(nh.tube([tuple(heel), tuple(toe)], [0.034, 0.036], sides=12, scale_xy=(1.4, 0.7)), DARK)   # plantigrade sole
    for k in (-2, -1, 0, 1, 2):
        base = toe + Vector((k * 0.014, -0.025 + abs(k) * 0.006, 0.0))
        claws.append((base, Vector((k * 0.1, -1, -0.4)).normalized(), 0.022, 0.007))


def stripe(co):
    """The black, white-edged band: from the throat diagonally back and up across the
    shoulder, narrowing to a sharp point on the back. Returns (black, white) weights."""
    p0, p1 = Vector((-0.62, 0.25)), Vector((0.18, 0.68))
    d = p1 - p0
    v = Vector((co.y, co.z)) - p0
    t = v.dot(d) / d.length_squared
    if t < -0.15 or t > 1.0:
        return 0.0, 0.0
    dist = abs(v.x * d.y - v.y * d.x) / d.length
    half = 0.095 * (1.0 - max(0.0, t)) ** 0.8
    edge = 0.035 * (1.0 - max(0.0, t)) ** 0.5 + 0.008
    blk = 1.0 - nh.smoothstep(half - 0.008, half + 0.004, dist)
    wht = (1.0 - nh.smoothstep(half + edge - 0.008, half + edge + 0.004, dist)) * (1.0 - blk)
    return blk, wht


def colour(co, n):
    F, _U = frame()
    c = GREY
    th = (co - HEAD0).dot(F)
    c = nh.lerp(c, HEADC, nh.smoothstep(-0.10, 0.0, th) * (co.y < -0.55))
    # dark rump, hind legs and tail
    c = nh.lerp(c, DARK, nh.smoothstep(-0.15, 0.45, co.y) * 0.75)
    c = nh.lerp(c, nh.lerp(GREY, DARK, 0.4), nh.smoothstep(0.3, 0.9, n.z) * 0.4 * (co.y > -0.5))
    blk, wht = stripe(co)
    if co.y < 0.15 and co.z > 0.2:
        c = nh.lerp(c, WHITE, wht * 0.9)
        c = nh.lerp(c, BLACK, blk)
    # forelegs: white with black wrist bands; pale fringe on the tail's lower edge
    if co.y < -0.25 and co.y > -0.52 and abs(co.x) > 0.06 and co.z < 0.34:
        c = nh.lerp(c, WHITE, 1.0 - nh.smoothstep(0.30, 0.34, co.z))
        c = nh.lerp(c, BLACK, 1.0 - nh.smoothstep(0.10, 0.125, co.z))
    if co.y > 0.5:
        c = nh.lerp(c, nh.lerp(DARK, GREY, 0.6), (1.0 - nh.smoothstep(0.08, 0.2, co.z)) * 0.7)
    m = noise.noise(co * 40.0)   # grizzled
    return tuple(max(0.0, v * (1.0 + 0.12 * m)) for v in c)


def build():
    b = nh.MeshBuilder()
    b.add(yz_loft(TRUNK, 26, 0.25), GREY)
    b.add(yz_loft(TAIL, 22, 0.1), DARK)
    b.add(head(), HEADC)
    # thick neck with long throat hair
    b.add(nh.tube([(0, -0.48, 0.45), (0, -0.60, 0.43), (0, -0.68, 0.40)], [0.12, 0.095, 0.07], sides=16,
                  scale_xy=(0.75, 1.0)), GREY)
    b.add(nh.ellipsoid((0, -0.56, 0.36), (0.075, 0.10, 0.08)), GREY)
    # erect mane of long hair along the spine: a continuous thin crest, tallest over the shoulders
    # and rump, running into the tail
    crest = []
    for y, h in ((-0.50, 0.005), (-0.40, 0.015), (-0.26, 0.03), (-0.08, 0.035), (0.10, 0.035), (0.26, 0.045),
                 (0.38, 0.045), (0.46, 0.03)):
        top = [r for r in TRUNK if r[0] >= y - 1e-6][0][1]
        crest.append(((0, y, top - 0.02 + h * 0.5), h * 0.5 + 0.02))
    b.add(nh.tube([c for c, _ in crest], [r for _, r in crest], sides=12, scale_xy=(0.45, 1.0)), GREY)
    claws = []
    front_leg(b, claws, -0.10, 0.03)
    front_leg(b, claws, 0.10, -0.03)
    hind_leg(b, claws, -0.105, -0.03)
    hind_leg(b, claws, 0.105, 0.03)
    fused = b.fuse(voxel=0.0075, smooth=10, smooth_factor=0.55, max_tris=9500)
    fused.normal_update()
    # long coarse hair: ragged displacement on the mane, tail fringe and flanks
    for v in fused.verts:
        if v.co.z < 0.08 or v.co.y < -0.62:
            continue
        hair = (0.022 if v.co.z < 0.3 else 0.014) if v.co.y > 0.45 else 0.006
        a = hair * max(0.0, noise.noise(Vector((v.co.x * 25, v.co.y * 40, v.co.z * 12))))
        v.co += v.normal * a + Vector((0, 0, -a * 0.5))
    fused.normal_update()
    surf = q.Surface(fused)
    mb = nh.MeshBuilder()
    mb.add(fused, colour)
    F, U = frame()
    for sx in (-1, 1):
        # small round ears at the back of the head
        base = hp(-0.025, sx * 0.05, 0.05)
        mb.add(nh.ellipsoid(tuple(base + Vector((sx * 0.008, 0.004, 0.006))), (0.007, 0.014, 0.016)), HEADC)
        p, n = surf.hit(hp(EYE_T, 0, EYE_U), (sx, 0, 0.0))
        q.set_eye(mb, p, n, 0.0055, HEADC, F, iris=(0.06, 0.04, 0.03))
    # tiny mouth opening at the tip of the snout
    tip, _ = surf.hit(hp(0.30, 0, 0), tuple(F))
    mb.add(nh.ellipsoid(tuple(tip), (0.005, 0.003, 0.0035)), (0.12, 0.09, 0.09))
    for base, d, ln, r in claws:
        mb.add(nh.tube([tuple(base - d * 0.004), tuple(base + d * ln * 0.6), tuple(base + d * ln)], [r, r * 0.8, 0.0],
                       sides=8, scale_xy=(0.7, 1.0)), CLAW, alpha=nh.HORN_ALPHA)
    obj = mb.to_object("MyrmecophagaTridactyla", roughness=0.85)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, "MyrmecophagaTridactyla", ground=(0.45, 0.42, 0.30))
