"""
Procedural Heterodontosaurus tucki (Early Jurassic, upper Elliot and Clarens
Formations, South Africa) for map colonies.

A small, fast ornithischian about 1.2 m long with three kinds of teeth: a horny beak at
the front, a pair of long, curved canine-like tusks in each jaw, and chisel-like cheek
teeth for chopping tough plants. Long legs, strong five-fingered grasping hands with big
claws, a long tail, and (as in its relative Tianyulong) a crest of long bristles along
the back and tail. Painted chestnut-brown with pale bars across the back, a dark mask
and a cream belly; the bristles dark (colour unknown). Built with nh_jur_theropod.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/heterodontosaurus_tucki.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Heterodontosaurus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_jur_kit as kit  # noqa: E402
import nh_jur_theropod as th  # noqa: E402
from mathutils import Vector  # noqa: E402

BEAK = (0.18, 0.15, 0.12)
TUSK = (0.78, 0.68, 0.48)          # caniniform tusks: ivory (IVORY_ALPHA), cream root ...
TUSK_TIP = (0.95, 0.92, 0.84)      # ... clean pale tip
BRISTLE = (0.16, 0.10, 0.07)


def extras(ctx):
    sp = ctx.spine
    crisp = []
    # a crest of long filaments along the back and the top of the tail
    for i in range(34):
        s = 0.12 + 0.62 * i / 33
        p, up = sp.top(s, inset=0.1)
        ln = 0.10 + 0.09 * (1 - abs(s - 0.55) * 2.2)
        for dx in (-0.018, 0.018):
            b = p + Vector((dx, 0, 0))
            crisp.append((kit.cone(b, b + (up + Vector((dx * 8, 0.6, 0))).normalized() * ln, 0.006, sides=3), BRISTLE))
    return [], crisp


def details(mb, ctx):
    sp = ctx.spec
    top, bot, w = ctx.head_row(0.95)
    mb.add(nh.ellipsoid(ctx.head(0.97, z=(top + bot) * 0.5), (w * 0.95, sp.head_len * 0.08, (top - bot) * 0.55),
                        subdivisions=2), BEAK)
    mb.add(nh.ellipsoid(ctx.head(0.93, z=bot - sp.jaw_h * 0.7), (w * 0.7, sp.head_len * 0.07, sp.jaw_h * 0.4),
                        subdivisions=2), BEAK)
    # the tusks: a big lower canine rising in front of the upper one, and an upper one
    for sx in (1, -1):
        top, bot, w = ctx.head_row(0.78)
        b = ctx.head(0.8, x=sx * w * 0.9, z=-0.034)
        tip = b + ctx.head_dir((sx * 0.007, -0.01, 0.09))
        kit.teeth(mb, [(b, tip, 0.016)], nh.horn_gradient(b, tip, TUSK, TUSK_TIP), alpha=nh.IVORY_ALPHA)
        b = ctx.head(0.74, x=sx * w * 0.92, z=0.008)
        tip = b + ctx.head_dir((sx * 0.005, 0.007, -0.065))
        kit.teeth(mb, [(b, tip, 0.014)], nh.horn_gradient(b, tip, TUSK, TUSK_TIP), alpha=nh.IVORY_ALPHA)


def mask(co, n, c):
    return nh.lerp(c, (0.16, 0.10, 0.07), 0.35 * nh.smoothstep(-1.1, -1.25, co.y) * nh.smoothstep(-0.4, 0.3, n.z))


SPEC = th.Spec(
    name="Heterodontosaurus",
    paint=kit.paint(back=(0.36, 0.20, 0.11), flank=(0.56, 0.36, 0.20), belly=(0.90, 0.84, 0.70),
                    stripe=(0.85, 0.76, 0.58), freq=17.0, y_range=(-0.7, 2.1), stripe_amt=0.55, extra=mask),
    # hip height = 1 (~0.31 m: femur 11.2 + tibia 14.5 + metatarsus 7.5 cm, flexed); length 1.18 m
    # = ~3.3 hip heights (skeletal: hip ~0.3 of length) (skull ~0.1, tail ~0.55 of the length); neck carried low, head about
    # level with the back
    body_len=0.72, body_hw=0.15, body_hh=0.2, tail_len=1.85, tail_lift=0.08,
    neck_len=0.42, neck_angle=22, neck_r=0.072, head_len=0.34, head_h=0.17, head_w=0.10, snout_taper=0.62,
    head_pitch=-10, jaw_h=0.055, jaw_open=3, teeth=0, tooth_len=0.016,
    thigh_r=0.14, shin_r=0.062, meta_r=0.036, toe_len=0.22, stride=0.17,
    arm_len=0.5, arm_r=0.045, fingers=5, finger_len=0.13,
    eye_r=0.028, voxel=0.013, max_tris=11000, extras=extras, detail=details,
)

if __name__ == "__main__":
    nh.run(lambda: th.build(SPEC), "Heterodontosaurus", **th.PREVIEW)
