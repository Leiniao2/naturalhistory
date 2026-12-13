"""
Procedural Aepycamelus giraffinus (Middle-Late Miocene of North America) for
map colonies: the "giraffe camel".

A humpless camel with enormously long, slender legs and a long neck rising at
about 60 degrees that put its small head about 3 m above the ground, where it
browsed on trees. The trunk is a full camel trunk (about 0.6 of head height
long, deep-chested, tucked-up flank), not a giraffe's short sloping one; the
back is nearly level. Elbow and stifle sit at the same height (Wikipedia /
AMNH mount); long metapodials put the carpus and hock low. Broad padded
two-toed feet with small nails, a thin hanging tail, a long llama-like head
held near horizontal with short pointed ears. Tawny coat, rufous back, pale
belly and inner legs (inferred from living camelids and the restorations; see
tools/dossiers/animals/aepycamelus_giraffinus.md).

Built with nh_neo_quad.py (neck, head, tail, eyes, colouring); the trunk and
legs are this script's own (camel_trunk, camel_front_leg, camel_hind_leg),
swapped in for the builder's generic parts in this process only.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/aepycamelus_giraffinus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/AepycamelusGiraffinus.fbx
"""

import math
import sys
from pathlib import Path

import bmesh
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_neo_quad as q  # noqa: E402

# Trunk stations: (y, z top, z bottom, half width), shoulders at y = -length/2. Measured from the
# Harder and N. Tamura restorations scaled to a ~2.9 m head height: withers ~1.9 m, chest floor
# ~1.2 m behind the elbows, flank tucked up to ~1.4 m in front of the stifle, level back.
TRUNK = [
    (-0.95, 1.62, 1.44, 0.08),
    (-0.88, 1.76, 1.31, 0.15),
    (-0.76, 1.87, 1.23, 0.195),
    (-0.56, 1.91, 1.20, 0.215),
    (-0.30, 1.88, 1.21, 0.225),
    (-0.02, 1.85, 1.26, 0.225),
    (0.26, 1.84, 1.35, 0.205),
    (0.46, 1.85, 1.40, 0.195),
    (0.64, 1.84, 1.38, 0.19),
    (0.80, 1.78, 1.38, 0.17),
    (0.91, 1.67, 1.43, 0.125),
    (0.96, 1.56, 1.48, 0.06),
]


