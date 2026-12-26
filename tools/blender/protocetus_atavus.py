"""
Procedural Protocetus atavus (Paleogene) for map colonies. Streamlined protocetid with a long toothed snout, paddle flippers and small hind legs, no tail fluke.
Built with nh_cet_gap.py (shared cetacean builder for the video-gap batch). Faces -Y, pivot at the body centre (Swim).

Usage:
  blender --background --python tools/blender/protocetus_atavus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ProtocetusAtavus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_cet_gap as w  # noqa: E402

SPEC = w.Spec(
    name="ProtocetusAtavus",
    length=2.0,
    flat=0.88, head_end=0.30, teeth=10, tooth_len=0.022, lower_teeth=6,
    profile=((0.0, 0.012), (0.08, 0.035), (0.2, 0.06), (0.3, 0.1), (0.42, 0.125), (0.6, 0.105), (0.8, 0.06), (0.95, 0.03), (1.0, 0.02)),
    flipper=(0.32, 0.23, 0.055), hind=(0.64, 0.09, 0.025), fluke=0.08,
    back=(0.25, 0.28, 0.32), belly=(0.76, 0.76, 0.72), eye_r=0.015,
    voxel=0.01, max_tris=14000, sides=32, rings=80, smooth_profile=True,
)

if __name__ == "__main__":
    w.main(SPEC)
