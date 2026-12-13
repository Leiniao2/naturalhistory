"""
Procedural Lesothosaurus diagnosticus (Early Jurassic, ~200-190 Ma, upper Elliot
Formation, Lesotho and South Africa) for map colonies.

One of the earliest and most basal ornithischians, the beaked, plant-eating dinosaurs:
a small, lightly built biped about 1 m long, running on long, slender legs with short
arms and a long, stiff tail. The small, short head has big eyes, a horny beak at the
tip of the snout and a row of small leaf-shaped teeth for slicing plants. Painted
olive-brown with a darker back and tail bands and a pale belly (colour unknown).
Built with nh_jur_theropod (the biped body plan is the same). Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/lesothosaurus_diagnosticus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Lesothosaurus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_jur_kit as kit  # noqa: E402
import nh_jur_theropod as th  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

BEAK = (0.22, 0.20, 0.16)
TOOTH = (0.86, 0.84, 0.74)


def markings(co, n, c):
    m = noise.noise((co.x * 24.0, co.y * 60.0, co.z * 24.0))
    return tuple(v * (1.0 + 0.1 * m) for v in c)


def beak(mb, ctx):
    # horny beak capping the tip of the snout, and the small predentary bone below it
    sp = ctx.spec
    top, bot, w = ctx.head_row(0.95)
    mb.add(nh.ellipsoid(ctx.head(0.97, z=(top + bot) * 0.5), (w * 0.95, sp.head_len * 0.08, (top - bot) * 0.55),
                        subdivisions=2), BEAK)
    mb.add(nh.ellipsoid(ctx.head(0.93, z=bot - sp.jaw_h * 0.7), (w * 0.7, sp.head_len * 0.07, sp.jaw_h * 0.4),
                        subdivisions=2), BEAK)


SPEC = th.Spec(
    name="Lesothosaurus",
    paint=kit.paint(back=(0.30, 0.30, 0.18), flank=(0.52, 0.48, 0.30), belly=(0.86, 0.82, 0.66),
                    stripe=(0.20, 0.18, 0.10), freq=22.0, y_range=(0.3, 2.0), extra=markings),
    # hip height = 1 (~0.29 m: femur ~10.5, tibia ~13, metatarsus ~7 cm, flexed); length 1 m
    # = ~3.4 hip heights; skull ~0.1 of the length, tail ~0.55; neck carried low and level-ish,
    # head about at back height; short arms (~40% of the leg)
    body_len=0.74, body_hw=0.15, body_hh=0.23, tail_len=1.95, tail_lift=0.06,
    neck_len=0.38, neck_angle=24, neck_r=0.066, head_len=0.29, head_h=0.175, head_w=0.095, snout_taper=0.72,
    head_pitch=-8, jaw_h=0.045, jaw_open=4, teeth=7, tooth_len=0.006, tooth_color=TOOTH,
    thigh_r=0.13, shin_r=0.056, meta_r=0.034, toe_len=0.19, stride=0.17,
    arm_len=0.45, arm_r=0.036, fingers=5, finger_len=0.07,
    eye_r=0.036, voxel=0.012, max_tris=11000, detail=beak,
)

if __name__ == "__main__":
    nh.run(lambda: th.build(SPEC), "Lesothosaurus", **th.PREVIEW)