def camel_trunk(b, L):
    """Lofted egg-section trunk: deep, narrow-topped rib cage, tucked flank, rounded rump."""
    c = q.colour_of(L.s, q.COAT)
    bm = bmesh.new()
    sides = 24
    rings = []
    for y, zt, zb, hw in TRUNK:
        zc, hh = (zt + zb) / 2, (zt - zb) / 2
        ring = []
        for k in range(sides):
            a = k / sides * math.tau
            sa, ca = math.sin(a), math.cos(a)
            # egg: narrower along the spine, fullest a little below the middle of the ribs
            w = hw * (1.0 - 0.18 * max(0.0, sa) ** 1.5 + 0.04 * max(0.0, -sa))
            ring.append(bm.verts.new((ca * w, y, zc + sa * hh)))
        rings.append(ring)
    for a, d in zip(rings, rings[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            bm.faces.new([a[k], a[j], d[j], d[k]])
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    b.add(bm, c)


def camel_extra(b, L):
    """Deep neck root blending into the chest, and short leaf-shaped ears laid up and back."""
    s = L.s
    c = q.colour_of(s, q.COAT)
    b.add(nh.ellipsoid(tuple(L.neck0 + L.neck_dir * 0.16 + Vector((0, 0.02, -0.03))), (0.14, 0.17, 0.24)), c)
    hr, HL, e = s.head_r, s.head_len, 0.11
    for sx in (-1, 1):
        base = Vector(L.h(0.10, sx * hr[0] / HL * 0.6, hr[1] / HL * 0.75))
        tip = base + Vector((sx * e * 0.45, e * 0.55, e * 0.75))
        b.add(nh.tube([tuple(base), tuple(base.lerp(tip, 0.45)), tuple(tip)], [e * 0.28, e * 0.27, 0.006],
                      sides=10, scale_xy=(1.0, 0.45)), c)


def _pad(L, foot, r):
    """Broad flat camelid foot pad plus two small toenails at the front."""
    s = L.s
    pad = s.leg_col or s.pale
    c = foot + Vector((0, -r * 0.4, r * 0.48))
    out = [(nh.ellipsoid(tuple(c), (r * 1.45, r * 1.9, r * 0.6), subdivisions=3), pad)]
    for sx in (-1, 1):
        tip = c + Vector((sx * r * 0.5, -r * 1.7, -r * 0.15))
        s._claws.append((tip, Vector((sx * 0.15, -1, -0.4)).normalized(), r * 0.85))
    return out


def camel_front_leg(b, L, x, stride):
    s = L.s
    col = q.colour_of(s, q.COAT)
    ys = L.ys
    foot = Vector((x, ys + stride, 0.0))
    top = Vector((x * 0.8, ys + 0.04, 1.72))
    elbow = Vector((x * 1.02, ys + 0.12, 1.24))
    carpus = Vector((x, ys + stride * 0.45 + 0.02, 0.78))
    fet = Vector((x, foot.y + 0.05, 0.14))
    toe = Vector((x, foot.y - 0.03, 0.05))
    # shoulder / upper arm mass fused into the chest, forearm muscle tapering to a slim knee
    b.add(nh.ellipsoid(tuple(top.lerp(elbow, 0.45) + Vector((0, 0.01, 0))), (0.075, 0.13, 0.30)), col)
    b.add(nh.ellipsoid(tuple(elbow.lerp(carpus, 0.25)), (0.055, 0.065, 0.16)), col)
    b.add(nh.tube([tuple(top), tuple(elbow), tuple(elbow.lerp(carpus, 0.5)), tuple(carpus), tuple(carpus.lerp(fet, 0.5)),
                   tuple(fet), tuple(toe)],
                  [0.10, 0.068, 0.046, 0.042, 0.031, 0.040, 0.034], sides=12), col)
    for part, c in _pad(L, foot, 0.05):
        b.add(part, c)


def camel_hind_leg(b, L, x, stride):
    s = L.s
    col = q.colour_of(s, q.COAT)
    yh = L.yh
    foot = Vector((x, yh + stride * 0.9 - 0.04, 0.0))
    hip = Vector((x * 0.8, yh + 0.04, 1.72))
    stifle = Vector((x * 1.06, yh - 0.12 + stride * 0.15, 1.22))
    hock = Vector((x, yh + 0.12 + stride * 0.55, 0.60))
    fet = Vector((x, foot.y + 0.05, 0.14))
    toe = Vector((x, foot.y - 0.03, 0.05))
    # thigh: a long flat triangle from the rump down to the stifle at belly level, slim gaskin
    b.add(nh.ellipsoid(tuple(hip.lerp(stifle, 0.42) + Vector((0, 0.06, 0))), (0.085, 0.17, 0.32)), col)
    b.add(nh.ellipsoid(tuple(stifle.lerp(hock, 0.28) + Vector((0, 0.015, 0))), (0.05, 0.07, 0.16)), col)
    b.add(nh.tube([tuple(hip), tuple(stifle), tuple(stifle.lerp(hock, 0.5)), tuple(hock), tuple(hock.lerp(fet, 0.5)),
                   tuple(fet), tuple(toe)],
                  [0.11, 0.066, 0.046, 0.042, 0.030, 0.040, 0.034], sides=12), col)
    b.add(nh.ellipsoid(tuple(hock + Vector((0, 0.035, 0.02))), (0.032, 0.04, 0.05)), col)   # point of the hock
    for part, c in _pad(L, foot, 0.05):
        b.add(part, c)


SPEC = q.Spec(
    name="AepycamelusGiraffinus",
    leg_f=1.22, leg_h=1.18, length=1.28, girth=(0.21, 0.30),
    stride=0.20,
    neck_len=1.25, neck_angle=60, neck_r=(0.17, 0.095),
    head_len=0.48, head_r=(0.082, 0.105), snout_r=(0.055, 0.075), head_pitch=18, lips=0.04, jaw=1.2,
    eye_t=0.30, eye_u=0.35, ears="none",
    tail_len=0.45, tail_r=0.03, tail_tuft=0.028, tail_droop=0.9,
    coat=(0.76, 0.60, 0.36), dark=(0.64, 0.36, 0.18), pale=(0.92, 0.86, 0.72),
    hoof_col=(0.22, 0.18, 0.15), shag=0.0, countershade=0.95, pattern=q.lower_legs((0.88, 0.80, 0.64), z1=0.55, amount=0.55), voxel=0.018, max_tris=7600,
    extra=camel_extra,
)

# species-specific body parts (this process only; the shared builder is unchanged)
q.torso = camel_trunk
q.leg_front = camel_front_leg
q.leg_hind = camel_hind_leg

if __name__ == "__main__":
    q.main(SPEC)
