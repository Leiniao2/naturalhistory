"""
Procedural Desmostylus hesperus (Early to Late Miocene of the North Pacific
coasts) for map colonies: a desmostylian, an extinct order of amphibious
marine mammals.

A hippo-sized, barrel-bodied quadruped (Keton adult ~2.75 m long, ~1.05 m
high, ~1.3 t) with short, massive limbs held semi-sprawled (elbows and knees
turned out), broad four-toed hands and feet, a short neck, a long, deep head
ending in a broad, fleshy, squared muzzle with procumbent tusks in both jaws
(upper canines/incisors and lower incisors), and a short tail. Its columnar
"bundle-of-pillars" molars give the genus its name. Dark grey-brown skin.

Built with nh_neo_quad.py; the semi-sprawled legs and the broad muzzle are
species-specific parts defined here (the builder's own legs are straight
pillars under the body). Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/desmostylus_hesperus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/DesmostylusHesperus.fbx
"""

import sys
from pathlib import Path

from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_neo_quad as q  # noqa: E402


def _leg_front(b, L, x, stride):
    """Semi-sprawled foreleg: heavy upper arm angled out to an elbow beside the ribs, stout
    forearm down to a broad, flat, four-toed hand set a little outside the shoulder."""
    s = L.s
    sx = 1 if x > 0 else -1
    gy, gz = s.girth
    r = s.leg_r[0]
    col = q.colour_of(s, q.COAT)
    ys, zt = L.ys, s.leg_f
    sh = Vector((sx * gy * 0.62, ys + 0.02, zt + gz * 0.45))
    elbow = Vector((sx * gy * 0.98, ys + r * 0.9, zt * 0.8))
    wrist = Vector((sx * gy * 0.9, ys + stride * 0.6 - r * 0.2, r * 0.75))
    b.add(nh.ellipsoid(tuple(sh.lerp(elbow, 0.45)), (r * 1.45, r * 1.7, (sh - elbow).length * 0.65)), col)
    b.add(nh.tube([tuple(sh), tuple(elbow), tuple(wrist)], [r * 1.35, r * 1.1, r * 0.82], sides=14), col)
    b.add(nh.ellipsoid(tuple(elbow.lerp(wrist, 0.35)), (r * 1.05, r * 1.1, (elbow - wrist).length * 0.45)), col)
    _hand(b, s, wrist, r * 0.85, sx, front=True)


def _leg_hind(b, L, x, stride):
    """Hind leg: big thigh, knee turned out, short shank to a broad plantigrade foot."""
    s = L.s
    sx = 1 if x > 0 else -1
    gy, gz = s.girth
    r = s.leg_r[1]
    col = q.colour_of(s, q.COAT)
    yh, zt = L.yh, s.leg_h
    hip = Vector((sx * gy * 0.6, yh - 0.02, zt + gz * 0.4))
    knee = Vector((sx * gy * 0.92, yh - r * 1.2, zt * 0.62))
    ankle = Vector((sx * gy * 0.82, yh + stride * 0.6 + r * 0.3, r * 0.8))
    b.add(nh.ellipsoid(tuple(hip.lerp(knee, 0.4) + Vector((0, r * 0.3, 0))), (r * 1.5, r * 1.9, (hip - knee).length * 0.75)),
          col)
    b.add(nh.tube([tuple(hip), tuple(knee), tuple(ankle)], [r * 1.35, r * 1.05, r * 0.8], sides=14), col)
    b.add(nh.ellipsoid(tuple(knee.lerp(ankle, 0.35)), (r * 1.0, r * 1.1, (knee - ankle).length * 0.45)), col)
    _hand(b, s, ankle, r * 0.85, sx, front=False)


