"""
Procedural Rhinolophus ferrumequinum (greater horseshoe bat, living, Europe,
North Africa and Asia) in flight, wings spread, for map colonies. Built with
nh_pal_bat.py.

A small cave-roosting insect hunter, about 6-7 cm long with a wingspan of up to
40 cm. Its horseshoe-shaped nose leaf (modelled as a raised pad on the muzzle)
focuses an ultrasonic call beamed through the nostrils, and its very large,
pointed ears pick up the echo. Fur: reddish-grey-brown, paler belly.
Faces -Y, pivot at the body centre (Swarm).

Usage:
  blender --background --python tools/blender/rhinolophus_ferrumequinum.py -- [--render out.png]

Output: Assets/Resources/Models/Species/RhinolophusFerrumequinum.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_pal_bat as bat  # noqa: E402
import nh_face_post as fp  # noqa: E402

SPEC = bat.Spec(
    name="RhinolophusFerrumequinum",
    span=0.95, chord=0.44, body=(0.062, 0.145, 0.058), head_r=0.05, snout=0.03, ear=0.085,
    tail=0.34, tail_membrane=0.9, index_claw=False,
    fur=(0.42, 0.30, 0.22), belly=(0.62, 0.52, 0.42), membrane=(0.20, 0.16, 0.13), bone=(0.14, 0.10, 0.08),
)


def build():
    return bat.build(SPEC)


# Face (nh_face_post): the horseshoe bat's trademark is its noseleaf - a fleshy, horseshoe-shaped
# lower pad wrapped around the nostrils plus a pointed upper spike (the "lancet") above - modelled
# here as raised sculpt pads on the short, nearly flat muzzle, with tiny eyes (nose leaf bats see
# poorly) sunk almost out of sight, and tall, wide, unadorned ears (no tragus: horseshoe bats fold
# their ears instead) that funnel the echo of its calls.
FACE = dict(
    drop=[((0.032, -0.183, 0.022), 0.015)],
    eye=dict(at=(0.028, -0.192, 0.026), out=(1, -0.4, 0.4), r=0.004, sink=0.3, lid=0.3, brow=0.1,
             iris=(0.02, 0.015, 0.012), skin=(0.42, 0.30, 0.22)),
    sculpt=[((0.0, -0.205, 0.010), (0.024, 0.026, 0.012), 0.009, (0, 0, 1)),   # horseshoe lower noseleaf pad
            ((0.0, -0.213, 0.026), (0.010, 0.014, 0.014), 0.007, (0, 0, 1)),  # pointed lancet above it
            ((0.026, -0.198, -0.002), (0.016, 0.022, 0.018), 0.005, (1, 0, 0))],  # full cheeks
    nostrils=dict(at=(0.006, -0.218, 0.006), out=(0.6, -1, 0.1), r=0.0028, depth=0.6),
    lip=dict(path=[(-0.2130, -0.012), (-0.2000, -0.016), (-0.1850, -0.018), (-0.1700, -0.016)],
             width=0.0018, depth=0.0014, x_min=0.003, col=(0.20, 0.14, 0.11)),
    paint=[((0.0, -0.207, 0.008), (0.020, 0.016, 0.014), (0.30, 0.22, 0.17))],
    ears=[dict(base=(0.030, -0.148, 0.038), up=(0.3, 0.2, 1), open=(1, -0.6, 0.0), length=0.075, width=0.036,
               cup=0.35, shape="point", coat=(0.38, 0.27, 0.20), inner=(0.44, 0.34, 0.27))],
)
fp.hook(FACE)

if __name__ == "__main__":
    nh.run(build, SPEC.name, background=(0.10, 0.14, 0.20), views=((0, 70), (35, 25), (180, 40)))
