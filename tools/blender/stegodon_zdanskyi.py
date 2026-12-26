"""
Procedural Stegodon zdanskyi (Zdansky's Stegodon) for map colonies.

A giant of the Late Miocene and Pliocene of China with very long tusks held almost parallel, close together, with the trunk resting on top.
Built from the shared proboscidean body plan in nh_vg_proboscid.py. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/stegodon_zdanskyi.py -- [--render out.png]

Output: Assets/Resources/Models/Species/StegodonZdanskyi.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_vg_proboscid as pb  # noqa: E402

PARAMS = {'L': 4.4,
 'H': 3.7,
 'rx': 0.8,
 'rz': 0.95,
 'leg_r': 0.27,
 'head_len': 1.25,
 'head_w': 0.4,
 'head_h': 0.55,
 'head_z': 0.82,
 'dome': 0.0,
 'trunk': 2.2,
 'trunk_r': 0.16,
 'trunk_end': 0.08,
 'trunk_curl': 0.1,
 'tusk': {'len': 3.3, 'rad': 0.075, 'pitch': 18, 'curve': 34, 'splay': 0.5, 'gap': 0.1, 'dy': 0.4, 'dz': 0.1},
 'ear': (0.35, 0.4),
 'ear_tilt': 10,
 'skin': (0.43, 0.37, 0.31),
 'dark': (0.26, 0.22, 0.19),
 'tail': 1.3,
 'toes': 4,
 'toe_r': 0.07}


def build():
    return pb.build_proboscid("StegodonZdanskyi", PARAMS)


if __name__ == "__main__":
    nh.run(build, "StegodonZdanskyi", ground=(0.55, 0.48, 0.32), views=((35, 22), (-90, 6), (20, 60), (0, 8)))
