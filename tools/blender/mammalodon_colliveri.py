"""
Procedural Mammalodon colliveri (Paleogene) for map colonies. Short blunt-snouted toothed baleen whale probably sucking prey from the sea floor.
Built with nh_cet_gap.py (shared cetacean builder for the video-gap batch). Faces -Y, pivot at the body centre (Swim).

Usage:
  blender --background --python tools/blender/mammalodon_colliveri.py -- [--render out.png]

Output: Assets/Resources/Models/Species/MammalodonColliveri.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_cet_gap as w  # noqa: E402

SPEC = w.Spec(
    name="MammalodonColliveri",
    length=2.0,
    flat=0.97, head_end=0.20, teeth=6, tooth_len=0.02, lower_teeth=7, teeth_from=0.04, lower_r=0.65,
    profile=((0.0, 0.07), (0.04, 0.095), (0.12, 0.125), (0.26, 0.15), (0.42, 0.165), (0.6, 0.14), (0.8, 0.08), (0.95, 0.035), (1.0, 0.025)),
    flipper=(0.3, 0.2, 0.055), hind=(0.6, 0.0, 0.0), fluke=0.28,
    back=(0.30, 0.30, 0.31), belly=(0.70, 0.70, 0.68), eye_r=0.017,
    voxel=0.01, max_tris=14000, sides=32, rings=80, smooth_profile=True,
)

if __name__ == "__main__":
    w.main(SPEC)
