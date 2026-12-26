"""
Procedural Mystacodon selenensis (Paleogene) for map colonies. Oldest known baleen-whale relative: toothed, with a flat snout and no baleen, a suction feeder.
Built with nh_cet_gap.py (shared cetacean builder for the video-gap batch). Faces -Y, pivot at the body centre (Swim).

Usage:
  blender --background --python tools/blender/mystacodon_selenensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/MystacodonSelenensis.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_cet_gap as w  # noqa: E402

SPEC = w.Spec(
    name="MystacodonSelenensis",
    length=2.0,
    flat=0.95, head_end=0.26, teeth=8, tooth_len=0.022, lower_teeth=8,
    profile=((0.0, 0.025), (0.06, 0.055), (0.15, 0.09), (0.28, 0.13), (0.42, 0.15), (0.6, 0.13), (0.8, 0.075), (0.95, 0.035), (1.0, 0.025)),
    flipper=(0.3, 0.2, 0.05), hind=(0.6, 0.0, 0.0), fluke=0.28,
    back=(0.30, 0.31, 0.34), belly=(0.70, 0.70, 0.68), eye_r=0.02,
    voxel=0.01, max_tris=14000, sides=32, rings=80, smooth_profile=True,
)

if __name__ == "__main__":
    w.main(SPEC)
