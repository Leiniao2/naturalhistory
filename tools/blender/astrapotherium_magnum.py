"""
Procedural Astrapotherium magnum (Early-Middle Miocene of Patagonia and Chile)
for map colonies: a hippo-sized, at least partly aquatic South American
hoofed mammal (Astrapotheria) with no living kin.

Built in metres to the dossier (tools/dossiers/animals/astrapotherium_magnum.md):
~2.5 m long, ~1 t (Wikipedia). A long, heavy, barrel-bodied animal on short
legs, the forelimbs much stronger than the weak hind limbs (the back slopes
down from the shoulders to a lower rump), small plantigrade feet; a short
thick neck; a big head with a high, domed cranium and high-set orbits, a
short upper jaw with retracted nasals carrying a short, tapir-like proboscis,
a long, deep lower jaw projecting beyond it; four tusks - the upper canines
curving down and forward along the jaw, the lower canines curving forward and
out from the front of the lower jaw over the broad, procumbent lower incisors.
Small ears, a short tail. Bare grey-brown hide, darker on the back (inferred).

Self-contained (lofted trunk and head, tubes and ellipsoids fused into one
skin); eyes from nh_neo_quad.set_eye. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/astrapotherium_magnum.py -- [--render out.png]

Output: Assets/Resources/Models/Species/AstrapotheriumMagnum.fbx
"""

import math
import sys
from pathlib import Path

import bmesh
from mathutils import Vector, noise

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_neo_quad as q  # noqa: E402  (set_eye, Surface, bent_tube only)

HIDE = (0.40, 0.35, 0.31)
BACK = (0.27, 0.23, 0.20)
BELLY = (0.55, 0.49, 0.43)
SNOUT = (0.33, 0.28, 0.25)
IVORY = (0.86, 0.80, 0.66)
NAIL = (0.22, 0.19, 0.16)

TRUNK = [  # (y, z top, z bottom, half width): highest over the strong shoulders, sloping to a low rump
    (-0.86, 0.98, 0.64, 0.20),
    (-0.72, 1.12, 0.52, 0.30),
    (-0.52, 1.19, 0.43, 0.37),
    (-0.22, 1.17, 0.37, 0.42),
    (0.12, 1.12, 0.36, 0.43),
    (0.42, 1.07, 0.40, 0.40),
    (0.66, 1.02, 0.46, 0.35),
    (0.86, 0.95, 0.54, 0.27),
    (0.99, 0.86, 0.62, 0.17),
    (1.05, 0.78, 0.69, 0.08),
]
HEAD0 = Vector((0, -0.93, 0.98))
PITCH = 24.0
HEAD = [  # (t m along the axis, u top, u bottom, half width): domed cranium, short upper jaw
    (-0.06, 0.15, -0.17, 0.16),
    (0.04, 0.22, -0.23, 0.205),
    (0.16, 0.24, -0.25, 0.205),
    (0.27, 0.20, -0.24, 0.17),
    (0.37, 0.13, -0.22, 0.135),
    (0.45, 0.08, -0.19, 0.115),
    (0.50, 0.05, -0.16, 0.10),
    (0.52, 0.02, -0.12, 0.07),
]
EYE_T, EYE_U = 0.21, 0.065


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


def trunk():
    def ring(row, a):
        y, zt, zb, hw = row
        zc, hh = (zt + zb) / 2, (zt - zb) / 2
        sa, ca = math.sin(a), math.cos(a)
        w = hw * (1.0 - 0.12 * max(0.0, sa) ** 2 + 0.05 * max(0.0, -sa))
        return Vector((ca * w, y, zc + sa * hh))
    return loft(TRUNK, 28, ring)


def head():
    F, U = frame()

    def ring(row, a):
        t, ut, ub, hw = row
        uc, hh = (ut + ub) / 2, (ut - ub) / 2
        sa, ca = math.sin(a), math.cos(a)
        w = hw * (1.0 - 0.15 * max(0.0, sa) ** 2)
        return HEAD0 + F * t + Vector((ca * w, 0, 0)) + U * (uc + sa * hh)
    return loft(HEAD, 26, ring)


