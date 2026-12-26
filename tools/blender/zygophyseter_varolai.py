"""
Procedural Zygophyseter varolai (Neogene) for map colonies. Raptorial sperm whale with big teeth in both jaws, a beak and a spermaceti organ.
Built with nh_cet_gap.py (shared cetacean builder for the video-gap batch). Faces -Y, pivot at the body centre (Swim).

Usage:
  blender --background --python tools/blender/zygophyseter_varolai.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ZygophyseterVarolai.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_cet_gap as w  # noqa: E402

SPEC = w.Spec(
    name="ZygophyseterVarolai",
    length=2.0,
    flat=0.9, head_end=0.32, teeth=8, tooth_len=0.06, lower_teeth=9, lower_start=0.05, lower_r=0.4, lower_z=0.8,
    profile=((0.0, 0.06), (0.04, 0.12), (0.12, 0.17), (0.28, 0.2), (0.5, 0.185), (0.7, 0.125), (0.85, 0.07), (1.0, 0.03)),
    case=(0.16, 0.24, 0.06), blowhole=0.07, dorsal=0.05, dorsal_t=0.62,
    flipper=(0.32, 0.17, 0.055), hind=(0.6, 0.0, 0.0), fluke=0.34,
    back=(0.27, 0.28, 0.31), belly=(0.62, 0.62, 0.60), eye_r=0.02,
    voxel=0.01, max_tris=14000, sides=32, rings=80, smooth_profile=True,
)

if __name__ == "__main__":
    w.main(SPEC)
