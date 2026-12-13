"""
Procedural Chalicotherium (Anisodon) grande (Middle Miocene of Europe) for map colonies.

A browsing odd-toed ungulate related to horses and rhinos, with a gorilla-like
stance: long, massive forelimbs raise the withers high above the short, stout
hind legs, so the back slopes steeply to a low, rounded rump. It walked on the
knuckles of its forefeet, the long hooked claws curled under and off the ground.
Deep, barrel-shaped chest, heavy shoulders, a short thick neck carrying a
tapir/horse-like head at about withers height, hardly any tail.
Shoulder height about 1.5 m (model built at that scale; length ~2.1 m).

Built with nh_neo_quad.py's head, neck, eyes and claws; the trunk and the legs are
custom (the shared builder's single-girth trunk and thin limbs can't make the
steep, heavy chalicothere body), patched in for this script's process only.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/anisodon_grande.py -- [--render out.png]

Output: Assets/Resources/Models/Species/AnisodonGrande.fbx
"""

import math
import sys
from pathlib import Path

from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_neo_quad as q  # noqa: E402

# trunk sections along the sloping spine: (y, centre z, half-width, half-height); withers high, rump low
TRUNK = [
    (-0.66, 1.08, 0.20, 0.25),
    (-0.50, 1.12, 0.28, 0.34),
    (-0.30, 1.04, 0.32, 0.40),
    (-0.05, 0.92, 0.34, 0.41),
    (0.20, 0.79, 0.33, 0.37),
    (0.42, 0.69, 0.29, 0.29),
    (0.60, 0.63, 0.25, 0.23),
    (0.72, 0.60, 0.15, 0.15),
]
SHOULDER = Vector((0.0, -0.42, 1.05))   # shoulder joint height / position (x set per side)
HIP = Vector((0.0, 0.50, 0.68))


class Layout(q.Layout):
    """Neck from the front of the high withers, head held forward at about withers height."""

    def __init__(self, s):
        super().__init__(s)
        self.ys, self.yh = SHOULDER.y, HIP.y
        self.zf, self.zh = 1.07, 0.66
        a = math.radians(s.neck_angle)
        self.neck0 = Vector((0, -0.60, 1.24))
        self.neck_dir = Vector((0, -math.cos(a), math.sin(a)))
        self.head0 = self.neck0 + self.neck_dir * s.neck_len
        self.hb = self.head0 - self.F * s.head_r[1] * 0.4

    def axis_z(self, y):
        for (y0, z0, _w, _h), (y1, z1, _w1, _h1) in zip(TRUNK, TRUNK[1:]):
            if y <= y1:
                return z0 + (z1 - z0) * max(0.0, (y - y0) / (y1 - y0))
        return TRUNK[-1][1]


def torso(b, L):
    s = L.s
    c = q.colour_of(s, q.COAT)
    # the barrel: elliptical sections, a little deeper than wide, belly hanging below the axis
    pts = [(0, y, z) for y, z, _w, _h in TRUNK]
    for k in range(len(TRUNK) - 1):
        (y0, z0, w0, h0), (y1, z1, w1, h1) = TRUNK[k], TRUNK[k + 1]
        for j in range(3):
            t = j / 3
            y, z, w, hh = y0 + (y1 - y0) * t, z0 + (z1 - z0) * t, w0 + (w1 - w0) * t, h0 + (h1 - h0) * t
            b.add(nh.ellipsoid((0, y, z - hh * 0.06), (w, 0.22 + hh * 0.25, hh), subdivisions=3), c)
    b.add(nh.tube(pts, [h for _y, _z, _w, h in TRUNK], sides=18,
                  scale_xy=(0.80, 1.0)), c)
    # withers: high, rounded shoulder hump over the shoulder blades
    b.add(nh.ellipsoid((0, -0.42, 1.30), (0.20, 0.30, 0.20), subdivisions=3), c)
    # deep, rounded belly and the low, round rump
    b.add(nh.ellipsoid((0, 0.12, 0.66), (0.30, 0.34, 0.22), subdivisions=3), c)
    b.add(nh.ellipsoid((0, 0.55, 0.70), (0.27, 0.22, 0.20), subdivisions=3), c)


def _claw(s, tip, d, r):
    s._claws.append((tip, d.normalized(), r))


