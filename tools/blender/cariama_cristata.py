"""
Procedural Cariama cristata (living, open grasslands of central South America)
for map colonies: the red-legged seriema, a long-legged ground bird about 90 cm
long, the closest living relative of the extinct terror birds.

A slim, long-necked, long-legged runner with a short, lightly hooked grey bill,
bright red-orange legs, grey-brown plumage with a paler breast, and the
species' signature: a small tuft of stiff bristly feathers fanning forward
over the base of the bill. Built with nh_neo_bigbird.py plus a crest added in
post. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/cariama_cristata.py -- [--render out.png]

Output: Assets/Resources/Models/Species/CariamaCristata.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402

import nh_birds_raptors_kit as kit  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_neo_bigbird as bb  # noqa: E402

FEATHER = (0.56, 0.50, 0.40)
DARK = (0.34, 0.29, 0.22)
PALE = (0.82, 0.78, 0.68)
LEGS = (0.80, 0.30, 0.14)
BEAK = (0.52, 0.48, 0.40)

SPEC = bb.Spec(
    name="CariamaCristata",
    hip=0.56, body=(0.135, 0.30, 0.15), body_tilt=10,
    leg_r=0.028,
    neck=((0, -0.19, 0.11), (0, -0.26, 0.26), (0, -0.25, 0.40)), neck_r=(0.065, 0.048, 0.042),
    head_r=0.065, beak_len=0.085, beak_h=0.05, hook=0.6,
    wing=0.22, tail=0.26,
    feather=FEATHER, dark=DARK, pale=PALE, head_col=None, beak_col=BEAK, leg_col=LEGS,
    stride=0.26, shag=0.012, voxel=0.0075, max_tris=8000, eye_col=(0.85, 0.65, 0.15),
)


def build():
    s = SPEC
    obj = bb.build(s)
    C, hc, ax = kit.walker_frame(obj, s)

    def parts(mb):
        # the forward-fanning crest tuft at the base of the bill
        for k in range(6):
            sx = (k - 2.5) / 2.5
            base = hc + Vector((sx * s.head_r * 0.35, -s.head_r * 0.65, s.head_r * 0.20))
            tip = base + Vector((sx * 0.012, -0.045 - 0.01 * abs(sx), 0.018))
            mb.add(nh.tube([tuple(base), tuple(tip)], [0.008, 0.0], sides=6, scale_xy=(1.0, 0.4)),
                   nh.lerp(DARK, FEATHER, 0.4))
    kit.add_parts(obj, parts)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, SPEC.name, ground=(0.45, 0.42, 0.30), views=((35, 15), (-90, 5), (0, 5)))
