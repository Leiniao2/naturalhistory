"""
Procedural Phosphatherium escuilliei (Phosphatherium) for map colonies.

A small, long-bodied early proboscidean about the size of a small pig or large cat with a tapering snout.
Built from the shared proboscidean body plan in nh_vg_proboscid.py. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/phosphatherium_escuilliei.py -- [--render out.png]

Output: Assets/Resources/Models/Species/PhosphatheriumEscuilliei.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_vg_proboscid as pb  # noqa: E402

PARAMS = {'L': 0.62,
 'H': 0.32,
 'rx': 0.1,
 'rz': 0.12,
 'leg_r': 0.03,
 'leg_x': 0.7,
 'bend': 0.02,
 'head_len': 0.24,
 'head_w': 0.06,
 'head_h': 0.07,
 'head_z': 0.78,
 'trunk': 0.0,
 'ear': (0.05, 0.06),
 'skin': (0.42, 0.32, 0.22),
 'dark': (0.25, 0.18, 0.12),
 'tail': 0.2,
 'toes': 4,
 'toe_r': 0.01}


def build():
    return pb.build_proboscid("PhosphatheriumEscuilliei", PARAMS)


if __name__ == "__main__":
    nh.run(build, "PhosphatheriumEscuilliei", ground=(0.55, 0.48, 0.32), views=((35, 22), (-90, 6), (20, 60), (0, 8)))
