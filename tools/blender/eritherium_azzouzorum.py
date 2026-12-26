"""
Procedural Eritherium azzouzorum (Eritherium) for map colonies.

A tiny hyrax-sized animal, the oldest and most primitive known relative of elephants, with no trunk or tusks.
Built from the shared proboscidean body plan in nh_vg_proboscid.py. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/eritherium_azzouzorum.py -- [--render out.png]

Output: Assets/Resources/Models/Species/EritheriumAzzouzorum.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_vg_proboscid as pb  # noqa: E402

PARAMS = {'L': 0.34,
 'H': 0.17,
 'rx': 0.055,
 'rz': 0.065,
 'leg_r': 0.016,
 'leg_x': 0.7,
 'bend': 0.012,
 'head_len': 0.13,
 'head_w': 0.035,
 'head_h': 0.04,
 'head_z': 0.8,
 'trunk': 0.0,
 'ear': (0.03, 0.035),
 'skin': (0.5, 0.38, 0.26),
 'dark': (0.3, 0.22, 0.15),
 'tail': 0.15,
 'toes': 4,
 'toe_r': 0.006}


def build():
    return pb.build_proboscid("EritheriumAzzouzorum", PARAMS)


if __name__ == "__main__":
    nh.run(build, "EritheriumAzzouzorum", ground=(0.55, 0.48, 0.32), views=((35, 22), (-90, 6), (20, 60), (0, 8)))
