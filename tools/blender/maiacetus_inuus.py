"""
Procedural Maiacetus inuus (Paleogene) for map colonies. Amphibious protocetid with strong limbs and webbed feet that came ashore to give birth.
Built with nh_cet_gap.py (shared cetacean builder for the video-gap batch). Faces -Y, pivot at the body centre (Swim).

Usage:
  blender --background --python tools/blender/maiacetus_inuus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/MaiacetusInuus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_cet_gap as w  # noqa: E402

SPEC = w.Spec(
    name="MaiacetusInuus",
    length=2.0,
    flat=0.9, head_end=0.27, teeth=10, tooth_len=0.026, lower_teeth=7,
    profile=((0.0, 0.015), (0.08, 0.04), (0.2, 0.07), (0.3, 0.115), (0.42, 0.14), (0.6, 0.12), (0.8, 0.07), (0.95, 0.035), (1.0, 0.022)),
    flipper=(0.34, 0.2, 0.05), flipper_legs=True, hind=(0.6, 0.2, 0.045), fluke=0.0,
    back=(0.30, 0.27, 0.22), belly=(0.72, 0.68, 0.60), eye_r=0.016,
    voxel=0.01, max_tris=14000, sides=32, rings=80, smooth_profile=True,
)

if __name__ == "__main__":
    w.main(SPEC)
