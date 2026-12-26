"""
Procedural Pteropus vampyrus (large flying fox, living, Southeast Asia) in flight,
wings spread, for map colonies. Built with nh_pal_bat.py.

The bat with the longest wingspan alive, up to 1.5 m, weighing up to 1.1 kg: a
fox-faced fruit bat with a long pointed muzzle, large forward-facing eyes and no
tail. Unlike every other bat here it cannot echolocate, finding ripening fruit and
flowers by sight and smell instead. Fur: dark brown body, black wing membranes.
Faces -Y, pivot at the body centre (Swarm).

Usage:
  blender --background --python tools/blender/pteropus_vampyrus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/PteropusVampyrus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_pal_bat as bat  # noqa: E402
import nh_face_post as fp  # noqa: E402

SPEC = bat.Spec(
    name="PteropusVampyrus",
    span=1.9, chord=0.60, body=(0.12, 0.30, 0.12), head_r=0.095, snout=0.095, ear=0.055,
    tail=0.012, tail_membrane=0.0, index_claw=False, voxel=0.016,
    fur=(0.14, 0.11, 0.09), belly=(0.20, 0.16, 0.13), membrane=(0.05, 0.04, 0.04), bone=(0.08, 0.06, 0.05),
)


def build():
    obj = bat.build(SPEC)
    return obj


# Face (nh_face_post): a fox-like head (large flying foxes are commonly called "flying foxes"
# for their muzzle), with big round forward eyes (no echolocation: it relies on vision), a long
# pointed naked muzzle with a dog-like nose pad, and simple upright ears (no nose leaf, no tragus).
FACE = dict(
    drop=[((0.057, -0.345, 0.022), 0.03)],
    eye=dict(at=(0.055, -0.360, 0.040), out=(1, -0.5, 0.4), r=0.018, sink=0.3, lid=0.1, brow=0.15, bulge=0.3,
             iris=(0.28, 0.14, 0.04), skin=SPEC.fur),
    sculpt=[((0.0, -0.395, 0.030), (0.045, 0.075, 0.032), 0.006, (0, 0, 1)),
            ((0.045, -0.390, -0.005), (0.03, 0.05, 0.035), 0.005, (1, 0, 0))],
    nostrils=dict(at=(0.012, -0.468, -0.010), out=(0.6, -1, 0.1), r=0.007, depth=0.75),
    lip=dict(path=[(-0.470, -0.028), (-0.440, -0.038), (-0.400, -0.044), (-0.360, -0.040)],
             width=0.004, depth=0.003, x_min=0.006, col=(0.08, 0.06, 0.05)),
    paint=[((0.0, -0.465, -0.012), (0.026, 0.020, 0.020), (0.07, 0.055, 0.05))],
    ears=[dict(base=(0.055, -0.270, 0.075), up=(0.3, 0.1, 1), open=(1, -0.5, 0.0), length=0.052, width=0.026,
               cup=0.35, shape="round", coat=(0.10, 0.08, 0.07), inner=(0.14, 0.11, 0.09))],
)
fp.hook(FACE)

if __name__ == "__main__":
    nh.run(build, SPEC.name, background=(0.10, 0.14, 0.20), views=((0, 70), (35, 25), (180, 40)))
