"""
Procedural Mammut americanum (American Mastodon) for map colonies.

A stocky, long-bodied, low-headed browser in a shaggy brown coat, with long forward-curving tusks.
Built from the shared proboscidean body plan in nh_vg_proboscid.py. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/mammut_americanum.py -- [--render out.png]

Output: Assets/Resources/Models/Species/MammutAmericanum.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_vg_proboscid as pb  # noqa: E402

PARAMS = {'L': 4.0,
 'H': 2.9,
 'rx': 0.82,
 'rz': 0.88,
 'leg_r': 0.26,
 'leg_x': 0.66,
 'head_len': 1.1,
 'head_w': 0.42,
 'head_h': 0.5,
 'head_z': 0.78,
 'trunk': 2.0,
 'trunk_r': 0.16,
 'trunk_end': 0.1,
 'trunk_curl': 0.15,
 'tusk': {'len': 3.0, 'rad': 0.075, 'pitch': 38, 'curve': 75, 'splay': 6, 'gap': 0.2, 'dy': 0.35, 'dz': 0.0},
 'ear': (0.3, 0.33),
 'ear_tilt': 12,
 'skin': (0.3, 0.2, 0.13),
 'dark': (0.18, 0.12, 0.08),
 'hair': (0.34, 0.22, 0.13),
 'tail': 1.0,
 'tuft': (0.18, 0.12, 0.08),
 'toes': 5,
 'toe_r': 0.06}


def build():
    return pb.build_proboscid("MammutAmericanum", PARAMS)


if __name__ == "__main__":
    nh.run(build, "MammutAmericanum", ground=(0.55, 0.48, 0.32), views=((35, 22), (-90, 6), (20, 60), (0, 8)))