def leg(b, nails, top, knee, low, foot, r, front):
    b.add(nh.ellipsoid(tuple(top.lerp(knee, 0.45)), (r * 1.3, r * 1.6, (top - knee).length * 0.6)), HIDE)
    b.add(nh.ellipsoid(tuple(knee.lerp(low, 0.35)), (r * 1.0, r * 1.15, (knee - low).length * 0.45)), HIDE)
    b.add(nh.tube([tuple(top), tuple(knee), tuple(low), tuple(foot + Vector((0, 0, r * 0.5)))],
                  [r * 1.3, r * 1.0, r * 0.8, r * 0.8], sides=14), HIDE)
    # small plantigrade foot: a broad sole with five short toes
    b.add(nh.ellipsoid(tuple(foot + Vector((0, -r * 0.35, r * 0.35))), (r * 1.05, r * 1.35, r * 0.45)), HIDE)
    for i in range(5):
        f = i / 4 - 0.5
        tip = foot + Vector((f * r * 1.5, -r * (1.25 - abs(f) * 0.6), r * 0.18))
        nails.append((tip, Vector((f * 0.4, -1, -0.3)).normalized(), r * 0.32))


def colour(co, n):
    c = nh.lerp(HIDE, BACK, nh.smoothstep(0.2, 0.9, n.z) * 0.8)
    c = nh.lerp(c, BELLY, nh.smoothstep(-0.2, -0.8, n.z) * 0.6)
    F, U = frame()
    t = (co - HEAD0).dot(F)
    if t > 0.4 and co.y < -1.2:
        c = nh.lerp(c, SNOUT, 0.6)
    m = noise.noise(co * 6.0)
    c = nh.lerp(c, nh.lerp(c, BELLY, 0.4), 0.25 * max(0.0, m))
    return tuple(max(0.0, v * (1.0 + 0.04 * noise.noise(co * 40.0))) for v in c)


