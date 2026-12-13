"""
Procedural Samotherium boissieri (Late Miocene of Samos, Greece) for map
colonies: a giraffid with a neck intermediate between the okapi and giraffe.

Long legs, a moderately long, slanting neck, a long head with a pair of long,
backward-sweeping ossicones above the eyes. Reddish-brown coat with a pale
belly and pale lower legs barred with brown (an okapi-like reconstruction
choice). Built with nh_neo_quad.py, with species-local giraffid legs (see
leg_front / leg_hind below). Dossier: tools/dossiers/animals/samotherium_boissieri.md.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/samotherium_boissieri.py -- [--render out.png]

Output: Assets/Resources/Models/Species/SamotheriumBoissieri.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_neo_quad as q  # noqa: E402
import nh_model as nh  # noqa: E402
from mathutils import Vector  # noqa: E402


# Giraffid legs (species-local replacement for the builder's generic ungulate legs): the muscle
# stays high on the body - the elbow and stifle sit at the belly line - and below them the
# forearm / gaskin taper into very long, slim cannons, the knee and hock about half-way down
# (okapi and giraffe skeletons; Samotherium metapodials are long, Rios et al. 2017).
def leg_front(b, L, x, stride):
    s = L.s
    r, zt, ys, gz = s.leg_r[0], s.leg_f, L.ys, s.girth[1]
    col = q.colour_of(s, q.COAT)
    top = Vector((x * 0.7, ys - r * 0.2, zt + gz * 0.55))
    elbow = Vector((x * 0.98, ys + r * 0.7, zt * 0.97))
    knee = Vector((x, ys + stride * 0.5, zt * 0.50))
    foot = Vector((x, ys + stride, 0.0))
    # one continuous limb: the shoulder and upper arm rise out of the chest, the forearm swells just
    # below the elbow and tapers to a slim knee (no separate joint balls)
    b.add(nh.tube([tuple(top), tuple(top.lerp(elbow, 0.55)), tuple(elbow), tuple(elbow.lerp(knee, 0.3)),
                   tuple(elbow.lerp(knee, 0.7)), tuple(knee)],
                  [r * 1.55, r * 1.45, r * 1.15, r * 0.95, r * 0.72, r * 0.6], sides=14), col)
    q.feet(b, L, knee, foot, r * 0.55, front=True)


def leg_hind(b, L, x, stride):
    s = L.s
    r, zt, yh, gz = s.leg_r[1], s.leg_h, L.yh, s.girth[1]
    col = q.colour_of(s, q.COAT)
    top = Vector((x * 0.6, yh + r * 0.2, zt + gz * 0.6))
    stifle = Vector((x * 1.0, yh - r * 0.9, zt * 0.98))
    hock = Vector((x, yh + r * 1.2 + stride * 0.5, zt * 0.52))
    foot = Vector((x, yh + stride * 0.7, 0.0))
    # thigh and buttock flowing down to the flank fold, then a slim gaskin slanting back to the hock
    b.add(nh.tube([tuple(top), tuple(top.lerp(stifle, 0.55) + Vector((0, r * 0.5, 0))), tuple(stifle + Vector((0, r * 0.6, 0))),
                   tuple(stifle.lerp(hock, 0.35) + Vector((0, r * 0.3, 0))), tuple(stifle.lerp(hock, 0.75)), tuple(hock)],
                  [r * 1.45, r * 1.5, r * 1.2, r * 0.9, r * 0.7, r * 0.6], sides=14), col)
    # rounded haunch over the top of the thigh, so no tube end shows above it
    b.add(nh.ellipsoid(tuple(top.lerp(stifle, 0.3) + Vector((x * 0.15, r * 0.4, 0))), (r * 1.3, r * 1.9, r * 2.6)), col)
    b.add(nh.ellipsoid(tuple(hock + Vector((0, r * 0.3, 0))), (r * 0.5, r * 0.7, r * 0.7)), col)   # point of hock
    q.feet(b, L, hock, foot, r * 0.55, front=False)


q.leg_front = leg_front
q.leg_hind = leg_hind

SPEC = q.Spec(
    name="SamotheriumBoissieri",
    leg_f=0.90, leg_h=0.74, length=0.95, girth=(0.22, 0.27), hump=0.22, hump_y=-0.40,
    leg_r=(0.074, 0.080), leg_taper=0.5, foot="hoof", stride=0.13,
    neck_len=0.62, neck_angle=52, neck_r=(0.17, 0.09),
    head_len=0.44, head_r=(0.09, 0.10), snout_r=(0.06, 0.065), head_pitch=30,
    ears="point", ear_size=0.12,
    tail_len=0.42, tail_r=0.025, tail_tuft=0.04, tail_droop=0.95,
    # long, simple, widely spaced ossicones rising straight from above the orbits, up and back
    horns=[dict(material="bone", t=0.33, s=sx * 0.075, u=0.28, len=0.30, r=0.031, dir=(sx * 0.30, 0.6, 0.8),
                bend=(0, 0.15, -0.05), tip=0.014, knob=0.016,
                color=(0.46, 0.30, 0.19), tip_color=(0.22, 0.15, 0.10)) for sx in (-1, 1)],
    coat=(0.55, 0.33, 0.20), dark=(0.33, 0.19, 0.11), pale=(0.85, 0.78, 0.66),
    pattern=q.combine(q.lower_legs((0.86, 0.80, 0.70), z1=0.5, amount=0.85),
                      q.leg_bands((0.35, 0.22, 0.14), freq=26, amount=0.6, z1=0.5)),
    shag=0.0, voxel=0.017, max_tris=6500,
)

if __name__ == "__main__":
    q.main(SPEC)