def leg_front(b, L, x, stride):
    """Long, heavy, nearly straight foreleg, slanting a little forward; the hand rests on the backs
    of the curled fingers (knuckle-walking), the big hooked claws folded in, tips toward the wrist."""
    s = L.s
    c = q.colour_of(s, q.COAT)
    lc = q.colour_of(s, q.LEG)
    sx = 1 if x > 0 else -1
    sh = Vector((x * 0.95, SHOULDER.y + 0.02, SHOULDER.z))
    elbow = Vector((x * 1.04, SHOULDER.y + 0.08 + stride * 0.3, 0.68))
    wrist = Vector((x * 0.98, SHOULDER.y - 0.22 + stride, 0.17))
    # shoulder blade and the heavy upper arm (deltoid / triceps), fused into the chest
    b.add(nh.ellipsoid(tuple(sh + Vector((-sx * 0.03, 0.02, 0.10))), (0.12, 0.22, 0.26)), c)
    b.add(nh.ellipsoid(tuple(sh.lerp(elbow, 0.5) + Vector((0, 0.02, 0))), (0.15, 0.19, 0.30)), c)
    b.add(nh.tube([tuple(sh), tuple(elbow)], [0.16, 0.13], sides=14), c)
    # elbow point (olecranon) and the forearm, thick and tapering to the wrist
    b.add(nh.ellipsoid(tuple(elbow + Vector((0, 0.06, 0.02))), (0.09, 0.09, 0.10)), c)
    b.add(nh.tube([tuple(elbow), tuple(elbow.lerp(wrist, 0.45)), tuple(wrist)], [0.12, 0.097, 0.082], sides=14), lc)
    b.add(nh.ellipsoid(tuple(elbow.lerp(wrist, 0.25) + Vector((0, -0.01, 0))), (0.115, 0.125, 0.22)), lc)
    # the hand: a broad pad on the backs of the curled fingers
    hand = wrist + Vector((0, -0.05, -0.08))
    b.add(nh.ellipsoid(tuple(hand), (0.095, 0.12, 0.085)), lc)
    b.add(nh.ellipsoid(tuple(wrist.lerp(hand, 0.5)), (0.085, 0.09, 0.10)), lc)
    for a in (-0.35, 0.0, 0.35):
        k = hand + Vector((sx * a * 0.17 + 0.0, -0.07, -0.02))
        b.add(nh.ellipsoid(tuple(k), (0.035, 0.05, 0.05)), lc)
        # claws curled down and back under the knuckles
        _claw(s, k + Vector((0, -0.02, 0.0)), Vector((sx * a * 0.2, 0.55, -0.35)), 0.11)


def leg_hind(b, L, x, stride):
    """Short, stout hind leg with a massive thigh; the foot semi-plantigrade, three clawed toes."""
    s = L.s
    c = q.colour_of(s, q.COAT)
    lc = q.colour_of(s, q.LEG)
    sx = 1 if x > 0 else -1
    hip = Vector((x * 0.85, HIP.y, HIP.z))
    knee = Vector((x * 1.02, HIP.y - 0.07 + stride * 0.4, 0.42))
    hock = Vector((x * 0.98, HIP.y + 0.05 + stride * 0.7, 0.19))
    foot = Vector((x * 0.98, HIP.y - 0.02 + stride * 0.8, 0.05))
    # thigh and buttock as one heavy mass down to the knee
    b.add(nh.ellipsoid(tuple(hip.lerp(knee, 0.40) + Vector((0, 0.03, 0.02))), (0.18, 0.25, 0.30)), c)
    b.add(nh.tube([tuple(hip), tuple(knee)], [0.17, 0.13], sides=14), c)
    # shank, swelling below the knee, to the heel
    b.add(nh.tube([tuple(knee), tuple(knee.lerp(hock, 0.5)), tuple(hock)], [0.12, 0.10, 0.075], sides=14), lc)
    b.add(nh.ellipsoid(tuple(knee.lerp(hock, 0.35)), (0.10, 0.115, 0.16)), lc)
    b.add(nh.ellipsoid(tuple(hock + Vector((0, 0.03, 0.0))), (0.06, 0.06, 0.07)), lc)   # heel
    # short broad foot to the toes
    b.add(nh.tube([tuple(hock), tuple(foot), tuple(foot + Vector((0, -0.08, -0.01)))], [0.07, 0.075, 0.06], sides=12,
                  scale_xy=(1.25, 0.8)), lc)
    for a in (-0.4, 0.0, 0.4):
        tip = foot + Vector((sx * a * 0.14, -0.11 - 0.02 * (1 - abs(a)), -0.015))
        b.add(nh.ellipsoid(tuple(tip + Vector((0, 0.03, 0.01))), (0.03, 0.045, 0.03)), lc)
        _claw(s, tip, Vector((sx * a * 0.3, -1.0, -0.35)), 0.075)


SPEC = q.Spec(
    name="AnisodonGrande",
    leg_f=0.62, leg_h=0.42, length=0.92, girth=(0.33, 0.42),
    leg_r=(0.11, 0.12), leg_taper=0.6, foot="knuckle", stride=0.13,
    neck_len=0.40, neck_angle=42, neck_r=(0.21, 0.14),
    head_len=0.48, head_r=(0.11, 0.15), snout_r=(0.068, 0.092), head_pitch=40, jaw=1.3,
    eye_t=0.30, eye_u=0.40, eye_r=0.022,
    ears="point", ear_size=0.12, lips=0.0,
    tail_len=0.08, tail_r=0.035, tail_droop=0.9,
    coat=(0.45, 0.36, 0.25), dark=(0.27, 0.21, 0.15), pale=(0.68, 0.61, 0.49), skin=(0.36, 0.29, 0.22),
    mane=0.05, mane_col=(0.20, 0.15, 0.11), shag=0.005, voxel=0.024, max_tris=6800,
    countershade=0.55,
)

if __name__ == "__main__":
    # this script's own trunk, legs and layout (the shared module stays unchanged on disk)
    q.Layout = Layout
    q.torso = torso
    q.leg_front = leg_front
    q.leg_hind = leg_hind
    q.main(SPEC)