def build():
    F, U = frame()
    b = nh.MeshBuilder()
    b.add(trunk(), HIDE)
    b.add(head(), HIDE)
    # thick neck and the deep jowls
    b.add(nh.tube([(0, -0.70, 0.88), (0, -0.85, 0.92), tuple(hp(0.06, 0, -0.02))], [0.30, 0.27, 0.22], sides=18,
                  scale_xy=(0.95, 1.0)), HIDE)
    for sx in (-1, 1):
        b.add(nh.ellipsoid(tuple(hp(0.14, sx * 0.13, -0.13)), (0.08, 0.16, 0.12)), HIDE)              # masseter
    # long, deep lower jaw projecting beyond the short upper jaw, broad at the incisors
    b.add(nh.tube([tuple(hp(0.10, 0, -0.18)), tuple(hp(0.40, 0, -0.22)), tuple(hp(0.62, 0, -0.20))],
                  [0.13, 0.10, 0.075], sides=16, scale_xy=(1.25, 0.8)), HIDE)
    b.add(nh.ellipsoid(tuple(hp(0.64, 0, -0.19)), (0.10, 0.06, 0.05)), SNOUT)
    # short tapir-like proboscis from the retracted nostrils over the upper lip
    pro = [hp(0.42, 0, 0.04), hp(0.52, 0, 0.02), hp(0.60, 0, -0.05), hp(0.65, 0, -0.13), hp(0.66, 0, -0.17)]
    b.add(nh.tube([tuple(p) for p in pro], [0.085, 0.075, 0.065, 0.058, 0.055], sides=14, scale_xy=(1.1, 1.0)), SNOUT)
    nails = []
    leg(b, nails, Vector((-0.26, -0.50, 0.86)), Vector((-0.31, -0.44, 0.48)), Vector((-0.29, -0.53, 0.15)),
        Vector((-0.29, -0.56, 0.0)), 0.115, True)
    leg(b, nails, Vector((0.26, -0.50, 0.86)), Vector((0.31, -0.40, 0.48)), Vector((0.29, -0.43, 0.15)),
        Vector((0.29, -0.45, 0.0)), 0.115, True)
    leg(b, nails, Vector((-0.25, 0.64, 0.78)), Vector((-0.30, 0.50, 0.44)), Vector((-0.28, 0.64, 0.13)),
        Vector((-0.28, 0.62, 0.0)), 0.095, False)
    leg(b, nails, Vector((0.25, 0.64, 0.78)), Vector((0.30, 0.54, 0.44)), Vector((0.28, 0.72, 0.13)),
        Vector((0.28, 0.70, 0.0)), 0.095, False)
    b.add(nh.tube([(0, 1.02, 0.80), (0, 1.12, 0.70), (0, 1.17, 0.58)], [0.06, 0.045, 0.02], sides=10), HIDE)
    fused = b.fuse(voxel=0.014, smooth=10, smooth_factor=0.55, max_tris=12000)
    fused.normal_update()
    surf = q.Surface(fused)
    mb = nh.MeshBuilder()
    mb.add(fused, colour)
    for sx in (-1, 1):
        p, n = surf.hit(hp(EYE_T, 0, EYE_U), (sx, 0, 0.25))
        q.set_eye(mb, p, n, 0.024, HIDE, F, iris=(0.20, 0.13, 0.07))
        # small rounded ears on top of the domed skull
        base, _n = surf.hit(hp(-0.02, sx * 0.08, 0.0), (sx * 0.6, 0.1, 1.0))
        mb.add(nh.ellipsoid(tuple(base + Vector((sx * 0.01, 0.0, 0.025))), (0.02, 0.035, 0.045)), HIDE)
        # upper tusks (canines): down and a little forward along the side of the lower jaw
        root = hp(0.44, sx * 0.075, -0.13)
        mb.add(q.bent_tube(root, F * 0.35 - U * 1.0 + Vector((sx * 0.12, 0, 0)), 0.24, 0.035, bend=F * 0.5, tip_r=0.006),
               nh.horn_gradient(root, root + (F * 0.5 - U) * 0.2, (0.72, 0.64, 0.48), IVORY), alpha=nh.IVORY_ALPHA)
        # lower tusks: forward, out and up from the front of the lower jaw
        root = hp(0.60, sx * 0.07, -0.17)
        mb.add(q.bent_tube(root, F * 1.0 + Vector((sx * 0.35, 0, 0)) + U * 0.15, 0.20, 0.03, bend=U * 0.9, tip_r=0.005),
               nh.horn_gradient(root, root + F * 0.18, (0.72, 0.64, 0.48), IVORY), alpha=nh.IVORY_ALPHA)
        # nostrils at the proboscis tip
        p, n = surf.hit(hp(0.64, sx * 0.025, -0.15), tuple(F * 0.3 - U))
        mb.add(nh.ellipsoid(tuple(p), (0.014, 0.014, 0.01)), (0.10, 0.08, 0.07))
    # procumbent lower incisors at the front of the jaw
    for i in range(4):
        f = (i / 3 - 0.5)
        root = hp(0.64, f * 0.09, -0.19)
        mb.add(q.bent_tube(root, F + U * 0.1, 0.035, 0.009, tip_r=0.006, flat=0.5), IVORY, alpha=nh.IVORY_ALPHA)
    for tip, d, r in nails:
        mb.add(nh.tube([tuple(tip - d * r * 0.3), tuple(tip + d * r * 0.6)], [r * 0.6, r * 0.3], sides=8,
                       scale_xy=(1.0, 0.6)), NAIL, alpha=nh.HORN_ALPHA)
    obj = mb.to_object("AstrapotheriumMagnum", roughness=0.6)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, "AstrapotheriumMagnum", ground=(0.45, 0.42, 0.30))
