"""
Procedural Orycteropus afer (Aardvark) for map colonies.

A pig-sized, arch-backed animal with a long tubular snout, tall donkey-like ears, powerful digging claws and a thick tapering tail.
Built from the shared small-afrothere body plan in nh_vg_small.py. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/orycteropus_afer.py -- [--render out.png]

Output: Assets/Resources/Models/Species/OrycteropusAfer.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_vg_small as sm  # noqa: E402

PARAMS = {'L': 1.0,
 'rx': 0.2,
 'rz': 0.22,
 'leg_len': 0.25,
 'leg_r': 0.05,
 'leg_x': 0.75,
 'hind': 1.1,
 'arch': 0.07,
 'head': (0.16, 0.1, 0.11),
 'head_z': -0.02,
 'snout': (0.26, 0.06, 0.04),
 'nose': (0.05, 0.03, 0.04),
 'ear': (0.02, 0.04, 0.15, 0.11, 0.02),
 'eye': 0.012,
 'claws': 0.08,
 'tail': (0.55, 0.06, 0.18, 0.0),
 'top': (0.58, 0.5, 0.42),
 'belly': (0.7, 0.62, 0.52)}


def build():
    return sm.build_small("OrycteropusAfer", PARAMS)


if __name__ == "__main__":
    nh.run(build, "OrycteropusAfer", ground=(0.55, 0.48, 0.32), views=((35, 22), (-90, 6), (20, 60), (0, 8)))
