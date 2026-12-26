"""
Procedural Simocetus rayi (Paleogene) for map colonies. Oldest named toothed whale: broad flattened snout with reduced teeth, a suction feeder with an early echolocating skull.
Built with nh_cet_gap.py (shared cetacean builder for the video-gap batch). Faces -Y, pivot at the body centre (Swim).

Usage:
  blender --background --python tools/blender/simocetus_rayi.py -- [--render out.png]

Output: Assets/Resources/Models/Species/SimocetusRayi.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_cet_gap as w  # noqa: E402

SPEC = w.Spec(
    name="SimocetusRayi",
    length=2.0,
    flat=0.95, head_end=0.24, teeth=5, tooth_len=0.015, lower_teeth=5,
    profile=((0.0, 0.03), (0.06, 0.06), (0.15, 0.09), (0.28, 0.13), (0.42, 0.15), (0.6, 0.125), (0.8, 0.07), (0.95, 0.035), (1.0, 0.025)),
    flipper=(0.3, 0.2, 0.055), hind=(0.6, 0.0, 0.0), fluke=0.26, dorsal=0.04, dorsal_t=0.52, lower_r=0.6,
    back=(0.32, 0.33, 0.36), belly=(0.76, 0.76, 0.73), eye_r=0.012,
    voxel=0.01, max_tris=14000, sides=32, rings=80, smooth_profile=True,
)

if __name__ == "__main__":
    w.main(SPEC)
