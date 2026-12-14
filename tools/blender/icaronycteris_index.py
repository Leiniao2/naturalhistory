"""
Procedural Icaronycteris index (early Eocene, ~52 Ma, Green River Formation,
Wyoming) in flight, wings spread, for map colonies. Built with nh_pal_bat.py.

One of the oldest well-preserved bats, about 14 cm long with a 37 cm wingspan.
It already flew and probably echolocated much like living insect-eating bats, but
it kept a claw on its index finger as well as the thumb, had relatively short,
broad wings and a long tail free of the hind legs (no full tail membrane). Moth scales
have been found in its gut. Fur: brown (unknown).
Faces -Y, pivot at the body centre (Swarm).

Usage:
  blender --background --python tools/blender/icaronycteris_index.py -- [--render out.png]

Output: Assets/Resources/Models/Species/IcaronycterisIndex.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_pal_bat as bat  # noqa: E402
import nh_face_post as fp  # noqa: E402

SPEC = bat.Spec(
    name="IcaronycterisIndex",
    span=1.3, chord=0.4, body=(0.07, 0.17, 0.065), head_r=0.06, snout=0.05, ear=0.0005,
    tail=0.50, tail_membrane=0.15, index_claw=True,
    fur=(0.40, 0.31, 0.22), belly=(0.58, 0.49, 0.37), membrane=(0.24, 0.19, 0.15), bone=(0.16, 0.12, 0.10),
)

# Face (2026-12 face rework, nh_face_post), model units (head centre y -0.2). Myotis-like (living
# vespertilionid look-alike; the fossils show a simple-nosed bat without a nose leaf): small dark
# eyes set in fur under a low brow, a short pointed muzzle with a bare dark nose and side
# nostrils, puffy lip glands, a wide mouth line, and tall oval cupped ears with a pointed tragus,
# set on the sides of the head. The builder's cone ears are shrunk away (ear=0.0005).
FACE = dict(
    drop=[((0.039 if -0.2 > -0.195 else 0.036, -0.2390, 0.026), 0.02)],
    eye=dict(at=(0.035, -0.2450, 0.03), out=(1, -0.6, 0.35), r=0.0085, sink=0.4, lid=0.15, brow=0.3, bulge=0.15,
             iris=(0.03, 0.02, 0.02), skin=(0.40, 0.31, 0.22)),
    sculpt=[((0.0, -0.2650, 0.028), (0.03, 0.035, 0.022), 0.008, (0, 0, 1)),   # fill the stop: muzzle runs into the brow
            ((0.03, -0.2600, 0.005), (0.02, 0.03, 0.025), 0.006, (1, 0, 0)),   # full cheeks
            ((0.024, -0.2900, -0.006), (0.015, 0.03, 0.015), 0.004, (1, 0, 0))],   # lip glands
    nostrils=dict(at=(0.008, -0.3280, 0.004), out=(0.6, -1, 0.2), r=0.004, depth=0.8),
    lip=dict(path=[(-0.3300, -0.006), (-0.3100, -0.012), (-0.2800, -0.016), (-0.2500, -0.015)],
             width=0.0025, depth=0.0018, x_min=0.005, col=(0.16, 0.11, 0.09)),
    paint=[((0.0, -0.3270, 0.0), (0.018, 0.013, 0.016), (0.16, 0.12, 0.10))],
    ears=[dict(base=(0.036, -0.2120, 0.045), up=(0.35, 0.35, 1), open=(1, -0.8, 0.0), length=0.075, width=0.030,
               cup=0.55, shape="round", coat=(0.24, 0.19, 0.15), inner=(0.30, 0.22, 0.19)),
          dict(base=(0.04, -0.2220, 0.048), up=(0.3, 0.1, 1), open=(1, -0.8, 0.0), length=0.022, width=0.006,
               cup=0.3, shape="point", coat=(0.24, 0.19, 0.15), inner=(0.24, 0.19, 0.15))],   # tragus
)
fp.hook(FACE)

if __name__ == "__main__":
    bat.main(SPEC)