def _hand(b, s, wrist, r, sx, front):
    """Broad, flat hand/foot pointing forward and a little out, four short toes with blunt nails."""
    col = q.colour_of(s, q.LEG)
    fr = r * s.foot_r
    c = wrist + Vector((sx * fr * 0.15, -fr * 0.75, -wrist.z + fr * 0.38))
    b.add(nh.tube([tuple(wrist), tuple(c + Vector((0, 0, fr * 0.1)))], [r, fr * 0.8], sides=12), col)
    b.add(nh.ellipsoid(tuple(c), (fr * 1.05, fr * 1.15, fr * 0.42)), col)
    for a in (-0.55, -0.18, 0.18, 0.55):
        ax = a + sx * 0.12
        toe = c + Vector((ax * fr * 1.6, -fr * 1.0, -fr * 0.12))
        b.add(nh.ellipsoid(tuple(toe), (fr * 0.3, fr * 0.42, fr * 0.24)), col)
        tip = toe + Vector((ax * fr * 0.15, -fr * 0.35, -fr * 0.05))
        s._claws.append((tip, Vector((ax * 0.4, -1, -0.35)).normalized(), fr * 0.32))


def _muzzle(b, L):
    """Broad, squared, fleshy muzzle over the flared rostrum, and the long, deep, downturned
    chin of the mandibular symphysis that carries the lower tusks."""
    s = L.s
    c = q.colour_of(s, q.COAT)
    sk = q.colour_of(s, q.SKIN)
    HL = s.head_len
    sr = s.snout_r
    # flared upper lip pads either side of the rostrum tip (hippo / tapir-like square muzzle)
    for sx in (-1, 1):
        b.add(nh.ellipsoid(L.h(0.94, sx * sr[0] / HL * 0.6, -0.005), (sr[0] * 0.6, sr[1] * 0.95, sr[1] * 0.8)), sk)
    b.add(nh.ellipsoid(L.h(0.80, 0, -0.01), (sr[0] * 0.95, HL * 0.16, sr[1] * 0.95)), c)
    # deep mandible and chin
    b.add(nh.ellipsoid(L.h(0.36, 0, -s.head_r[1] / HL * 0.7), (s.head_r[0] * 0.75, HL * 0.24, s.head_r[1] * 0.5)), c)
    b.add(nh.ellipsoid(L.h(0.84, 0, -sr[1] / HL * 0.95), (sr[0] * 0.85, HL * 0.15, sr[1] * 0.55)), sk)
    # barrel: the trunk is widest at mid-belly and narrows to the chest and rump (egg-shaped from above)
    gy, gz = s.girth
    b.add(nh.ellipsoid((0, s.length * 0.05, L.axis_z(0) - gz * 0.05), (0.40, s.length * 0.40, gz * 1.02),
                       subdivisions=3), c)
    # zygomatic arches / cheeks: the skull is wide behind the eyes
    for sx in (-1, 1):
        b.add(nh.ellipsoid(L.h(0.30, sx * s.head_r[0] / HL * 0.85, -0.02), (s.head_r[0] * 0.42, HL * 0.17, s.head_r[1] * 0.42)),
              c)


q.leg_front = _leg_front
q.leg_hind = _leg_hind

SPEC = q.Spec(
    name="DesmostylusHesperus",
    leg_f=0.27, leg_h=0.29, length=1.18, girth=(0.30, 0.31), belly=1.3,
    leg_r=(0.095, 0.10), leg_taper=0.8, foot="plantigrade", foot_r=1.7, stride=0.12,
    neck_len=0.12, neck_angle=8, neck_r=(0.24, 0.19),
    head_len=0.60, head_r=(0.165, 0.165), snout_r=(0.13, 0.10), head_pitch=12, jaw=1.0,
    eye_t=0.30, eye_u=0.45, eye_r=0.018,
    ears="round", ear_size=0.045,
    lips=0.0,
    tail_len=0.16, tail_r=0.045, tail_droop=0.75,
    tusks=[dict(t=0.97, s=sx * 0.075, u=-0.10, dir=(sx * 0.12, -1, -0.45), len=0.12, r=0.022, tip=0.008)
           for sx in (-1, 1)]
         + [dict(t=0.94, s=sx * 0.05, u=-0.24, dir=(sx * 0.10, -1, 0.05), len=0.12, r=0.02, tip=0.008)
            for sx in (-1, 1)],
    coat=(0.33, 0.30, 0.27), dark=(0.22, 0.20, 0.18), pale=(0.50, 0.46, 0.42), skin=(0.36, 0.31, 0.29),
    countershade=0.35,
    voxel=0.019, max_tris=4300,
    extra=_muzzle,
)

if __name__ == "__main__":
    q.main(SPEC)
