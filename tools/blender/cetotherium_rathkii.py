"""
Procedural Cetotherium rathkii (Neogene) for map colonies. Small baleen whale with narrow snout, baleen plates and no teeth.
Built with nh_cet_gap.py (shared cetacean builder for the video-gap batch). Faces -Y, pivot at the body centre (Swim).

Usage:
  blender --background --python tools/blender/cetotherium_rathkii.py -- [--render out.png]

Output: Assets/Resources/Models/Species/CetotheriumRathkii.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_cet_gap as w  # noqa: E402

SPEC = w.Spec(
    name="CetotheriumRathkii",
    length=2.0,
    flat=0.97, head_end=0.30, teeth=0, baleen=(20, 0.12), baleen_col=(0.28, 0.24, 0.16), lower_r=0.6, lower_z=0.7,
    profile=((0.0, 0.03), (0.06, 0.065), (0.16, 0.105), (0.3, 0.14), (0.45, 0.16), (0.62, 0.14), (0.8, 0.08), (0.95, 0.035), (1.0, 0.025)),
    flipper=(0.32, 0.22, 0.055), hind=(0.6, 0.0, 0.0), fluke=0.3,
    back=(0.30, 0.31, 0.33), belly=(0.74, 0.74, 0.72), eye_r=0.015,
    voxel=0.01, max_tris=14000, sides=32, rings=80, smooth_profile=True,
)

if __name__ == "__main__":
    w.main(SPEC)
