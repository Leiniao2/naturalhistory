"""
Procedural Compsognathus longipes (Late Jurassic Solnhofen theropod) for map colonies.

A turkey-sized, very lightly built predator: small, long and low skull with tiny teeth,
big eyes, long slender neck, long legs with a long shin and foot, short two-fingered arms
and a very long, thin tail making up more than half its length. Painted with a soft
fuzzy coat (protofeathers as in its relatives): warm rufous-brown back with darker tail
bands, a pale throat and belly, and a dark mask through the eye. Built with
nh_jur_theropod. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/compsognathus_longipes.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Compsognathus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_jur_kit as kit  # noqa: E402
import nh_jur_theropod as th  # noqa: E402
from mathutils import noise  # noqa: E402

MASK = (0.14, 0.10, 0.08)


def markings(co, n, c):
    # dark mask band along the side of the head
    if co.y < -1.35 and co.z > 1.18 and abs(n.x) > 0.4:
        c = nh.lerp(c, MASK, 0.6)
    # fluffy streaks
    m = noise.noise((co.x * 30.0, co.y * 90.0, co.z * 30.0))
    return tuple(v * (1.0 + 0.12 * m) for v in c)


SPEC = th.Spec(
    name="Compsognathus",
    paint=kit.paint(back=(0.40, 0.22, 0.12), flank=(0.62, 0.40, 0.22), belly=(0.92, 0.86, 0.74),
                    stripe=(0.18, 0.10, 0.06), freq=22.0, y_range=(0.4, 2.8), extra=markings),
    # hip height = 1 (20 cm in the 0.7-0.89 m Munich specimen, 29 cm in the 1.25-1.4 m French one):
    # length ~4.1 hip heights; skull ~0.09 of the length (Hartman skeletal) = 0.38 H, long low neck, head about level with the back,
    # tail over half the length
    body_len=0.7, body_hw=0.14, body_hh=0.19, tail_len=2.5, tail_lift=0.06,
    neck_len=0.6, neck_angle=24, neck_r=0.06, head_len=0.38, head_h=0.14, head_w=0.08, snout_taper=0.6,
    head_pitch=-6, jaw_h=0.05, jaw_open=6, teeth=10, tooth_len=0.016,
    thigh_r=0.13, shin_r=0.058, meta_r=0.034, toe_len=0.2, stride=0.16,
    arm_len=0.34, arm_r=0.035, fingers=2, finger_len=0.09,
    eye_r=0.032, voxel=0.013, max_tris=10000,
)

if __name__ == "__main__":
    nh.run(lambda: th.build(SPEC), "Compsognathus", **th.PREVIEW)
