"""
Procedural Palaeochiropteryx tupaiodon (middle Eocene, ~47 Ma, Messel pit,
Germany) in flight, wings spread, for map colonies. Built with nh_pal_bat.py.

A small bat with a wingspan of about 30 cm, among the commonest fossils at
Messel, where whole skeletons with wing membranes and stomach contents of moths
and caddisflies are preserved. Its short, broad wings suit slow, agile flight
low over the lake shore and under the forest canopy, and its ear bones show it
echolocated. Fossil melanosomes indicate a reddish-brown fur.
Faces -Y, pivot at the body centre (Swarm).

Usage:
  blender --background --python tools/blender/palaeochiropteryx_tupaiodon.py -- [--render out.png]

Output: Assets/Resources/Models/Species/PalaeochiropteryxTupaiodon.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_pal_bat as bat  # noqa: E402
import nh_face_post as fp  # noqa: E402

SPEC = bat.Spec(
    name="PalaeochiropteryxTupaiodon",
    span=1.06, chord=0.52, body=(0.075, 0.16, 0.07), head_r=0.065, snout=0.04, ear=0.0005,
    tail=0.22, tail_membrane=1.0, index_claw=True,
    fur=(0.55, 0.30, 0.17), belly=(0.70, 0.47, 0.32), membrane=(0.30, 0.18, 0.13), bone=(0.20, 0.12, 0.09),
)

# Face (2026-12 face rework, nh_face_post), model units (head centre y -0.1925). Myotis-like (living
# vespertilionid look-alike; the fossils show a simple-nosed bat without a nose leaf): small dark
# eyes set in fur under a low brow, a short pointed muzzle with a bare dark nose and side
# nostrils, puffy lip glands, a wide mouth line, and tall oval cupped ears with a pointed tragus,
# set on the sides of the head. The builder's cone ears are shrunk away (ear=0.0005).
FACE = dict(
    drop=[((0.039 if -0.1925 > -0.195 else 0.036, -0.2315, 0.026), 0.02)],
    eye=dict(at=(0.035, -0.2375, 0.03), out=(1, -0.6, 0.35), r=0.0085, sink=0.4, lid=0.15, brow=0.3, bulge=0.15,
             iris=(0.03, 0.02, 0.02), skin=(0.55, 0.30, 0.17)),
    sculpt=[((0.0, -0.2485, 0.028), (0.03, 0.035, 0.022), 0.008, (0, 0, 1)),   # fill the stop: muzzle runs into the brow
            ((0.03, -0.2435, 0.005), (0.02, 0.03, 0.025), 0.006, (1, 0, 0)),   # full cheeks
            ((0.024, -0.2735, -0.006), (0.015, 0.03, 0.015), 0.004, (1, 0, 0))],   # lip glands
    nostrils=dict(at=(0.008, -0.3115, 0.004), out=(0.6, -1, 0.2), r=0.004, depth=0.8),
    lip=dict(path=[(-0.3135, -0.006), (-0.2935, -0.012), (-0.2635, -0.016), (-0.2335, -0.015)],
             width=0.0025, depth=0.0018, x_min=0.005, col=(0.16, 0.11, 0.09)),
    paint=[((0.0, -0.3105, 0.0), (0.018, 0.013, 0.016), (0.16, 0.12, 0.10))],
    ears=[dict(base=(0.036, -0.2045, 0.045), up=(0.35, 0.35, 1), open=(1, -0.8, 0.0), length=0.08, width=0.032,
               cup=0.55, shape="round", coat=(0.30, 0.18, 0.13), inner=(0.30, 0.22, 0.19)),
          dict(base=(0.04, -0.2145, 0.048), up=(0.3, 0.1, 1), open=(1, -0.8, 0.0), length=0.024, width=0.006,
               cup=0.3, shape="point", coat=(0.30, 0.18, 0.13), inner=(0.30, 0.18, 0.13))],   # tragus
)
fp.hook(FACE)

if __name__ == "__main__":
    bat.main(SPEC)
