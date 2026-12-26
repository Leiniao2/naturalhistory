"""
Procedural Eurhinodelphis cocheuteuxi (Neogene) for map colonies. Swordfish-like dolphin: upper jaw extends far beyond the lower jaw as a toothed sword.
Built with nh_cet_gap.py (shared cetacean builder for the video-gap batch). Faces -Y, pivot at the body centre (Swim).

Usage:
  blender --background --python tools/blender/eurhinodelphis_cocheuteuxi.py -- [--render out.png]

Output: Assets/Resources/Models/Species/EurhinodelphisCocheuteuxi.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_cet_gap as w  # noqa: E402

SPEC = w.Spec(
    name="EurhinodelphisCocheuteuxi",
    length=2.0,
    flat=0.85, head_end=0.30, teeth=16, tooth_len=0.018, lower_teeth=6, lower_start=0.2, teeth_from=0.03,
    profile=((0.0, 0.008), (0.1, 0.014), (0.2, 0.022), (0.3, 0.07), (0.36, 0.105), (0.46, 0.14), (0.6, 0.13), (0.8, 0.075), (0.95, 0.035), (1.0, 0.025)),
    flipper=(0.40, 0.22, 0.05), hind=(0.6, 0.0, 0.0), fluke=0.3, dorsal=0.13, dorsal_t=0.5,
    back=(0.25, 0.30, 0.38), belly=(0.82, 0.82, 0.80), eye_r=0.015,
    voxel=0.01, max_tris=14000, sides=32, rings=80, smooth_profile=True,
)

if __name__ == "__main__":
    w.main(SPEC)
