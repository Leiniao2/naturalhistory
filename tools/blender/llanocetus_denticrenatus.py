"""
Procedural Llanocetus denticrenatus (Paleogene) for map colonies. Giant toothed baleen-whale relative with broad snout and widely spaced thick-enamelled teeth, no baleen.
Built with nh_cet_gap.py (shared cetacean builder for the video-gap batch). Faces -Y, pivot at the body centre (Swim).

Usage:
  blender --background --python tools/blender/llanocetus_denticrenatus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/LlanocetusDenticrenatus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_cet_gap as w  # noqa: E402

SPEC = w.Spec(
    name="LlanocetusDenticrenatus",
    length=2.0,
    flat=0.97, head_end=0.30, teeth=7, tooth_len=0.05, lower_teeth=7, teeth_from=0.05, lower_r=0.6,
    profile=((0.0, 0.04), (0.06, 0.085), (0.16, 0.14), (0.3, 0.185), (0.45, 0.2), (0.62, 0.17), (0.8, 0.095), (0.95, 0.04), (1.0, 0.03)),
    flipper=(0.3, 0.2, 0.06), hind=(0.6, 0.0, 0.0), fluke=0.34,
    back=(0.26, 0.27, 0.30), belly=(0.68, 0.68, 0.66), eye_r=0.02,
    voxel=0.01, max_tris=14000, sides=32, rings=80, smooth_profile=True,
)

if __name__ == "__main__":
    w.main(SPEC)
